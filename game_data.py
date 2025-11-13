from typing import Literal

class Player:
    def __init__(self, id: Literal[1, 2]):
        self.id = id
        self.hand = []
        self.score = 0
    
    def draw_card(self):
        global testing_cards
        if testing_cards:
            card = testing_cards.pop()
            self.hand.append(card)
            print(testing_cards)
            return card
        else:
            self.hand.append("Empty")
            print(cards)
            return None
    

score = [0, 0]  # [player1_score, player2_score]
player1_turn = True  # True if it's player 1's turn, False for player 2

qubit_states = ["0", "1", "+", "-", "i", "-i"]  # possible qubit states
current_qubit_state = "0"  # initial qubit state

cards = [
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S",  # Added one more S here
        "Measurement", "Measurement", "Measurement", "Measurement"
    ]

testing_cards = [str(i) for i in range(14, 10, -1)]  # cards for testing purposes

player1 = Player(1)
player2 = Player(2)