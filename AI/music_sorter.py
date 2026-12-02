"""AI Music Sorter: classify songs with Gemini, filter them, export .m3u8 playlists.

Run this file. It needs sorter_core.py beside it and Python 3.9+.
Optional: `pip install mutagen` to read song tags (more accurate).
Music files are only ever read, never modified.
"""
import os
import queue
import sqlite3
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from tkinter import font as tkfont

import sorter_core as core

BG, PANEL, FIELD, TEXT, MUTED, ACCENT = "#121417", "#1b1e23", "#23272e", "#e8eaed", "#9aa0a6", "#1db954"
EMPTY = "—"


def pretty(name):
    return name.replace("_", " ")


def listbox(parent, **options):
    return tk.Listbox(parent, exportselection=False, bg=FIELD, fg=TEXT, selectbackground=ACCENT,
                      selectforeground="#06170c", highlightthickness=0, borderwidth=0,
                      activestyle="none", **options)


class App:
    def __init__(self, root):
        self.root = root
        self.settings = core.load_settings()
        self.lib = core.Library(core.DB_PATH)
        self.present, self.shown, self.data, self.cols = set(), [], [], []
        self.listboxes = {}
        self.sort_state = (0, False)
        self.queue = queue.Queue()
        self.cancel = threading.Event()
        self.running = False
        self.search_timer = None
        self.scale = max(1.0, root.winfo_fpixels("1i") / 96)

        root.title("AI Music Sorter")
        root.geometry(f"{int(1100 * self.scale)}x{int(680 * self.scale)}")
        root.minsize(int(820 * self.scale), int(480 * self.scale))
        self.style()
        self.build()
        self.rescan()

    # ---------------------------------------------------------------- layout
    def style(self):
        self.root.configure(bg=BG)
        family = "Segoe UI" if os.name == "nt" else "DejaVu Sans"
        for name in ("TkDefaultFont", "TkTextFont", "TkHeadingFont"):
            tkfont.nametofont(name).configure(family=family, size=10)
        line = tkfont.nametofont("TkDefaultFont").metrics("linespace")
        s = ttk.Style()
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=TEXT, fieldbackground=FIELD, bordercolor=FIELD,
                    lightcolor=FIELD, darkcolor=FIELD, troughcolor=PANEL, insertcolor=TEXT)
        s.configure("Side.TFrame", background=PANEL)
        s.configure("Side.TLabel", background=PANEL, font=(family, 10, "bold"))
        s.configure("Title.TLabel", font=(family, 18, "bold"))
        s.configure("Muted.TLabel", foreground=MUTED)
        s.configure("TButton", background=FIELD, padding=(12, 6), borderwidth=0)
        s.map("TButton", background=[("disabled", PANEL), ("active", "#323842")],
              foreground=[("disabled", MUTED)])
        s.configure("Accent.TButton", background=ACCENT, foreground="#06170c", font=(family, 10, "bold"))
        s.map("Accent.TButton", background=[("disabled", PANEL), ("active", "#25d466")])
        s.map("TCheckbutton", background=[("active", BG)])
        s.configure("Treeview", background=PANEL, fieldbackground=PANEL, rowheight=line + 10, borderwidth=0)
        s.map("Treeview", background=[("selected", "#2d5a3f")], foreground=[("selected", TEXT)])
        s.configure("Treeview.Heading", background=FIELD, padding=6, relief="flat")
        s.map("Treeview.Heading", background=[("active", "#323842")])
        s.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", TEXT)])
        s.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=PANEL)
        self.root.option_add("*TCombobox*Listbox.background", FIELD)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)

    def build(self):
        self.locked = []  # disabled while the AI is working
        top = ttk.Frame(self.root, padding=(16, 12))
        top.pack(fill="x")
        ttk.Label(top, text="AI Music Sorter", style="Title.TLabel").pack(side="left")
        buttons = (("Scan & Classify", self.classify), ("Settings", self.open_settings),
                   ("Categories", self.manage_categories), ("Music folder", self.choose_folder))
        for i, (label, command) in enumerate(buttons):
            button = ttk.Button(top, text=label, command=command,
                                style="Accent.TButton" if i == 0 else "TButton")
            button.pack(side="right", padx=(8, 0))
            self.locked.append(button)

        bottom = ttk.Frame(self.root, padding=(16, 10))
        bottom.pack(side="bottom", fill="x")
        self.export_button = ttk.Button(bottom, text="Export playlist", style="Accent.TButton",
                                        command=self.export)
        self.export_button.pack(side="right")
        redo = ttk.Button(bottom, text="Redo selected", command=self.redo_selected)
        redo.pack(side="right", padx=(0, 8))
        self.locked.append(redo)
        ttk.Button(bottom, text="Edit selected", command=self.edit_selected).pack(side="right", padx=8)
        self.cancel_button = ttk.Button(bottom, text="Cancel", command=self.cancel.set, state="disabled")
        self.cancel_button.pack(side="right")
        self.progress = ttk.Progressbar(bottom, length=int(140 * self.scale))
        self.progress.pack(side="right", padx=8)
        self.status = tk.StringVar(value="Ready.")
        ttk.Label(bottom, textvariable=self.status, style="Muted.TLabel").pack(side="left")

        body = ttk.Frame(self.root, padding=(16, 0))
        body.pack(fill="both", expand=True)
        self.build_filters(body)
        self.build_table(body)

    def build_filters(self, body):
        side = ttk.Frame(body, style="Side.TFrame", padding=8)
        side.pack(side="left", fill="y", padx=(0, 12))
        ttk.Button(side, text="Clear filters", command=self.clear_filters).pack(
            side="bottom", fill="x", pady=(8, 0))
        canvas = tk.Canvas(side, bg=PANEL, highlightthickness=0, width=int(190 * self.scale))
        bar = ttk.Scrollbar(side, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        self.side_canvas = canvas
        self.filters = ttk.Frame(canvas, style="Side.TFrame")
        window = canvas.create_window(0, 0, window=self.filters, anchor="nw")
        self.filters.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.bind_all(event, self.scroll_filters, add="+")

    def build_table(self, body):
        main = ttk.Frame(body)
        main.pack(side="left", fill="both", expand=True)
        search_row = ttk.Frame(main)
        search_row.pack(fill="x", pady=(0, 8))
        ttk.Label(search_row, text="Search", style="Muted.TLabel").pack(side="left", padx=(0, 8))
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self.schedule_search())
        ttk.Entry(search_row, textvariable=self.search).pack(side="left", fill="x", expand=True)
        table = ttk.Frame(main)
        table.pack(fill="both", expand=True)
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, show="headings", selectmode="extended")
        ys = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        xs = ttk.Scrollbar(table, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        self.tree.bind("<Double-1>", self.double_click)

    # ---------------------------------------------------------------- data -> screen
    def rescan(self):
        folder = self.settings["music_dir"]
        exists = os.path.isdir(folder)
        self.present = set(core.scan_folder(folder)) if exists else set()
        self.lib.sync(self.present)
        self.refresh()
        self.status.set(f"{len(self.present)} songs in {folder}" if exists
                        else "Music folder not found. Click 'Music folder' to choose it.")

    def selections(self):
        return {col: {box.get(i) for i in box.curselection()}
                for col, box in self.listboxes.items() if box.curselection()}

    def refresh(self):
        """Reload from the database and rebuild filters, keeping the current choices."""
        chosen = self.selections()
        self.cols = self.lib.columns()
        self.data = self.lib.rows(self.present)
        if self.sort_state[0] > len(self.cols):
            self.sort_state = (0, False)

        for child in self.filters.winfo_children():
            child.destroy()
        self.listboxes = {}
        for col in self.cols:
            values = self.lib.values(col)
            ttk.Label(self.filters, text=pretty(col), style="Side.TLabel").pack(anchor="w", pady=(8, 2))
            box = listbox(self.filters, selectmode="multiple", height=max(1, len(values)))
            box.pack(fill="x", padx=(0, 4))
            for i, value in enumerate(values):
                box.insert("end", value)
                if value in chosen.get(col, ()):
                    box.selection_set(i)
            box.bind("<<ListboxSelect>>", lambda e: self.refresh_table())
            self.listboxes[col] = box

        headings = ["Song", *self.cols]
        self.tree.configure(columns=[f"c{i}" for i in range(len(headings))])
        for i, heading in enumerate(headings):
            self.tree.heading(f"c{i}", text=pretty(heading), anchor="w",
                              command=lambda i=i: self.sort_by(i))
            self.tree.column(f"c{i}", width=int((300 if i == 0 else 100) * self.scale),
                             minwidth=int(70 * self.scale), stretch=i == 0)
        self.refresh_table()

    def refresh_table(self):
        chosen, needle = self.selections(), self.search.get().strip().casefold()
        positions = {col: i + 1 for i, col in enumerate(self.cols)}
        # OR inside one category, AND between categories
        rows = [row for row in self.data
                if all(str(row[positions[c]]) in wanted for c, wanted in chosen.items())
                and (not needle or needle in " ".join(str(v or "") for v in row).casefold())]
        index, reverse = self.sort_state
        rows.sort(key=lambda r: str(r[index] or "").casefold(), reverse=reverse)
        self.shown = [r[0] for r in rows]
        selected, visible = self.tree.selection(), set(self.shown)
        self.tree.delete(*self.tree.get_children())
        for name, *values in rows:
            title = os.path.splitext(os.path.basename(name))[0]
            self.tree.insert("", "end", iid=name,
                             values=[title, *(EMPTY if v is None else v for v in values)])
        self.tree.selection_set([s for s in selected if s in visible])
        self.export_button.configure(text=f"Export playlist ({len(rows)})",
                                     state="normal" if rows else "disabled")

    def schedule_search(self):
        """Wait for a pause in typing before redrawing a large table."""
        if self.search_timer:
            self.root.after_cancel(self.search_timer)
        self.search_timer = self.root.after(150, self.refresh_table)

    def sort_by(self, index):
        self.sort_state = (index, self.sort_state == (index, False))
        self.refresh_table()

    def clear_filters(self):
        for box in self.listboxes.values():
            box.selection_clear(0, "end")
        self.search.set("")
        self.refresh_table()

    def scroll_filters(self, event):
        inside = str(event.widget).startswith(str(self.side_canvas))
        if inside and self.filters.winfo_height() > self.side_canvas.winfo_height():
            up = event.num == 4 or event.delta > 0
            self.side_canvas.yview_scroll(-3 if up else 3, "units")

    # ---------------------------------------------------------------- dialogs
    def dialog(self, title):
        win = tk.Toplevel(self.root, bg=BG)
        win.title(title)
        win.transient(self.root)
        win.resizable(False, False)
        frame = ttk.Frame(win, padding=16)
        frame.pack(fill="both", expand=True)
        win.wait_visibility()
        win.grab_set()
        return win, frame

    def attempt(self, parent, action):
        """Run a database change and show a message if it is refused."""
        try:
            action()
            return True
        except (ValueError, sqlite3.Error) as e:
            messagebox.showerror("Not possible", str(e), parent=parent)
            return False

    def open_settings(self):
        win, frame = self.dialog("Settings")
        entries = {}
        for row, (key, label) in enumerate((("api_key", "Gemini API key"), ("model", "Model"))):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 12))
            entry = ttk.Entry(frame, width=46, show="•" if key == "api_key" else "")
            entry.insert(0, self.settings[key])
            entry.grid(row=row, column=1, pady=4)
            entries[key] = entry
        search = tk.BooleanVar(value=self.settings["web_search"])
        ttk.Checkbutton(frame, text="Web search for songs left as Unknown", variable=search).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Label(frame, style="Muted.TLabel",
                  text="Search may need a paid API plan and can cost extra.\n"
                       "The key is saved as plain text in settings.json. Don't share it.").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

        def save():
            for key, entry in entries.items():
                self.settings[key] = entry.get().strip() or core.DEFAULT_SETTINGS[key]
            self.settings["web_search"] = bool(search.get())
            core.save_settings(self.settings)
            win.destroy()

        ttk.Button(frame, text="Save", style="Accent.TButton", command=save).grid(
            row=4, column=1, sticky="e", pady=(12, 0))

    def manage_categories(self):
        win, frame = self.dialog("Categories")
        ttk.Label(frame, text="Category").grid(row=0, column=0, sticky="w")
        picker = ttk.Combobox(frame, state="readonly", width=32)
        picker.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2, 8))
        ttk.Label(frame, text="Description sent to the AI").grid(row=2, column=0, sticky="w")
        hint = ttk.Entry(frame, width=56)
        hint.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(2, 6))
        is_open = tk.BooleanVar()
        ttk.Checkbutton(frame, text="AI may add new values", variable=is_open).grid(
            row=4, column=0, columnspan=2, sticky="w")
        ttk.Label(frame, text="Values").grid(row=5, column=0, sticky="w", pady=(10, 2))
        values = listbox(frame, height=12)
        values.grid(row=6, column=0, columnspan=2, sticky="nsew")
        side = ttk.Frame(frame)
        side.grid(row=6, column=2, sticky="n", padx=(8, 0))
        loaded = {"name": ""}

        def load(name=None):
            cols = self.lib.columns()
            name = name if name in cols else (cols[0] if cols else "")
            loaded["name"] = name
            picker.configure(values=cols)
            picker.set(name)
            hint.delete(0, "end")
            values.delete(0, "end")
            if name:
                category = self.lib.category(name)
                hint.insert(0, category.hint)
                is_open.set(category.open)
                for value in category.choices:
                    values.insert("end", value)

        def save_details():
            if loaded["name"]:
                self.attempt(win, lambda: self.lib.update_category(
                    loaded["name"], hint.get(), is_open.get()))

        def switch(_event=None):
            save_details()
            load(picker.get())

        def selected_value():
            picked = values.curselection()
            return values.get(picked[0]) if picked else None

        def ask(title, prompt, start=""):
            answer = simpledialog.askstring(title, prompt, initialvalue=start, parent=win)
            win.grab_set()
            return answer

        def change(action):
            save_details()
            self.attempt(win, action)
            load(loaded["name"])
            self.refresh()

        def add_value():
            name = loaded["name"]
            answer = ask("Add value", "New value:") if name else None
            if answer:
                change(lambda: self.lib.add_value(name, answer))

        def rename_value():
            name, old = loaded["name"], selected_value()
            if not old:
                return
            new = ask("Rename or merge", "New name (type an existing value to merge):", old)
            if new and new != old:
                change(lambda: self.lib.rename_value(name, old, new))

        def remove_value():
            name, old = loaded["name"], selected_value()
            if old and messagebox.askyesno(
                    "Remove value", f"Remove '{old}'? Songs using it become unclassified.", parent=win):
                change(lambda: self.lib.remove_value(name, old))

        def new_category():
            name = ask("New category", "Name (e.g. Vocal Type):")
            if not name:
                return
            first = ask("New category", "Starting values, comma-separated (optional):") or ""
            save_details()
            made = []
            if self.attempt(win, lambda: made.append(self.lib.add_category(name, first.split(",")))):
                load(made[0])
                self.refresh()

        def delete_category():
            name = loaded["name"]
            if not name or not messagebox.askyesno(
                    "Delete category",
                    f"Delete '{name}' and its labels for all songs?\n\nThis cannot be undone. "
                    "Your music files are not touched.", icon="warning", default="no", parent=win):
                return
            if self.attempt(win, lambda: self.lib.delete_category(name)):
                self.sort_state = (0, False)
                load()
                self.refresh()

        def close():
            save_details()
            win.destroy()

        for label, command in (("Add value", add_value), ("Rename / merge", rename_value),
                               ("Remove value", remove_value)):
            ttk.Button(side, text=label, command=command).pack(fill="x", pady=(0, 6))
        footer = ttk.Frame(frame)
        footer.grid(row=7, column=0, columnspan=3, sticky="ew", pady=(14, 0))
        ttk.Button(footer, text="New category", command=new_category).pack(side="left")
        ttk.Button(footer, text="Delete category", command=delete_category).pack(side="left", padx=8)
        ttk.Button(footer, text="Done", style="Accent.TButton", command=close).pack(side="right")
        picker.bind("<<ComboboxSelected>>", switch)
        win.protocol("WM_DELETE_WINDOW", close)
        load()

    def double_click(self, event):
        if self.tree.identify_row(event.y):
            self.edit_selected()

    def edit_selected(self):
        names = list(self.tree.selection())
        if not names:
            messagebox.showinfo("Edit", "Select one or more songs first.")
            return
        cols = self.lib.columns()
        current = {r[0]: r[1:] for r in self.lib.rows(set(names))}
        win, frame = self.dialog(f"Edit {len(names)} song(s)")
        boxes = {}
        for row, col in enumerate(cols):
            found = {current[n][row] or "" for n in names}
            start = found.pop() if len(found) == 1 else ""
            ttk.Label(frame, text=pretty(col)).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=3)
            box = ttk.Combobox(frame, width=30, values=[*self.lib.category(col).choices, core.UNKNOWN])
            box.set(start)
            box.grid(row=row, column=1, pady=3)
            boxes[col] = (box, start)

        def save():
            changes = {c: b.get().strip() for c, (b, start) in boxes.items()
                       if b.get().strip() and b.get().strip() != start}
            if changes and not self.attempt(win, lambda: self.lib.set_values(names, changes)):
                return
            win.destroy()
            self.refresh()

        ttk.Label(frame, style="Muted.TLabel",
                  text="Blank fields stay unchanged. You can type a new value.\n"
                       "The AI learns from your corrections.").grid(
            row=len(cols), column=0, columnspan=2, sticky="w", pady=(8, 0))
        ttk.Button(frame, text="Save", style="Accent.TButton", command=save).grid(
            row=len(cols) + 1, column=1, sticky="e", pady=(8, 0))

    # ---------------------------------------------------------------- actions
    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.settings["music_dir"])
        if folder:
            self.settings["music_dir"] = os.path.normpath(folder)
            core.save_settings(self.settings)
            self.clear_filters()
            self.rescan()

    def redo_selected(self):
        names = list(self.tree.selection())
        if not names:
            messagebox.showinfo("Redo", "Select one or more songs first.")
        elif self.ensure_key() and messagebox.askyesno(
                "Redo", f"Classify {len(names)} song(s) again? Your manual corrections are kept."):
            self.lib.reset(names)
            self.classify()

    def ensure_key(self):
        if not self.settings["api_key"]:
            key = os.environ.get("GEMINI_API_KEY") or simpledialog.askstring(
                "API key", "Paste your Gemini API key:", show="•")
            if key and key.strip():
                self.settings["api_key"] = key.strip()
                core.save_settings(self.settings)
        return bool(self.settings["api_key"])

    def classify(self):
        if self.running:
            return
        self.rescan()
        searching = self.settings["web_search"] and self.lib.search_pending(self.present)
        if not (self.lib.pending(self.present) or searching):
            if self.present:
                messagebox.showinfo("Up to date", "Every song is already classified.")
            return
        if not self.ensure_key():
            return
        self.cancel.clear()
        self.set_running(True)
        self.status.set("Starting…")
        threading.Thread(target=core.run_classification, daemon=True,
                         args=(self.lib.path, dict(self.settings), set(self.present),
                               self.queue.put, self.cancel)).start()
        self.root.after(100, self.poll)

    def set_running(self, running):
        self.running = running
        for button in self.locked:
            button.configure(state="disabled" if running else "normal")
        self.cancel_button.configure(state="normal" if running else "disabled")

    def poll(self):
        latest = None
        while not self.queue.empty():
            message = self.queue.get_nowait()
            if message[0] == "done":
                self.finish(message[1])
                return
            latest = message
        if latest:
            _, label, done, total, tokens = latest
            self.progress.configure(maximum=total, value=done)
            self.status.set(f"{label}: {done}/{total} songs · {tokens:,} tokens")
            if done:
                self.refresh()
        self.root.after(100, self.poll)

    def finish(self, report):
        self.set_running(False)
        self.refresh()
        summary = f"Labelled {report['saved']} of {report['total']} using {report['tokens']:,} tokens."
        self.status.set(summary)
        lines = [summary]
        if report["learned"]:
            added = sorted(f"{pretty(c)}: {v}" for c, v in report["learned"])
            more = f"\n…and {len(added) - 15} more" if len(added) > 15 else ""
            lines.append("New values added (rename or merge them under Categories):\n"
                         + "\n".join(added[:15]) + more)
        if report["errors"]:
            lines.append(f"{report['errors'][-1]}\nFinished work is saved. "
                         "Click Scan & Classify to retry the rest.")
            messagebox.showerror("Classification problem", "\n\n".join(lines))
        elif report["learned"] or report["saved"] < report["total"]:
            messagebox.showinfo("Done", "\n\n".join(lines))

    def export(self):
        if not self.shown:
            return
        path = filedialog.asksaveasfilename(initialdir=core.APP_DIR, defaultextension=".m3u8",
                                            filetypes=[("M3U8 playlist", "*.m3u8")])
        if not path:
            return
        try:
            count = core.write_playlist(path, self.settings["music_dir"], self.shown)
        except OSError as e:
            messagebox.showerror("Export failed", str(e))
            return
        self.status.set(f"Saved {count} songs to {path}")


def main():
    if os.name == "nt":  # sharp text on high-DPI Windows screens
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
