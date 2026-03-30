'''
Interface graphique Tkinter pour le Quizz.
'''

__author__ = "Ernest Rouyrre"

import tkinter as tk
from tkinter import messagebox
import json, os
from quiz import Quiz, load_json_question
from user import User, load_json_user, save_json_user

BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
USERS_FILE     = os.path.join(BASE_DIR, "data", "users.json")
QUESTIONS_FILE = os.path.join(BASE_DIR, "data", "questions.json")


class QuizApp(tk.Tk):

    def __init__(self):
        '''
        Initialisation de l'interface graphique.
        '''
        super().__init__()
        self.title("Quizz")
        self.geometry("500x400")
        self.resizable(False, False)
        self.current_user  = None
        self.questions     = load_json_question(QUESTIONS_FILE) if os.path.exists(QUESTIONS_FILE) else []
        self.show_login()

    def clear(self):
        '''
        Efface le contenu de la fenêtre.
        '''
        for w in self.winfo_children():
            w.destroy()

    def label(self, parent, text, **kw):
        '''
        Création d'un raccourci pour Label.
        '''
        tk.Label(parent, text=text, **kw).pack(pady=4)

    # ── Login ──────────────────────────────────

    def show_login(self):
        '''
        Affichage de la fenêtre de connexion.
        '''
        self.clear()
        self.label(self, "QUIZZ", font=("", 20, "bold"))
        self.label(self, "Entrez votre pseudo :")

        self.name_var = tk.StringVar() # Création de la variable de texte
        entry = tk.Entry(self, textvariable=self.name_var, width=28) # Création de l'entry (champ de texte)
        entry.pack(pady=6)
        entry.focus()
        entry.bind("<Return>", lambda e: self.login()) # Lorsque l'utilisateur appuie sur la touche "entrer", appel de la fonction login

        self.msg = tk.Label(self, text="", fg="red")
        self.msg.pack()

        tk.Button(self, text="Connexion", command=self.login, width=20).pack(pady=4)
        tk.Button(self, text="Quitter",   command=self.quit,   width=20).pack(pady=2)

    def login(self):
        '''
        Connexion de l'utilisateur.
        '''
        name = self.name_var.get().strip() 
        if not name: # Si le pseudo est vide alors on affiche un message
            self.msg.config(text="Le pseudo ne peut pas être vide.")
            return
        user = load_json_user(USERS_FILE, name)
        self.current_user = user if user else User(name)
        if not user: # Si l'utilisateur n'existe pas, on le créer
            save_json_user(USERS_FILE, self.current_user)
        self.show_menu()

    # ── Menu ───────────────────────────────────

    def show_menu(self):
        '''
        Affichage du menu principal.
        '''
        self.clear()
        self.label(self, f"Bienvenue, {self.current_user.name}", font=("", 14, "bold"))
        self.label(self, f"{self.current_user.statistics['game_count']} partie(s) jouée(s)")

        tk.Button(self, text="Jouer",                 command=self.show_theme_select, width=24).pack(pady=5)
        tk.Button(self, text="Mes statistiques",      command=self.show_stats,        width=24).pack(pady=5)
        tk.Button(self, text="Scoreboard",            command=self.show_scoreboard,   width=24).pack(pady=5)
        tk.Button(self, text="Changer d'utilisateur", command=self.show_login,        width=24).pack(pady=5)
        tk.Button(self, text="Quitter",               command=self.quit,               width=24).pack(pady=5)

    # ── Sélection du thème ─────────────────────

    def show_theme_select(self):
        '''
        Affichage de la fenêtre de choix de thème.
        '''
        if not self.questions:
            messagebox.showerror("Erreur", f"Fichier introuvable :\n{QUESTIONS_FILE}")
            return
        self.clear()
        self.label(self, "Choisir un thème", font=("", 14, "bold"))

        themes = sorted(set(q.theme for q in self.questions)) # Création de la liste des thèmes en fonction du fichier questions.json
        self.theme_var = tk.StringVar(value=themes[0]) # Création de la variable de texte du thème
        for theme in themes: # Création des boutons de thème
            tk.Radiobutton(self, text=theme, variable=self.theme_var,
                           value=theme, anchor="w").pack(fill="x", padx=80, pady=2) # Radiobutton = choix multiple

        tk.Button(self, text="Lancer", command=self.start_quiz, width=20).pack(pady=8)
        tk.Button(self, text="Retour", command=self.show_menu,  width=20).pack(pady=2)

    # ── Session de jeu ─────────────────────────

    def start_quiz(self):
        '''
        Lancement de la session de jeu.
        '''
        sub = Quiz("Tout", self.questions).sub_quiz(self.theme_var.get())
        if sub is None:
            messagebox.showerror("Erreur", "Aucune question pour ce thème.")
            return
        self.quiz_questions = sub.random_set().get_questions()
        self.quiz_answers   = []
        self.quiz_index     = 0
        self.quiz_theme     = self.theme_var.get()
        self.show_question()

    def show_question(self):
        '''
        Affichage de la fenêtre de question.
        '''
        self.clear()
        idx, total = self.quiz_index, len(self.quiz_questions)
        q = self.quiz_questions[idx]

        self.label(self, f"Question {idx+1}/{total} — {self.quiz_theme}")
        self.label(self, q.question, wraplength=420, justify="left")

        self.answer_var = tk.StringVar() # Création de la variable de texte de la réponse
        entry = tk.Entry(self, textvariable=self.answer_var, width=32) # Création de l'entrée (champ de texte)
        entry.pack(pady=8)
        entry.focus()
        entry.bind("<Return>", lambda e: self.submit()) # Lorsque l'utilisateur appuie sur la touche "entrer", appel de la fonction submit

        tk.Button(self, text="Valider",    command=self.submit,    width=18).pack(pady=4)
        tk.Button(self, text="Abandonner", command=self.show_menu, width=18).pack(pady=2)

    def submit(self):
        '''
        Evalue la réponse de l'utilisateur.
        '''
        q          = self.quiz_questions[self.quiz_index]
        answer     = self.answer_var.get().strip()
        is_correct = answer.lower() == q.answer.strip().lower()
        self.quiz_answers.append({"question": q, "given": answer,
                                   "correct": q.answer, "ok": is_correct})
        self.quiz_index += 1
        self.show_feedback(is_correct, answer, q.answer)

    def show_feedback(self, is_correct, given, correct):
        '''
        Affichage de la fenêtre de feedback de la question.
        '''
        self.clear()
        msg, color = ("Bonne réponse !", "green") if is_correct else ("Mauvaise réponse", "red")
        self.label(self, msg, fg=color, font=("", 14, "bold"))
        if not is_correct:
            self.label(self, f"Votre réponse : {given}")
            self.label(self, f"Bonne réponse : {correct}")

        # On differencie le bouton entre la dernière question et les autres
        is_last  = self.quiz_index >= len(self.quiz_questions)
        next_lbl = "Voir les résultats" if is_last else "Suivant"
        next_cmd = self.show_results   if is_last else self.show_question
        tk.Button(self, text=next_lbl, command=next_cmd, width=20).pack(pady=16)

    def show_results(self):
        '''
        Affichage des résultats globaux du test après la derniere question.
        '''
        # Mise à jour des statistiques et des scores dans le fichier json
        score, total = sum(a["ok"] for a in self.quiz_answers), len(self.quiz_answers)
        self.current_user.update_score(self.quiz_theme, score)
        self.current_user.update_statistics(score)
        save_json_user(USERS_FILE, self.current_user)

        self.clear()
        self.label(self, f"Résultats — {self.quiz_theme}", font=("", 14, "bold"))
        self.label(self, f"{score} / {total}")

        # Affichage des questions et des résultats
        frame = tk.Frame(self)
        frame.pack(fill="both", expand=True, padx=20)
        sb = tk.Scrollbar(frame) # Création de la barre de scroll si besoin
        lb = tk.Listbox(frame, yscrollcommand=sb.set, width=60, height=10) # Création de la liste des questions
        sb.config(command=lb.yview) # Configuration de la barre de scroll
        sb.pack(side="right", fill="y") # Placement de la barre de scroll
        lb.pack(side="left", fill="both", expand=True) # Placement de la liste

        # Affichage des questions et des résultats dans la liste
        for i, a in enumerate(self.quiz_answers):
            icon = "V" if a["ok"] else "X"
            lb.insert(tk.END, f"{icon} Q{i+1}: {a['question'].question[:40]}… → {a['correct']}")

        tk.Button(self, text="Rejouer", command=self.show_theme_select, width=18).pack(pady=6)
        tk.Button(self, text="Menu",    command=self.show_menu,         width=18).pack(pady=2)

    # ── Statistiques ───────────────────────────

    def show_stats(self):
        '''
        Affichage des statistiques du joueur.
        '''
        self.clear()
        u, s = self.current_user, self.current_user.statistics
        self.label(self, f"Statistiques — {u.name}", font=("", 14, "bold"))
        self.label(self, f"Parties jouées : {s['game_count']}")
        self.label(self, f"Score global   : {s['global_score']}")
        self.label(self, f"Moyenne        : {s['average_score']} pts")

        tk.Label(self, text="Meilleurs scores :").pack(pady=(10, 2))
        for sc in sorted(u.scores, key=lambda x: x["score"], reverse=True):
            tk.Label(self, text=f"  {sc['theme']} — {sc['score']} pts ({sc['date']})").pack()

        tk.Button(self, text="Retour", command=self.show_menu, width=20).pack(pady=12)

    # ── Scoreboard ─────────────────────────────

    def show_scoreboard(self):
        '''
        Affichage du scoreboard.
        Les utilisateurs sont classés par leur score global décroissant.
        Le nombre de parties jouées est également affiché.
        '''
        self.clear()
        self.label(self, "Scoreboard", font=("", 14, "bold"))

        ranking = []
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, encoding="utf-8") as f:
                data = json.load(f)
            # Classer les utilisateurs par leur score global decroissant
            ranking = sorted(
                [(n, d.get("statistics", {}).get("global_score", 0),
                     d.get("statistics", {}).get("game_count",  0))
                 for n, d in data.items()],
                key=lambda x: x[1], reverse=True
            )

        frame = tk.Frame(self)
        frame.pack(fill="both", expand=True, padx=20)
        sb = tk.Scrollbar(frame) # Création de la barre de scroll
        lb = tk.Listbox(frame, yscrollcommand=sb.set, width=50, height=12) # Création de la liste
        sb.config(command=lb.yview) # Configuration de la barre de scroll
        sb.pack(side="right", fill="y") # Placement de la barre de scroll
        lb.pack(side="left", fill="both", expand=True) # Placement de la liste

        # Affichage des utilisateurs dans la liste
        for i, (name, gs, gc) in enumerate(ranking):
            lb.insert(tk.END, f"  {i+1}. {name} — {gs} pts ({gc} parties)")

        tk.Button(self, text="Retour", command=self.show_menu, width=20).pack(pady=8)