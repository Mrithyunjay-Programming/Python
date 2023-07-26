from flask import Flask, render_template

app = Flask(__name__)

@app.route("/blog")
def website():
    return render_template("index.html")

