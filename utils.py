'''
Gère les fonctions utiles au jeu.
'''


__author__ = "Ernest Rouyrre"


import os


def clear_screen():
    '''
    Efface le terminal.
    '''
    os.system('cls' if os.name == 'nt' else 'clear')
