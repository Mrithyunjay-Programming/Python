from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def webpage():
    return render_template("index.html")

@app.route("/aboutme")
def about_me_page():
    return "about me"

@app.route("/contact")
def contact_page():
    return "contact me"
