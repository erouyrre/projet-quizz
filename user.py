'''
Gère les scores, les statistiques et la progression
des utilisateurs.
'''


__author__ = "Ernest Rouyrre"


from datetime import datetime
from utils import *
import json
import os


class User:
    '''
    Représente un utilisateur.
    '''
    def __init__(self, name: str, scores: list = None, statistics: dict = None):
        '''
        Initialise un utilisateur.
        '''        
        self.name = name

        # Enregistrement des meilleurs scores
        if scores is None:
            self.scores = []
        else:
            self.scores = scores

        # Enregistrement des statistiques
        if statistics is None:
            self.statistics = {"global_score": 0, "game_count": 0, "average_score": 0}
        else:
            self.statistics = statistics

    def update_score(self, theme: str, score: int):
        '''
        Ajoute un score au joueur.
        '''
        score_dict = {
            "theme": theme,
            "score": score,
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        print(score_dict)
        print(self.scores)
        if self.scores == []:
            self.scores.append(score_dict)
            return
        for past_score in self.scores:
            # Si le thème est le meme alors on met a jour
            if past_score["theme"] == theme:

                # Si le score est meilleur alors on met a jour
                if past_score["score"] < score:
                    past_score["score"] = score
                    past_score["date"] = datetime.now().strftime("%Y-%m-%d")
                    return
                
                # Sinon on ne fait rien
                else:
                    return
        
        # Si on a trouvé aucune correspondance alors on ajoute le score
        self.scores.append(score_dict)

    def get_scores(self):
        '''
        Renvoie les meilleurs scores du joueur.
        '''
        return [score for score in self.scores]

    def get_score_theme(self, theme: str):
        '''
        Renvoie le score du joueur selon le thème.
        '''
        return [score for score in self.scores if score["theme"] == theme][0]

    def update_statistics(self, score: int):
        '''
        Met à jour les statistiques du joueur.
        '''
        self.statistics["global_score"] = sum(score["score"] for score in self.scores)
        average = self.statistics["average_score"]
        game_count = self.statistics["game_count"]
        new_average = (average * game_count + score) / (game_count + 1)
        self.statistics["average_score"] = round(new_average, 2)
        self.statistics["game_count"] += 1


def load_json_user(file, username):
    '''
    Charge depuis un utilisateur depuis un fichier JSON.
    '''
    if os.path.exists(file) is False:
        with open(file, "w") as f:
            json.dump({}, f)
    with open(file, "r") as f:
        data = json.load(f)
    for user in data:
        user = User(user, data[user]["score"], data[user]["statistics"])
        if user.name == username:
            return user
    return None


def save_json_user(file, data):
    '''
    Sauvegarde un utilisateur dans un fichier JSON,
    Le fichier est cree si il n'existe pas,
    Sinon il est rempli.
    Si c'est un utilisateur, met à jour ses meilleurs scores
    '''

    # On cree le fichier si il n'existe pas
    if not os.path.exists(file):
        with open(file, "w") as f:
            json.dump({}, f)

    if type(data) == User:
        # Si c'est un utilisateur alors transforme la data en dictionnaire
        # On met à jour ses meilleurs scores
        data = data.__dict__
        username = data["name"]
        data = {username: {"score": data["scores"], "statistics": data["statistics"]}}
        with open(file, "r") as f:
            users_lst = json.load(f)
            users_lst[username] = data[username]
        with open(file, "w") as f:
             json.dump(users_lst, f, indent=4)


def does_user_exist(file, username):
        '''
        Verifie si un utilisateur existe dans le fichier JSON.
        '''
        data = load_json_user(file, username)
        if data is not None:
            return True
        return False
    

def ask_username():
        '''
        Demande le pseudo au joueur.
        '''
        clear_screen()
        username = input("Quel est votre pseudo ? ")
        clear_screen()
        return username


def ever_played():
        '''
        Demande si le joueur a joué au jeu.
        '''
        clear_screen()
        ever_played = input("Avez-vous joué au jeu avant ? (oui/non) ")
        clear_screen()
        if ever_played.lower() == "oui":
            ever_played = True
        else:
            ever_played = False
        return ever_played