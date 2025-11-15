from typing import Literal
from networkx.classes import is_empty
from pyquil import get_qc, Program
from pyquil.gates import *
import numpy as np
import random

class Player:
    def __init__(self, id: Literal[1, 2]):
        self.id = id
        self.hand = []
        self.score = 0
    
    def draw_card(self):
        global cards
        if cards:
            card = cards.pop()
            self.hand.append(card)
            return card
        else:
            self.hand.append("Empty")
            print(cards)
            return None
    

cards = [
        "X", "Y", "Z", "I", "H", "S",  # Added one more S here
        "Measure", "Measure", "Measure", "Measure"
    ]


cards_copy = [
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S",  # Added one more S here
        "Measure", "Measure", "Measure", "Measure"
    ]

player1 = Player(1)
player2 = Player(2)
player1_turn = True  # True if it's player 1's turn, False for player 2


qvm = get_qc('4q-qvm')
ball_history = []
ball_in_play = False
turn_count = 0

turn_program = Program()
ro = turn_program.declare('ro', 'BIT', 4)

ball_state = "|0>"