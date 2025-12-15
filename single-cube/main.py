#!/usr/bin/env python3
"""
main.py - Single-Cube 8-bit Machine

A simple 8-bit CPU that runs entirely on ONE Rubik's Cube.
No jumps, no loops, no infinite memory - just a calculator.
"""

from cpu import SingleCubeCPU, create_cpu


def print_instructions():
    """Print the instruction set."""
    print("""
╔═══════════════════════════════════════════════════════════════════════╗
║              SINGLE-CUBE 8-BIT MACHINE                                ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                       ║
║  ARITHMETIC & LOGIC:                                                  ║
║    U  = XOR   : ACC <- A XOR B                                        ║
║    U' = AND   : ACC <- A AND B                                        ║
║    R  = ADD   : ACC <- A + B                                          ║
║    R' = SUB   : ACC <- A - B                                          ║
║    L  = INC   : ACC <- ACC + 1                                        ║
║    L' = DEC   : ACC <- ACC - 1                                        ║
║                                                                       ║
║  DATA MOVEMENT:                                                        ║
║    F  = MOV   : A <- B                                                ║
║    F' = MOV   : B <- A                                                ║
║    D  = LOAD  : ACC <- A                                              ║
║    D' = LOAD  : ACC <- B                                              ║
║    B  = STORE : A <- ACC                                              ║
║    B' = STORE : B <- ACC                                              ║
║    B2 = SAVE  : RESULT <- ACC                                         ║
║                                                                       ║
╠═══════════════════════════════════════════════════════════════════════╣
║  ARCHITECTURE (all on ONE cube):                                      ║
║    A (Front)  B (Right)  ACC (Left)  RESULT (Back)                    ║
║    Z (Up center)  C (Down center)                                     ║
║                                                                       ║
║  LIMITATIONS:                                                         ║
║    • NO jumps (no control flow)                                       ║
║    • NO loops (linear execution only)                                 ║
║    • NO infinite memory (just one cube)                               ║
║    • Simple calculator - programs execute linearly                    ║
╚═══════════════════════════════════════════════════════════════════════╝
""")


def main():
    """Main entry point."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print_instructions()
        return
    
    print("Single-Cube 8-bit Machine")
    print("Run with --help to see instruction set")
    print()
    
    # Example: Add two numbers
    print("Example: Add 42 + 73 = 115")
    print("Program: R, B2")
    print("  R  = ADD: ACC <- A + B")
    print("  B2 = SAVE: RESULT <- ACC")
    print()
    
    cpu = create_cpu(a=42, b=73)
    program = ['R', 'B2']
    cpu.run(program)
    
    print()
    print(f"Final result: {cpu.RESULT}")


if __name__ == '__main__':
    main()

