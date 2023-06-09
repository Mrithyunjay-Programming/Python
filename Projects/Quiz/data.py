import requests
import html


class Data:
    def __init__(self):
        response = requests.get("https://opentdb.com/api.php?amount=10&category=18&difficulty=medium&type=boolean")
        self.results = response.json()

    def get_questions(self):
        questions = []
        for result in self.results["results"]:
            question = html.unescape(result["question"])
            questions.append(question)

        return questions

    def get_answer(self):
        answers = []
        for answer in self.results["results"]:
            answers.append(answer["correct_answer"])

        return answers