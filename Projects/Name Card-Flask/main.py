import requests
from flask import Flask
from flask import render_template

app = Flask(__name__)

@app.get("/<name>")
def send_data(name):
    age_api = requests.get(f"https://api.agify.io/?name={name}")
    gender_api = requests.get(f"https://api.genderize.io/?name={name}")
    
    age_response = age_api.json()
    gender_response = gender_api.json()
    
    age = age_response["age"]
    gender = gender_response["gender"]
    return render_template("index.html", name=name, age=age, gender=gender)

if __name__ == "__main__":
    app.run(debug=True)
