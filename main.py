'''
Fichier principal.
Lance l'interface graphique du quizz.
'''

__author__ = "Ernest Rouyrre"

from gui import QuizApp


def main():
    app = QuizApp()
    app.mainloop()


if __name__ == "__main__":
    main()
