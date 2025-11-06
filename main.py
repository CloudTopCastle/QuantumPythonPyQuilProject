from networkx.classes import is_empty
from pyquil import get_qc, Program
from pyquil.gates import *
import random

qvm = get_qc('2q-qvm')

# For the main runtime
# Buttons and menus need to be handled by process
# Game logic involving turns, changing states, start and end, etc should be handled through-
#   -signals as they don't need to be checking every frame

# For the Visuals
# Any visuals should be called through functions such as change_football_location(arg)-
#   -so that they don't interupt the logic

# Functions for other logic handleing and quantum

# Shuffle the deck -> returns shuffled deck
def shuffle_array(arg_array):
    # Initialize deck to return
    array_to_shuffle_into = random.shuffle(arg_array)
    # Return array
    return arg_array

# quantum kickoff -> returns position of the ball
def put_ball_into_play(arg_program):
    #football_start_position = random.randint(0, 1)
    football_start_position = 1
    print(f'start_position: {football_start_position}')

    if football_start_position == 0:
        pass
    else:
        arg_program += X(0)
    print()
    return(football_start_position)

# Handle playing cards through console -> returns played card
def handle_card_play_console(arg_hand):
    player_input = None
    while player_input not in arg_hand:
        player_input = input(f'\tYour current hand is {arg_hand}\n\twhich card would you like to play: ')
    return player_input

def main():
    print("Start...")

    # Draw board
    # Draw menus

    #Game start
    QUANTUM_CARDS = [
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S", "sqrtX",
        "X", "Y", "Z", "I", "H", "S",  # Added one more S here
        "Measurement", "Measurement", "Measurement", "Measurement"
    ]
    # Shuffle Deck
    shuffled_deck = shuffle_array(QUANTUM_CARDS)
    print(shuffled_deck)
    # Decide turn order
    player1_name = input("Enter the name of player 1: ")
    player2_name = input("Enter the name of player 2: ")
    player_list = [player1_name, player2_name]
    starting_player_index = random.randint(0, 1)
    print(f"Starting with {player_list[starting_player_index]}")
    # Give out hands
    player1_hand = []
    player2_hand = []
    for i in range(5):
        player1_hand.append(shuffled_deck.pop(0))
        player2_hand.append(shuffled_deck.pop(0))
    print(f'Player 1\'s hand: {player1_hand}')
    print(f'Player 2\'s hand: {player2_hand}')
    # final game prep
    ball_in_play = False
    turn_count = 0
    ball_position = None
    current_player_index = starting_player_index
    # Quantum stuff
    p = Program()
    ro = p.declare('ro', 'BIT', 1)
    p += X(0)
    p += MEASURE(0, ro[0])
    executable = qvm.compile(p)
    result = qvm.run(executable)
    bitstrings = result.get_register_map().get('ro')
    print(bitstrings)
    #print(p)

    # Until game is over...
    while turn_count < 52 and player1_hand or player2_hand:
        print()
        print(f'Turn number: {turn_count + 1}')
        # Check if game is in play
        if ball_in_play:
            # Yes: continue
            pass
        else:
            print("Kick off")
            # NO: place ball into play
            ball_position = put_ball_into_play(p)
            ball_in_play = True
        # Allow player to play a card
        print(f'Current player ({player_list[current_player_index]})\'s deck:')
        if current_player_index == 0:
            player1_hand.remove(handle_card_play_console(player1_hand))
            # Change state of ball
            # Give player a replacement card if it exists
            if shuffled_deck:
                player1_hand.append(shuffled_deck.pop())
            # Check if ball is in scoring zone
            p += MEASURE(0, ro[0])
            print(p)
                # Yes: Increase the score and take the ball out of play
                # No: Move on
            # Increase turn counter
            turn_count += 1
            # Change player
            current_player_index = 1
        else:
            player2_hand.remove(handle_card_play_console(player2_hand))
            # Change state of ball
            # Give player a replacement card if it exists
            if shuffled_deck:
                player2_hand.append(shuffled_deck.pop())
            # Check if ball is in scoring zone
            # Yes: Increase the score and take the ball out of play
            # No: Move on
            # Increase turn counter
            turn_count += 1
            # Change player
            current_player_index = 0

    # Once the game is over
    print("Game finished")
    # Show the winner and Final scores



if __name__ == "__main__":
    main()