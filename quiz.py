'''
Gère les questions du quizz,
les catégories, les réponses, etc.
'''


__author__ = "Ernest Rouyrre"


import os
import random
import json
from utils import *


class Question:
    '''
    Représente une question du quizz.
    '''
    class_id = 0

    def __init__(self, question: str, answer: str, theme: str, id: int = None):
        '''
        Initialise une question du quizz.
        '''
        self.question = question
        self.answer = answer
        self.theme = theme
        if id is None:
            self.id = Question.class_id
            Question.class_id += 1
    
    def ask(self):
        '''
        Demande la question au joueur.
        '''
        clear_screen()
        print(self.question)
        answer = input("Réponse: ")
        clear_screen()
        return answer.lower(), self.answer.lower()


class Quiz:
    '''
    Représente un quizz.
    '''
    def __init__(self, theme: str, questions: list[Question] = None):
        '''
        Initialise un quizz.
        '''
        self.questions = []
        if not questions is None:
            self.create_quiz(questions)
        self.theme = theme
    
    def n_questions(self, n: int):
        '''
        Renvoie un nouveau quizz avec les n premieres questions.
        '''
        n_quiz = Quiz(self.theme)
        n_quiz.create_quiz(self.questions[:n])
        return n_quiz
    
    def ask_theme(self):
        '''
        Demande le thème au joueur.
        '''
        theme = input("Quel thème voulez-vous ? ")
        return theme

    def add_question(self, question: Question):
        '''
        Ajoute une question au quizz.
        '''
        if question not in self.questions:
            self.questions.append(question)

    def get_questions(self):
        '''
        Renvoie les questions du quizz.
        '''
        return self.questions

    def create_quiz(self, questions: list[Question]):
        '''
        Créer un quizz avec des questions.
        '''
        for question in questions:
            self.add_question(question)

    def sub_quiz(self, theme: str):
        '''
        Renvoie le sous-quiz avec les questions du thème.
        '''
        sub_quiz = Quiz(theme)
        for question in self.get_questions():
            if question.theme == theme:
                sub_quiz.add_question(question)
        if sub_quiz.get_questions() == []:
            print("ERREUR: Aucune question pour ce thème")
            return None
        return sub_quiz
    
    def random_set(self):
        '''
        Créer un quizz avec 20 questions au hasard.
        '''
        random.shuffle(self.questions)
        rand_quiz = self.n_questions(20)
        return rand_quiz

    def ask_quiz(self):
        '''
        Lance le quizz, enregistre les réponses,
        calcul le score et fait un résumé.
        '''
        lst_a = []
        lst_ca = []
        score = 0
        for question in self.questions:
            answer, correct_answer = question.ask()
            lst_a.append(answer)
            lst_ca.append(correct_answer)
            score += score_func(question, answer)
        return score, lst_a, lst_ca, self.questions


def score_func(question: Question, answer: str):
    '''
    Renvoie le score d'une question.
    '''
    if answer.lower() == question.answer.lower():
        return 1
    else:
        return 0


def compte_rendu(score: int, lst_a: list, lst_ca: list, questions: list[Question]):
    '''
    Affiche un compte rendu des 20 questions.
    '''
    for i in range(len(lst_a)):
        print(f"Question {i}: {questions[i].question}" +
              f"| Votre réponse: {lst_a[i]}" +
              f"| La bonne réponse: {lst_ca[i]}")
        print("-" * 30)
    print(f"Score: {score}/{len(lst_a)}")

def save_json_question(file, data):
    '''
    Sauvegarde une question dans un fichier JSON,
    Le fichier est cree si il n'existe pas,
    Sinon il est rempli.
    La fonction est flexible vis à vis de data:
        - si c'est une question, ne l'ajoute pas en double
        - si c'est un quizz, ajoute toutes les questions
    '''

    # On cree le fichier si il n'existe pas
    if not os.path.exists(file):
        with open(file, "w") as f:
            json.dump([], f)

    if type(data) == Question:
        # Si c'est une question alors transforme la data en dictionnaire
        # On ajoute la question si elle n'existe pas
        data = data.__dict__
        with open(file, "r") as f:
            questions = json.load(f)
            questions = eval(str(questions))
            for question in questions:
                if question["question"] == data["question"]:
                    return None
            questions.append(data)
        with open(file, "w") as f:
             json.dump(questions, f, indent=4)
            
    elif type(data) == Quiz:
        # Si c'est un quizz alors c'est une liste de dictionnaires
        # On ajoute toutes les questions
        for question in data.get_questions():
            save_json_question(file, question)


def load_json_question(file):
    '''
    Charge depuis un fichier JSON un dictionnaire
    correspondant.
    '''
    with open(file, "r") as f:
        data = json.load(f)
    data_b = []
    for question in data:
        question = Question(question["question"],
                            question["answer"],
                            question["theme"],
                            question["id"])
        data_b.append(question)
    return data_b