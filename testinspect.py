from networkx.classes import is_empty
from pyquil import get_qc, Program
from pyquil.gates import *
import numpy as np
import random

qvm = get_qc('7q-qvm')

# def identify_ball_state(arg_program, arg_ro, shots=10):
#     """Test for all 6 states at once using 6 verification qubits"""
#     state = None
#     bitstring_output_array = []
#     ball_qubit_index = 0
#     verifiers_index = [1, 2, 3, 4, 5, 6]  # Qubits 1-6 for verification
#
#
#     # Test for |0⟩ state (verifiers[0] = qubit 1)
#     # If the ball is in position |0> the verifier should always be 1
#     arg_program += CNOT(ball_qubit_index, verifiers_index[0])
#     arg_program += X(verifiers_index[0])
#
#
#     # Test for |1⟩ state (verifiers[1] = qubit 2)
#     # If the ball is in position |1> the verifier should always be 1
#     arg_program += CNOT(ball_qubit_index, verifiers_index[1])
#
#     # Test for |+⟩ state (verifiers[2] = qubit 3)
#     arg_program += H(verifiers_index[2])
#     arg_program += Z(verifiers_index[2])
#     arg_program += CZ(ball_qubit_index, verifiers_index[2])
#     arg_program += H(verifiers_index[2])
#
#     # Test for |-⟩ state (verifiers[3] = qubit 4)
#     arg_program += H(verifiers_index[3])
#     arg_program += Z(verifiers_index[3])
#     arg_program += CZ(ball_qubit_index, verifiers_index[3])
#     arg_program += H(verifiers_index[3])
#     arg_program += X(verifiers_index[3])
#
#     # Test for |i⟩ state (verifiers[4] = qubit 5)
#     arg_program += H(verifiers_index[4])
#     arg_program += S(verifiers_index[4])  # Prepare |+i⟩ in verifier
#     arg_program += CZ(ball_qubit_index, verifiers_index[4])
#     arg_program += S(verifiers_index[4])
#     arg_program += Z(verifiers_index[4])
#     arg_program += H(verifiers_index[4])
#
#     # Test for |-i⟩ state (verifiers[5] = qubit 6)
#     arg_program += H(verifiers_index[5])
#     arg_program += S(verifiers_index[5])  # Prepare |+i⟩ in verifier
#     arg_program += CZ(ball_qubit_index, verifiers_index[5])
#     arg_program += S(verifiers_index[5])
#     arg_program += Z(verifiers_index[5])
#     arg_program += H(verifiers_index[5])
#     arg_program += X(verifiers_index[5])
#
#     # Measure the qubits
#     arg_program += MEASURE(verifiers_index[0], arg_ro[verifiers_index[0]])
#     arg_program += MEASURE(verifiers_index[1], arg_ro[verifiers_index[1]])
#     arg_program += MEASURE(verifiers_index[2], arg_ro[verifiers_index[2]])
#     arg_program += MEASURE(verifiers_index[3], arg_ro[verifiers_index[3]])
#     arg_program += MEASURE(verifiers_index[4], arg_ro[verifiers_index[4]])
#     arg_program += MEASURE(verifiers_index[5], arg_ro[verifiers_index[5]])
#     print("Added the oracles")
#
#     # Measure all verification qubits untill state is determined
#     while state is None:
#         print("Running...")
#         # Preform 20 tests
#         for i in range(shots):
#             executable = qvm.compile(arg_program)
#             result = qvm.run(executable)
#             local_bit_strings = result.get_register_map().get('ro')
#             # print(local_bit_strings)
#             # print(local_bit_strings[0][0])
#             bitstring_output_array.append(local_bit_strings[0][1:])
#
#         # Combine outputs
#         bitstrings_combination = [0, 0, 0, 0, 0, 0]
#         for bitstrings_row in bitstring_output_array:
#             for i in range(6):
#                 bitstrings_combination[i] += bitstrings_row[i]
#
#         print(f'bitstrings_combination {bitstrings_combination}')
#         # Get probabilities
#         for i in range(6):
#             bitstrings_combination[i] = bitstrings_combination[i] / len(bitstring_output_array)
#
#         print(f'bitstrings_combination after calc {bitstrings_combination}')
#         # Create pattern string
#         pattern_string = ""
#         for i in range(6):
#             match bitstrings_combination[i]:
#                 case (0):
#                     pattern_string += "0"
#                 case (1):
#                     pattern_string += "1"
#                 case _:
#                     pattern_string += "N"
#         print(pattern_string)
#         # Check if pattern arise
#         match pattern_string:
#             case "1011NN":
#                 # |0>
#                 state = "0"
#             case "1101NN":
#                 # |1>
#                 state = "1"
#             case "0111NN":
#                 # |+>
#                 state = "+"
#             case "1110NN":
#                 # |->
#                 state = "-"
#             case "1N101N":
#                 # |i>
#                 state = "i"
#             case "N1101N":
#                 # |-i>
#                 state = "-i"
#             case _:
#                 state = None
#         print(f'State: {state}')
#         state = "test"
#
#     return state

def identify_ball_state(arg_program, arg_ro, shots=10):
    """Test for all 6 states at once using 6 verification qubits"""
    state = None
    bitstring_output_array = []
    ball_qubit_index = 0
    verifiers_index = [1, 2, 3]  # Qubits 1-6 for verification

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
    print("Added the tests")



    # Measure all verification qubits untill state is determined
    while state is None:
        print("Running...")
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

        print(f'bitstrings_combination {bitstrings_combination}')
        # Get probabilities
        for i in range(3):
            bitstrings_combination[i] = bitstrings_combination[i] / len(bitstring_output_array)

        print(f'bitstrings_combination after calc {bitstrings_combination}')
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
        print(pattern_string)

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
                state = "0"
            case "1NN":
                # |1>
                state = "1"
            case "N0N":
                # |+>
                state = "+"
            case "N1N":
                # |->
                state = "-"
            case "NN0":
                # |i>
                state = "i"
            case "NN1":
                # |-i>
                state = "-i"
            case _:
                state = None
        print(f'State: {state}')

    return state

# def identify_ball_state(arg_program, arg_ro, shots=10):
#     """Measure 3 copy qubits in X, Y, Z bases to determine ball state"""
#     state = None
#     bitstring_output_array = []
#     ball_qubit_index = 0
#     test_qubits = [1, 2, 3]  # Qubits 1-3 as copies for measurement
#
#     # All qubits are already in identical states (ball qubit + 3 copies)
#     # We measure each copy qubit in a different basis without modifying the ball qubit
#
#     # Test qubit 1: Measure in Z basis (for |0⟩/|1⟩)
#     # No additional gates needed - direct measurement in computational basis
#     arg_program += MEASURE(test_qubits[0], arg_ro[0])
#
#     # Test qubit 2: Measure in X basis (for |+⟩/|-⟩)
#     arg_program += H(test_qubits[1])  # Change to X basis
#     arg_program += MEASURE(test_qubits[1], arg_ro[1])
#
#     # Test qubit 3: Measure in Y basis (for |i⟩/|-i⟩)
#     arg_program += H(test_qubits[2])  # |+⟩ state
#     arg_program += S(test_qubits[2])  # |+i⟩ state (Y basis)
#     arg_program += MEASURE(test_qubits[2], arg_ro[2])
#
#     print("Measuring 3 copy qubits in X, Y, Z bases")
#
#     # Measure all test qubits until state is determined
#     while state is None:
#         print("Running...")
#         bitstring_output_array = []  # Reset for each attempt
#
#         # Perform shots tests
#         for i in range(shots):
#             executable = qvm.compile(arg_program)
#             result = qvm.run(executable)
#             local_bit_strings = result.get_register_map().get('ro')
#             bitstring_output_array.append(local_bit_strings[0][:3])  # First 3 bits are our measurements
#
#         # Combine outputs
#         bitstrings_combination = [0, 0, 0]  # Only 3 measurements now
#         for bitstrings_row in bitstring_output_array:
#             for i in range(3):
#                 bitstrings_combination[i] += bitstrings_row[i]
#
#         print(f'bitstrings_combination {bitstrings_combination}')
#         # Get probabilities
#         for i in range(3):
#             bitstrings_combination[i] = bitstrings_combination[i] / len(bitstring_output_array)
#
#         print(f'bitstrings_combination after calc {bitstrings_combination}')
#         # Create pattern string - now only 3 positions
#         pattern_string = ""
#         for i in range(3):
#             match bitstrings_combination[i]:
#                 case prob if prob < 0.2:
#                     pattern_string += "0"
#                 case prob if prob > 0.8:
#                     pattern_string += "1"
#                 case _:
#                     pattern_string += "N"
#         print(f"Pattern: {pattern_string}")
#
#         # Check which pattern arises
#         # Each state should give a unique pattern across the 3 bases
#         match pattern_string:
#             case "100":  # |0⟩ - definite 0 in Z basis, random in others
#                 state = "0"
#             case "000":  # |1⟩ - definite 0 in Z basis, random in others
#                 state = "1"
#             case "010":  # |+⟩ - definite 0 in X basis, random in others
#                 state = "+"
#             case "110":  # |-⟩ - definite 1 in X basis, random in others
#                 state = "-"
#             case "001":  # |i⟩ - definite 0 in Y basis, random in others
#                 state = "i"
#             case "101":  # |-i⟩ - definite 1 in Y basis, random in others
#                 state = "-i"
#             case _:
#                 state = None
#                 print("No clear state pattern detected, continuing...")
#
#         print(f'State: {state}')
#
#     return state

def main():

    # |0>
    print("Test |0> state")
    p = Program()
    ro = p.declare('ro', 'BIT', 7)
    identify_ball_state(p, ro)
    print()

    # |1>
    print("Test |1> state")
    p = Program()
    ro = p.declare('ro', 'BIT', 7)
    for i in range(4):
        p += X(i)
    identify_ball_state(p, ro)
    print()

    # |+>
    print("Test |+> state")
    p = Program()
    ro = p.declare('ro', 'BIT', 7)
    for i in range(4):
        p += H(i)
    identify_ball_state(p, ro)
    print()

    # |->
    print("Test |-> state")
    p = Program()
    ro = p.declare('ro', 'BIT', 7)
    for i in range(4):
        p += H(i)
        p += Z(i)
    identify_ball_state(p, ro)
    print()

    # |i>
    print("Test |i> state")
    p = Program()
    ro = p.declare('ro', 'BIT', 7)
    for i in range(4):
        p += H(i)
        p += S(i)
    identify_ball_state(p, ro)
    print()

    # |-i>
    print("Test |-i> state")
    p = Program()
    ro = p.declare('ro', 'BIT', 7)
    for i in range(4):
        p += H(i)
        p += S(i)
        p += S(i)
        p += S(i)
    identify_ball_state(p, ro)
    print()

if __name__ == "__main__":
    main()