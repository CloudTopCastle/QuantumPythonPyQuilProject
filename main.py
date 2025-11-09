from networkx.classes import is_empty
from pyquil import get_qc, Program
from pyquil.gates import *
import numpy as np
import random

qvm = get_qc('4q-qvm')

# For the main runtime
# Buttons and menus need to be handled by process
# Game logic involving turns, changing states, start and end, etc should be handled through-
#   -signals as they don't need to be checking every frame

# For the Visuals
# Any visuals should be called through functions such as change_football_location(arg)-
#   -so that they don't interupt the logic

# Functions for other logic handleing and quantum
# Quantum has to be done in single run intevals, IE the ball state cannot be changed untill
#   - The program is compiled and run, following which, the qubit cannot be measured and
#   - Its state would not be kept, so the ball must be rebuilt each run so that it can be
#   - observed

# Shuffle the deck -> returns shuffled deck
def shuffle_array(arg_array):
    # Initialize deck to return
    array_to_shuffle_into = random.shuffle(arg_array)
    # Return array
    return arg_array

# quantum kickoff -> returns position of the ball
def put_ball_into_play(arg_program):
    ball_first_history = []
    football_start_position = random.randint(0, 1)
    print(f'start_position: {football_start_position}')

    if football_start_position == 0:
        pass
    else:
        arg_program += X(0)
        ball_first_history.append("X")
    #print()
    # arg_program += MEASURE(0, arg_ro)
    # executable = qvm.compile(arg_program)
    # result = qvm.run(executable)
    # local_bit_strings = result.get_register_map().get('ro')
    # print(local_bit_strings)
    return(football_start_position, ball_first_history)

# Handle playing cards through console -> returns played card
def handle_card_play_console(arg_hand):
    player_input = None
    while player_input not in arg_hand:
        player_input = input(f'\tYour current hand is {arg_hand}\n\twhich card would you like to play: ')
    return player_input

# add the commands to change the state of the ball
def change_bit_state(arg_program, arg_bit_index, arg_gate_list):
    # until the list is empty
    for gate_string in arg_gate_list:
        match gate_string:
            case("X"):
                arg_program += X(arg_bit_index)
            case ("sqrtX"):
                arg_program += RX(np.pi/2, arg_bit_index)
            case("Y"):
                arg_program += Y(arg_bit_index)
            case("S"):
                arg_program += S(arg_bit_index)
            case("I"):
                pass
            case("H"):
                arg_program += H(arg_bit_index)
            case("Z"):
                arg_program += Z(arg_bit_index)
            # case("Measurement0"):
            #     arg_program.reset(0)
            # case("Measurement1"):
            #     arg_program.reset(0)
            #     arg_program += X(0)

def identify_ball_state(arg_program, arg_ro, arg_ball_history, shots=10):
    # Setup
    state = None
    bitstring_output_array = []
    ball_qubit_index = 0
    verifiers_index = [1, 2, 3]  # Qubits 1-6 for verification

    # Set up the verification bits by matching them to the history
    for i in range (1, 4):
        change_bit_state(arg_program, i, arg_ball_history)

    # Test qubit 1: Measure in Z basis (for |0⟩/|1⟩)
    # No additional gates needed - direct measurement in computational basis
    # arg_program += MEASURE(verifiers_index[0], arg_ro[verifiers_index[0]])

    # Test qubit 2: Measure in X basis (for |+⟩/|-⟩)
    arg_program += H(verifiers_index[1])  # Change to X basis
    #arg_program += MEASURE(verifiers_index[1], arg_ro[verifiers_index[1]])

    # Test qubit 3: Measure in Y basis (for |i⟩/|-i⟩)
    arg_program += H(verifiers_index[2])  # |+⟩ state
    arg_program += S(verifiers_index[2])  # |+i⟩ state (Y basis)
    arg_program += H(verifiers_index[2])  # Convert back to computational basis for measurement
    #arg_program += MEASURE(verifiers_index[2], arg_ro[verifiers_index[2]])

    arg_program += MEASURE(verifiers_index[0], arg_ro[verifiers_index[0]])
    arg_program += MEASURE(verifiers_index[1], arg_ro[verifiers_index[1]])
    arg_program += MEASURE(verifiers_index[2], arg_ro[verifiers_index[2]])
    #print("Added the tests")



    # Measure all verification qubits untill state is determined
    while state is None:
        #print("Running...")
        # Preform 20 tests
        for i in range(shots):
            executable = qvm.compile(arg_program)
            result = qvm.run(executable)
            local_bit_strings = result.get_register_map().get('ro')
            # print(local_bit_strings)
            # print(local_bit_strings[0][0])
            bitstring_output_array.append(local_bit_strings[0][1:])

        # Combine outputs
        bitstrings_combination = [0, 0, 0]
        for bitstrings_row in bitstring_output_array:
            for i in range(3):
                bitstrings_combination[i] += bitstrings_row[i]

        #print(f'bitstrings_combination {bitstrings_combination}')
        # Get probabilities
        for i in range(3):
            bitstrings_combination[i] = bitstrings_combination[i] / len(bitstring_output_array)

        #print(f'bitstrings_combination after calc {bitstrings_combination}')
        # Create pattern string
        pattern_string = ""
        for i in range(3):
            match bitstrings_combination[i]:
                case (0):
                    pattern_string += "0"
                case (1):
                    pattern_string += "1"
                case _:
                    pattern_string += "N"
        #print(pattern_string)

        # Check if pattern arise
        # "0NN"
        # for | 0⟩
        #
        # "1NN"
        # for | 1⟩
        #
        # "N0N"
        # for | +⟩
        #
        # "N1N"
        # for | -⟩
        #
        # "NN0"
        # for | i⟩
        #
        # "NN1"
        # for | -i⟩
        match pattern_string:
            case "0NN":
                # |0>
                state = "|0>"
            case "1NN":
                # |1>
                state = "|1>"
            case "N0N":
                # |+>
                state = "|+>"
            case "N1N":
                # |->
                state = "|->"
            case "NN0":
                # |i>
                state = "|i>"
            case "NN1":
                # |-i>
                state = "|-i>"
            case _:
                state = None
        #print(f'State: {state}')

    return state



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
    #print(shuffled_deck)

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
    #print(f'Player 1\'s hand: {player1_hand}')
    #print(f'Player 2\'s hand: {player2_hand}')

    # final game prep
    ball_in_play = False
    turn_count = 0
    player1_score = 0
    player2_score = 0

    ball_position = None
    current_player_index = starting_player_index
    # Quantum stuff
    ball_history = []

    # Until game is over...
    while turn_count < 52 and player1_hand or player2_hand:
        print()

        # Create a new program
        turn_program = Program()
        ro = turn_program.declare('ro', 'BIT', 4)

        # Return ball to its previous state
        if ball_in_play:
            change_bit_state(turn_program, 0, ball_history)

        # Display the turn
        #print()
        print(f'Turn number: {turn_count + 1}')

        # Check if game is in play
        if ball_in_play:
            # Yes: continue
            pass
        else:
            print("Kick off")
            # NO: place ball into play
            ball_position, ball_history = put_ball_into_play(turn_program)
            ball_in_play = True

        # Allow player to play a card
        print(f'Current player ({player_list[current_player_index]})\'s deck:')
        if current_player_index == 0:

            # Allow player to play card
            card_played = handle_card_play_console(player1_hand)
            print(f'card_played: {card_played}')

            if card_played == "Measurement":

                # Measure the ball
                measure_state = identify_ball_state(turn_program, ro, ball_history)

                # Reset the program
                turn_program = Program()
                ro = turn_program.declare('ro', 'BIT', 4)

                # Reset the history
                ball_history = []

                if measure_state == "|0>":
                    # Ball will stay in 0 state
                    pass
                elif measure_state == "|1>":
                    # Ball will stay in 1 state
                    ball_history += "X"
                    turn_program += X(0)
                    pass
                else:
                    # Ball needs to be but into 0 or 1
                    new_ball_state = random.randint(0,1)

                    if new_ball_state == 0:
                        # Ball is in state of 0
                        pass
                    else:
                        # Ball is in state of 1
                        ball_history += "X"
                        turn_program += X(0)
                    pass

            else:

                # Add the card to the history
                ball_history.append(card_played)

                # Change the state of the ball (Adding to instructions)
                change_bit_state(turn_program, 0, [card_played])

            # Remove card from hand and add to history
            player1_hand.remove(card_played)


            # Give player a replacement card if it exists
            if shuffled_deck:
                player1_hand.append(shuffled_deck.pop())

            # Change player turn
            current_player_index = 1

        else:

            # Allow player to play card
            card_played = handle_card_play_console(player2_hand)
            print(f'card_played: {card_played}')

            if card_played == "Measurement":

                # Measure the ball
                measure_state = identify_ball_state(turn_program, ro)

                # Reset the program
                turn_program = Program()
                ro = turn_program.declare('ro', 'BIT', 4)

                # Reset the history
                ball_history = []

                if measure_state == "|0>":
                    # Ball will stay in 0 state
                    pass
                elif measure_state == "|1>":
                    # Ball will stay in 1 state
                    ball_history += "X"
                    turn_program += X(0)
                    pass
                else:
                    # Ball needs to be but into 0 or 1
                    new_ball_state = random.randint(0, 1)

                    if new_ball_state == 0:
                        # Ball is in state of 0
                        pass
                    else:
                        # Ball is in state of 1
                        ball_history += "X"
                        turn_program += X(0)
                    pass

            else:

                # Add the card to the history
                ball_history.append(card_played)

                # Change the state of the ball (Adding to instructions)
                change_bit_state(turn_program, 0, [card_played])

            # Remove card from hand and add to history
            player2_hand.remove(card_played)

            # Give player a replacement card if it exists
            if shuffled_deck:
                player2_hand.append(shuffled_deck.pop())

            # Change player turn
            current_player_index = 0

        # Check if ball is in scoring zone
        #print("Before Check")
        ball_state = identify_ball_state(turn_program, ro, ball_history)
        print(f'After check: {ball_state}')

        # Yes: Increase the score and take the ball out of play
        if ball_state == "|+>" or ball_state == "|->":
            ball_in_play = False
            ball_history = []
            if ball_state == "|+>":
                print("Player 1 score")
                player1_score += 1
            if ball_state == "|->":
                player2_score += 1
                print("Player 2 score")


        # No: Move on
        else:
            pass



        # Increase turn counter
        turn_count += 1

        # Change player
        current_player_index = 1

    # Once the game is over
    print("Game finished")
    # Show the winner and Final scores



if __name__ == "__main__":
    main()