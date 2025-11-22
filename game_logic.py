from networkx.classes import is_empty
from pyquil import get_qc, Program
from pyquil.gates import *
import numpy as np
import random
import game_data as gd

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
    return("|0>" if football_start_position == 0 else "|1>", ball_first_history)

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



def run_game(gate):
        print()


        # Create a new program
        gd.turn_program = Program()
        gd.ro = gd.turn_program.declare('ro', 'BIT', 4)

        # Return ball to its previous state
        if gd.ball_in_play:
            change_bit_state(gd.turn_program, 0, gd.ball_history)

        # Display the turn
        #print()
        print(f'Turn number: {gd.turn_count + 1}')

        # Check if game is in play
        if gd.ball_in_play:
            # Yes: continue
            pass
        else:
            print("Kick off")
            # NO: place ball into play
            ball_position, gd.ball_history = put_ball_into_play(gd.turn_program)
            gd.ball_in_play = True

        card_played = gate
        print(f'card_played: {card_played}')

        if card_played == "Measure":

            # Measure the ball
            measure_state = identify_ball_state(gd.turn_program, gd.ro, gd.ball_history)

            # Reset the program
            gd.turn_program = Program()
            gd.ro = gd.turn_program.declare('ro', 'BIT', 4)

            # Reset the history
            gd.ball_history = []

            if measure_state == "|0>":
                # Ball will stay in 0 state
                pass
            elif measure_state == "|1>":
                # Ball will stay in 1 state
                gd.ball_history += "X"
                gd.turn_program += X(0)
                pass
            else:
                # Ball needs to be but into 0 or 1
                new_ball_state = random.randint(0,1)

                if new_ball_state == 0:
                    # Ball is in state of 0
                    pass
                else:
                    # Ball is in state of 1
                    gd.ball_history += "X"
                    gd.turn_program += X(0)
                pass

        else:

            # Add the card to the history
            gd.ball_history.append(card_played)

            # Change the state of the ball (Adding to instructions)
            change_bit_state(gd.turn_program, 0, [card_played])



        # Check if ball is in scoring zone
        #print("Before Check")
        gd.ball_state = identify_ball_state(gd.turn_program, gd.ro, gd.ball_history)
        print(f'After check: {gd.ball_state}')

        # Yes: Increase the score and take the ball out of play
        if gd.ball_state == "|+>" or gd.ball_state == "|->":
            gd.ball_in_play = False
            gd.ball_history = []
            if gd.ball_state == "|+>":
                print("Player 1 score")
                gd.player1.score += 1
            if gd.ball_state == "|->":
                gd.player2.score += 1
                print("Player 2 score")
            print("Kick off")
            # NO: place ball into play
            gd.ball_state, gd.ball_history = put_ball_into_play(gd.turn_program)
            gd.ball_in_play = True


        # No: Move on
        else:
            pass



        # Increase turn counter
        gd.turn_count += 1

    # Once the game is over
    # print("Game finished")
    # Show the winner and Final scores
