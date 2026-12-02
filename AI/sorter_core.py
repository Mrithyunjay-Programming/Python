"""Engine for AI Music Sorter: database, song clues, Gemini calls, playlists. No GUI code."""
import json
import os
import re
import sqlite3
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, field

try:
    import mutagen  # optional: pip install mutagen
except ImportError:
    mutagen = None

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "music_library.db")
SETTINGS_PATH = os.path.join(APP_DIR, "settings.json")
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
AUDIO_EXTS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".opus", ".aac", ".wma"}
UNKNOWN = "Unknown"
SCHEMA_VERSION = 2
BATCH_SIZE = 40
SEARCH_BATCH_SIZE = 10
MAX_PROMPT_VALUES = 60

_music = os.path.expanduser(os.path.join("~", "Music"))
_onedrive = os.path.expanduser(os.path.join("~", "OneDrive", "Music"))
DEFAULT_SETTINGS = {
    "api_key": "",
    "model": "gemini-4-hydrogen",
    "music_dir": _onedrive if os.path.isdir(_onedrive) else _music,
    "web_search": False,
}

# Starting categories. All of them can be edited inside the app.
# open=True: the AI may add values it has not seen before.
DEFAULT_CATEGORIES = {
    "Language": dict(open=True, hint="sung language, or Instrumental",
                     choices=["Tamil", "Hindi", "Telugu", "Malayalam", "Kannada", "English",
                              "Japanese", "Korean", "Instrumental"]),
    "Genre": dict(open=True, hint="how it sounds, not its language or origin; broad names",
                  choices=["Kuthu", "Melody", "Folk", "Hip-Hop", "Dance/Pop", "Rock",
                           "Classical", "Devotional"]),
    "Type": dict(open=False, hint="BGM=instrumental Tamil film score only; "
                                  "Other OST=anime, game, TV or non-Tamil score/theme",
                 choices=["Film song", "Independent", "BGM", "Other OST"]),
    "Mood": dict(open=False, hint="",
                 choices=["Happy", "Energetic", "Romantic", "Sad", "Calm", "Devotional", "Intense"]),
    "Tempo": dict(open=False, hint="", choices=["Fast", "Medium", "Slow"]),
    "Era": dict(open=False, hint="release decade",
                choices=["Pre-90s", "90s", "2000s", "2010s", "2020s"]),
}

SYSTEM_PROMPT = (
    "Label songs from any country, language or era. Input: id|title, then optional a=artist, "
    "c=composer, al=album, g=file genre tag, y=year, d=folder. Use these clues and what you know "
    "about the exact song. Return one row per id: [id, values in column order]. Where preferred "
    "values are listed, reuse one if it truly fits; otherwise give a short standard English name. "
    f"Never force a wrong value. If unsure: {UNKNOWN}."
)
SEARCH_PROMPT = f" Search the web to identify each song first. If unconfirmed: {UNKNOWN}."


# ---------------------------------------------------------------- small helpers
def load_settings(path=SETTINGS_PATH):
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(path, encoding="utf-8") as f:
            settings.update(json.load(f))
    except (OSError, ValueError):
        pass
    return settings


def save_settings(settings, path=SETTINGS_PATH):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def match_key(value):
    """Compare values ignoring case, spacing and punctuation, in any script."""
    text = unicodedata.normalize("NFKC", str(value)).casefold()
    return "".join(c for c in text if unicodedata.category(c)[0] in "LMN" or c in "+#&")


def tidy(value):
    text = unicodedata.normalize("NFKC", str(value or ""))
    return " ".join(text.split()).strip(" .,;:\"'")[:40].strip()


NOT_VALUES = {"", "unknown", "na", "none", "null", "other", "others", "misc"}


@dataclass
class Category:
    name: str
    choices: list = field(default_factory=list)
    hint: str = ""
    open: bool = True
    aliases: dict = field(default_factory=dict)  # old or merged spelling -> current value

    def resolve(self, raw):
        """Turn any answer into a stored value, learning new ones if the category is open."""
        value = tidy(raw)
        key = match_key(value)
        known = {match_key(c): c for c in self.choices}
        if key in known:
            return known[key]
        if key in self.aliases:
            return self.aliases[key]
        if key in NOT_VALUES or not (self.open or not self.choices):
            return UNKNOWN
        if value.islower():
            value = value[0].upper() + value[1:]
        self.choices.append(value)
        return value


# ---------------------------------------------------------------- database
class Library:
    """SQLite store. NULL = not classified yet; 'Unknown' = classified, but unsure."""

    def __init__(self, path=DB_PATH):
        self.path = path
        self.conn = sqlite3.connect(path, timeout=30, isolation_level=None)
        self._setup()

    def close(self):
        self.conn.close()

    @contextmanager
    def write(self):
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            yield self.conn
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise
        self.conn.execute("COMMIT")

    def _setup(self):
        db = self.conn
        existed = db.execute("SELECT 1 FROM sqlite_master WHERE name='songs'").fetchone()
        old = existed and db.execute("PRAGMA user_version").fetchone()[0] < SCHEMA_VERSION
        if old and db.execute("SELECT 1 FROM songs LIMIT 1").fetchone():
            self._backup()
        with self.write():
            if not existed:
                cols = ", ".join(f"{quote(c)} TEXT" for c in DEFAULT_CATEGORIES)
                db.execute(f"CREATE TABLE songs (filename TEXT PRIMARY KEY, {cols})")
            db.execute("CREATE TABLE IF NOT EXISTS categories (name TEXT PRIMARY KEY, choices TEXT, hint TEXT)")
            have = {r[1] for r in db.execute("PRAGMA table_info(categories)")}
            if "open" not in have:
                db.execute("ALTER TABLE categories ADD COLUMN open INTEGER")
                db.execute("ALTER TABLE categories ADD COLUMN aliases TEXT")
                db.execute("UPDATE categories SET open = (choices = '[]'), aliases = '{}'")
            db.execute("CREATE TABLE IF NOT EXISTS clues "
                       "(filename TEXT PRIMARY KEY, data TEXT, searched INTEGER DEFAULT 0)")
            db.execute("CREATE TABLE IF NOT EXISTS manual "
                       "(filename TEXT, col TEXT, seq INTEGER, PRIMARY KEY (filename, col))")
            if old:
                self._split_genre()
            stored = {r[0] for r in db.execute("SELECT name FROM categories")}
            for col in self.columns():
                if col not in stored:
                    self._save(self._initial_category(col))
            db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def _backup(self):
        target = os.path.splitext(self.path)[0] + ".before-upgrade.db"
        if not os.path.exists(target):
            copy = sqlite3.connect(target)
            self.conn.backup(copy)
            copy.close()

    def _split_genre(self):
        """Version 1 mixed sound and source in Genre. Move the source part into Type."""
        db, cols = self.conn, self.columns()
        custom = db.execute("SELECT 1 FROM categories WHERE name='Genre'").fetchone()
        if "Genre" not in cols or custom:  # the user defined their own Genre: leave it alone
            return
        if "type" not in (c.lower() for c in cols):
            db.execute('ALTER TABLE songs ADD COLUMN "Type" TEXT')
            db.execute("UPDATE songs SET Type='Other OST' WHERE lower(Genre)='anime'")
        db.execute("UPDATE songs SET Genre=NULL WHERE lower(replace(Genre,' ','')) IN "
                   "('anime','soundtrack','ost','bgm','bgm/ost','other')")
        db.execute("UPDATE songs SET Genre='Dance/Pop' WHERE lower(Genre)='pop'")
        if "Language" in cols:  # let the AI name the actual language
            db.execute("UPDATE songs SET Language=NULL WHERE lower(Language)='other'")

    def _initial_category(self, col):
        preset = DEFAULT_CATEGORIES.get(col, dict(choices=[], hint="", open=True))
        category = Category(col, list(preset["choices"]), preset["hint"], preset["open"])
        known = {match_key(c) for c in category.choices}
        for value in self.values(col):  # keep labels that already exist
            if value != UNKNOWN and match_key(value) not in known:
                category.choices.append(value)
                known.add(match_key(value))
        return category

    # ---- categories
    def columns(self):
        return [r[1] for r in self.conn.execute("PRAGMA table_info(songs)") if r[1] != "filename"]

    def category(self, col):
        row = self.conn.execute(
            "SELECT choices, hint, open, aliases FROM categories WHERE name=?", (col,)).fetchone()
        if not row:
            raise ValueError(f"No category called {col}.")
        return Category(col, json.loads(row[0]), row[1] or "", bool(row[2]), json.loads(row[3] or "{}"))

    def _save(self, c):
        self.conn.execute(
            "INSERT OR REPLACE INTO categories (name, choices, hint, open, aliases) VALUES (?,?,?,?,?)",
            (c.name, json.dumps(c.choices, ensure_ascii=False), c.hint, int(c.open),
             json.dumps(c.aliases, ensure_ascii=False)))

    def add_category(self, name, choices=(), hint="", open_=True):
        name = re.sub(r"[\s\-]+", "_", name.strip())
        if not re.fullmatch(r"[A-Za-z_]\w{0,30}", name, re.ASCII) or name.lower() == "filename":
            raise ValueError("Use English letters, numbers and underscores "
                             "(max 31, not starting with a number).")
        if name.lower() in (c.lower() for c in self.columns()):
            raise ValueError("That category already exists.")
        category = Category(name, [], hint.strip(), True)
        for raw in choices:
            category.resolve(raw)
        category.open = open_ or not category.choices
        if name in DEFAULT_CATEGORIES and not category.choices and not category.hint:
            preset = DEFAULT_CATEGORIES[name]
            category = Category(name, list(preset["choices"]), preset["hint"], preset["open"])
        with self.write() as db:
            db.execute(f"ALTER TABLE songs ADD COLUMN {quote(name)} TEXT")
            self._save(category)
        return name

    def delete_category(self, name):
        """Permanently remove a category and every label stored in it."""
        if name not in self.columns():
            raise ValueError("That category does not exist.")
        with self.write() as db:
            db.execute(f"ALTER TABLE songs DROP COLUMN {quote(name)}")
            db.execute("DELETE FROM categories WHERE name=?", (name,))
            db.execute("DELETE FROM manual WHERE col=?", (name,))

    def update_category(self, col, hint, open_):
        with self.write():
            category = self.category(col)
            category.hint, category.open = hint.strip(), bool(open_)
            self._save(category)

    def add_value(self, col, raw):
        value = self._valid_value(raw)
        with self.write():
            category = self.category(col)
            category.aliases.pop(match_key(value), None)
            if match_key(value) not in map(match_key, category.choices):
                category.choices.append(value)
            self._save(category)

    def rename_value(self, col, old, new):
        """Rename a value. Using an existing name merges the two. The old name keeps working."""
        new = self._valid_value(new)
        with self.write() as db:
            category = self.category(col)
            others = {match_key(c): c for c in category.choices if c != old}
            new = others.get(match_key(new), new)
            db.execute(f"UPDATE songs SET {quote(col)}=? WHERE {quote(col)}=?", (new, old))
            category.choices = list(dict.fromkeys(new if c == old else c for c in category.choices))
            if new not in category.choices:
                category.choices.append(new)
            category.aliases = {k: new if v == old else v for k, v in category.aliases.items()}
            category.aliases[match_key(old)] = new
            category.aliases.pop(match_key(new), None)
            self._save(category)

    def remove_value(self, col, value):
        """Drop a value; songs that had it become unclassified."""
        with self.write() as db:
            category = self.category(col)
            category.choices = [c for c in category.choices if c != value]
            category.aliases = {k: v for k, v in category.aliases.items() if v != value}
            db.execute(f"DELETE FROM manual WHERE col=? AND filename IN "
                       f"(SELECT filename FROM songs WHERE {quote(col)}=?)", (col, value))
            db.execute(f"UPDATE songs SET {quote(col)}=NULL WHERE {quote(col)}=?", (value,))
            self._save(category)

    @staticmethod
    def _valid_value(raw):
        value = tidy(raw)
        if not match_key(value) or match_key(value) == "unknown":
            raise ValueError("Enter a name other than 'Unknown'.")
        return value

    def values(self, col):
        """Values currently used by songs."""
        sql = (f"SELECT DISTINCT {quote(col)} FROM songs "
               f"WHERE trim(coalesce({quote(col)},'')) <> ''")
        return sorted((str(r[0]) for r in self.conn.execute(sql)),
                      key=lambda v: (v == UNKNOWN, v.casefold()))

    def popular(self, category):
        """Choices ordered by use, so the prompt carries the most relevant ones."""
        sql = f"SELECT {quote(category.name)} FROM songs"
        used = Counter(r[0] for r in self.conn.execute(sql))
        return sorted(category.choices, key=lambda c: -used[c])[:MAX_PROMPT_VALUES]

    # ---- songs
    def sync(self, filenames):
        with self.write() as db:
            db.executemany("INSERT OR IGNORE INTO songs (filename) VALUES (?)",
                           [(f,) for f in filenames])

    def rows(self, present):
        fields = ", ".join(["filename", *map(quote, self.columns())])
        found = [r for r in self.conn.execute(f"SELECT {fields} FROM songs") if r[0] in present]
        return sorted(found, key=lambda r: r[0].casefold())

    def manual_cells(self):
        return set(self.conn.execute("SELECT filename, col FROM manual"))

    def pending(self, present):
        """Songs with empty cells, grouped by what they lack: {(cols...): [filenames]}."""
        cols, groups = self.columns(), {}
        for name, *vals in self.rows(present):
            missing = tuple(c for c, v in zip(cols, vals) if v is None or not str(v).strip())
            if missing:
                groups.setdefault(missing, []).append(name)
        return groups

    def search_pending(self, present):
        """Songs still Unknown in a descriptive category that have not been web searched."""
        cols = self.columns()
        wanted = {c for c in cols if self.category(c).open or c == "Type"}
        manual = self.manual_cells()
        searched = {r[0] for r in self.conn.execute("SELECT filename FROM clues WHERE searched=1")}
        groups = {}
        for name, *vals in self.rows(present - searched):
            unsure = tuple(c for c, v in zip(cols, vals)
                           if c in wanted and v == UNKNOWN and (name, c) not in manual)
            if unsure:
                groups.setdefault(unsure, []).append(name)
        return groups

    def fill(self, results, retry_unknown=False):
        """Store AI answers {filename: {col: raw}}. Never overwrites a known or manual value.

        Returns the newly learned values as a set of (col, value)."""
        learned = set()
        if not results:
            return learned
        with self.write() as db:
            categories = {c: self.category(c) for c in self.columns()}
            manual = self.manual_cells()
            for name, answers in results.items():
                for col, raw in answers.items():
                    if col not in categories or (name, col) in manual:
                        continue
                    row = db.execute(f"SELECT {quote(col)} FROM songs WHERE filename=?", (name,)).fetchone()
                    if not row:
                        continue
                    current = str(row[0] or "").strip()
                    if current and not (retry_unknown and current == UNKNOWN):
                        continue
                    category = categories[col]
                    before = len(category.choices)
                    value = category.resolve(raw)
                    if len(category.choices) > before:
                        learned.add((col, value))
                    db.execute(f"UPDATE songs SET {quote(col)}=? WHERE filename=?", (value, name))
            for category in categories.values():
                self._save(category)
        return learned

    def set_values(self, filenames, changes):
        """A correction by the user: stored, protected, and later used as an example."""
        with self.write() as db:
            seq = db.execute("SELECT coalesce(max(seq), 0) FROM manual").fetchone()[0]
            for col, raw in changes.items():
                category = self.category(col)
                if match_key(raw) == "unknown":
                    value = UNKNOWN
                else:
                    value = self._valid_value(raw)
                    known = {match_key(c): c for c in category.choices}
                    value = known.get(match_key(value), value)
                    if value not in category.choices:
                        category.choices.append(value)
                    category.aliases.pop(match_key(value), None)
                    self._save(category)
                for name in filenames:
                    seq += 1
                    db.execute(f"UPDATE songs SET {quote(col)}=? WHERE filename=?", (value, name))
                    db.execute("INSERT OR REPLACE INTO manual VALUES (?,?,?)", (name, col, seq))

    def reset(self, filenames):
        """Clear AI labels (not the user's corrections) so these songs get classified again."""
        with self.write() as db:
            manual = self.manual_cells()
            for name in filenames:
                for col in self.columns():
                    if (name, col) not in manual:
                        db.execute(f"UPDATE songs SET {quote(col)}=NULL WHERE filename=?", (name,))
                db.execute("UPDATE clues SET searched=0 WHERE filename=?", (name,))

    # ---- clues and learning
    def save_clues(self, infos):
        with self.write() as db:
            for name, info in infos.items():
                db.execute("INSERT INTO clues (filename, data) VALUES (?,?) ON CONFLICT(filename) "
                           "DO UPDATE SET data=excluded.data", (name, json.dumps(info, ensure_ascii=False)))

    def mark_searched(self, names):
        with self.write() as db:
            db.executemany("UPDATE clues SET searched=1 WHERE filename=?", [(n,) for n in names])

    def examples(self, infos, cols, limit=6, recent=2):
        """The user's corrections most related to these songs, plus the latest few."""
        wanted = set().union(*(features(i) for i in infos.values())) if infos else set()
        fixes = {}
        for name, col, seq in self.conn.execute("SELECT filename, col, seq FROM manual ORDER BY seq DESC"):
            if col in cols:
                fixes.setdefault(name, []).append(col)
        if not fixes:
            return []
        stored = dict(self.conn.execute("SELECT filename, data FROM clues"))
        known = {n: json.loads(stored[n]) if n in stored else song_info(n, {}) for n in fixes}
        scores = {n: len(features(known[n]) & wanted) for n in fixes}
        related = sorted((n for n in fixes if scores[n]), key=lambda n: -scores[n])[:limit]
        latest = [n for n in fixes if n not in related][:recent]
        lines = []
        for name in related + latest:
            row = {col: self.conn.execute(
                f"SELECT {quote(col)} FROM songs WHERE filename=?", (name,)).fetchone() for col in fixes[name]}
            labels = "; ".join(f"{c}={r[0]}" for c, r in row.items() if r and r[0])
            if labels:
                lines.append(f"{format_info(known[name])} => {labels}")
        return lines


# ---------------------------------------------------------------- files
def scan_folder(folder):
    """Relative paths of all audio files, including subfolders."""
    found = []
    for base, _, files in os.walk(folder):
        for name in files:
            if os.path.splitext(name)[1].lower() in AUDIO_EXTS:
                found.append(os.path.relpath(os.path.join(base, name), folder))
    return found


NOISE = [re.compile(p, re.IGNORECASE) for p in (
    r"[\[(]?\b(?:www\.)?[\w-]+\.(?:com|net|org|in|co|io|me|info)\b[\])]?",  # site names
    r"[\[(]?\b\d{2,3}\s*kbps\b[\])]?",
    r"\b(?:masstamilan|isaimini|starmusiq|tamilwire)\b",
    r"^\s*(?:0\d\s*[-._)]|\d{1,3}\s*[.)](?=\s))",  # track numbers, but not "96 - ..."
    r"[_|]+",
    r"[\[(]\s*[\])]",
)]


def clean_title(text):
    """Strip download-site noise that costs tokens and confuses the model."""
    for pattern in NOISE:
        text = pattern.sub(" ", text)
    return " ".join(text.split()).strip(" -.")


def read_tags(path):
    if not mutagen:
        return {}
    try:
        audio = mutagen.File(path, easy=True)
        if audio is None:
            return {}
        keys = ("title", "artist", "composer", "album", "genre", "date")
        return {k: clean_title(str(audio.get(k)[0]))[:60] for k in keys if audio.get(k)}
    except Exception:  # a damaged tag must not stop the batch
        return {}


def song_info(relpath, tags):
    folder, base = os.path.split(relpath)
    stem = os.path.splitext(base)[0]
    title = clean_title(stem) or stem
    tag_title = tags.get("title", "")
    if tag_title and tag_title.casefold() not in title.casefold():
        title = f"{title} / {tag_title}"
    info = {"title": title, "a": tags.get("artist"), "c": tags.get("composer"), "al": tags.get("album"),
            "g": tags.get("genre"), "y": tags.get("date", "")[:4]}
    if folder and not info["al"]:
        info["d"] = clean_title(os.path.basename(folder))
    return {k: v for k, v in info.items() if v}


def format_info(info):
    return "|".join([info["title"], *(f"{k}={v}" for k, v in info.items() if k != "title")])


def features(info):
    """What two songs can have in common: people, album, folder."""
    found = set()
    for k in ("a", "c", "al", "d"):
        for part in re.split(r"[,;&/]", info.get(k, "")):
            if match_key(part):
                found.add(("person" if k in "ac" else k, match_key(part)))
    return found


def era_from_year(year):
    match = re.match(r"(19|20)\d\d", year or "")
    if not match:
        return None
    value = int(match.group())
    return "Pre-90s" if value < 1990 else "90s" if value < 2000 else f"{value // 10 * 10}s"


def write_playlist(path, folder, filenames):
    written = 0
    with open(path, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for name in filenames:
            full = os.path.abspath(os.path.join(folder, name))
            if os.path.isfile(full):
                title = os.path.splitext(os.path.basename(name))[0]
                f.write(f"#EXTINF:-1,{title}\n{full}\n")
                written += 1
    return written


# ---------------------------------------------------------------- Gemini
class ApiError(Exception):
    """The request itself failed; stop this pass."""


class BatchError(Exception):
    """One reply was unusable; carry on with the next batch."""


def build_request(lines, categories, examples=(), search=False):
    """`categories` is a list of (Category, preferred values)."""
    items, columns = [{"type": "integer"}], []
    for category, preferred in categories:
        item = {"type": "string"}
        note = category.name + (f" ({category.hint})" if category.hint else "")
        if category.open or not category.choices:
            if preferred:
                note += ": prefer " + ", ".join(preferred)
        else:  # fixed list: enforced by the schema, so not repeated in the prompt
            item["enum"] = [*category.choices, UNKNOWN]
        items.append(item)
        columns.append(note)
    prompt = "Columns:\n" + "\n".join(columns)
    if examples:
        prompt += "\nUser's own corrections (follow this style):\n" + "\n".join(examples)
    prompt += "\nSongs:\n" + "\n".join(lines)
    row = {"type": "array", "prefixItems": items, "minItems": len(items), "maxItems": len(items)}
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT + (SEARCH_PROMPT if search else "")}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "low"},
            "responseFormat": {"text": {"mimeType": "APPLICATION_JSON",
                                        "schema": {"type": "array", "items": row}}},
        },
    }
    if search:
        body["tools"] = [{"googleSearch": {}}]
    return body


def call_gemini(body, api_key, model, cancel):
    request = urllib.request.Request(
        API_URL.format(model),
        data=json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key})
    for wait in (5, 20, 60, None):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            try:
                detail = json.load(e)["error"]["message"]
            except Exception:
                detail = e.reason
            error, retry = f"HTTP {e.code}: {detail}", e.code in (429, 500, 502, 503, 504)
        except (OSError, ValueError) as e:  # network drop, timeout, truncated body
            error, retry = f"Network problem: {e}", True
        if not retry or wait is None or cancel.wait(wait):
            raise ApiError(error)


def parse_reply(reply, names, cols):
    """Return {filename: {col: value}}, accepting only well-formed rows with known ids."""
    try:
        parts = reply["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        rows = json.loads(re.sub(r"^```(?:json)?|```$", "", text.strip()).strip())
        if not isinstance(rows, list):
            raise ValueError
    except (KeyError, IndexError, TypeError, ValueError):
        raise BatchError("The model returned an empty or unreadable reply.") from None
    results = {}
    for row in rows:
        if (isinstance(row, list) and len(row) == len(cols) + 1
                and str(row[0]).isdigit() and int(row[0]) < len(names)):
            results[names[int(row[0])]] = dict(zip(cols, row[1:]))
    return results


def classify_batch(lib, settings, cols, names, search, cancel):
    """Classify one batch and store it. Returns (songs saved, tokens, learned values)."""
    infos = {n: song_info(n, read_tags(os.path.join(settings["music_dir"], n))) for n in names}
    lib.save_clues(infos)
    categories = []
    for col in cols:
        category = lib.category(col)  # fresh each time, so new values carry forward
        categories.append((category, lib.popular(category)))
    lines = [f"{i}|{format_info(infos[n])}" for i, n in enumerate(names)]
    body = build_request(lines, categories, lib.examples(infos, cols), search)
    reply = call_gemini(body, settings["api_key"], settings["model"], cancel)
    tokens = reply.get("usageMetadata", {}).get("totalTokenCount", 0)
    results = parse_reply(reply, names, cols)
    for name, answers in results.items():
        era = era_from_year(infos[name].get("y"))
        if "Era" in answers and era in lib.category("Era").choices:
            answers["Era"] = era  # a tagged year beats a guess
    learned = lib.fill(results, retry_unknown=search)
    if search:
        lib.mark_searched(results)
    return len(results), tokens, learned


def run_classification(db_path, settings, present, emit, cancel):
    """Background job. Uses its own database connection and reports through emit()."""
    report = {"saved": 0, "total": 0, "tokens": 0, "learned": set(), "errors": []}
    lib = None
    try:
        lib = Library(db_path)
        passes = [(False, lib.pending, BATCH_SIZE)]
        if settings.get("web_search"):
            passes.append((True, lib.search_pending, SEARCH_BATCH_SIZE))
        for search, find, size in passes:
            if cancel.is_set():
                break
            jobs = [(cols, names[i:i + size]) for cols, names in find(present).items()
                    for i in range(0, len(names), size)]
            total, done = sum(len(n) for _, n in jobs), 0
            report["total"] += total
            label = "Web search" if search else "Classifying"
            if total:
                emit(("progress", label, 0, total, report["tokens"]))
            try:
                for cols, names in jobs:
                    if cancel.is_set():
                        break
                    try:
                        saved, tokens, learned = classify_batch(lib, settings, cols, names, search, cancel)
                        report["saved"] += saved
                        report["tokens"] += tokens
                        report["learned"] |= learned
                    except BatchError as e:
                        report["errors"].append(f"{label}: {e}")
                    done += len(names)
                    emit(("progress", label, done, total, report["tokens"]))
            except ApiError as e:
                report["errors"].append(f"{label}: {e}")
                break  # same key and model, so a later pass would fail too
    except Exception as e:  # report anything unexpected instead of leaving the app stuck
        report["errors"].append(str(e))
    finally:
        if lib:
            lib.close()
        emit(("done", report))
