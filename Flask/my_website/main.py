from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def main_page():
    if request.method == "POST":
        username = request.form.get("name")
        email = request.form.get("email")
        print(f"{username}, {email}")
    
    else:
        return render_template("index.html")
