#!/usr/bin/env python3
"""
main.py - Rubik's Cube CPU Entry Point

A Turing-complete CPU where ALL state is stored on Rubik's Cubes:
  - CPU Cube: holds registers (A, B, ACC), flags (Z, C), and PC
  - Tape Cubes: infinite chain of cubes as memory tape

All operations are cube rotations or switching between cubes.
"""

from cpu import CubeCPU, create_cpu


def print_instructions():
    """Print the instruction set."""
    print("""
╔═══════════════════════════════════════════════════════════════════════╗
║              RUBIK'S CUBE CPU - INSTRUCTION SET                       ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                       ║
║  ARITHMETIC & LOGIC (face rotations on CPU cube):                     ║
║    U  = XOR   : ACC <- A XOR B                                        ║
║    U' = AND   : ACC <- A AND B                                        ║
║    R  = ADD   : ACC <- A + B                                          ║
║    R' = SUB   : ACC <- A - B                                          ║
║    L  = INC   : ACC <- ACC + 1                                        ║
║    L' = DEC   : ACC <- ACC - 1                                        ║
║                                                                       ║
║  DATA MOVEMENT (face rotations on CPU cube):                          ║
║    F  = MOV   : A <- B                                                ║
║    F' = MOV   : B <- A                                                ║
║    D  = LOAD  : ACC <- A                                              ║
║    D' = LOAD  : ACC <- B                                              ║
║    B  = STORE : A <- ACC                                              ║
║    B' = STORE : B <- ACC                                              ║
║                                                                       ║
║  CONTROL FLOW (double rotations):                                     ║
║    U2 = JZ    : Jump to ACC if Z=1                                    ║
║    R2 = JNZ   : Jump to ACC if Z=0                                    ║
║    F2 = JC    : Jump to ACC if C=1                                    ║
║    D2 = JNC   : Jump to ACC if C=0                                    ║
║    B2 = JMP   : Unconditional jump to ACC                             ║
║    L2 = HLT   : Halt execution                                        ║
║                                                                       ║
║  TAPE OPERATIONS (slice moves - switches between tape cubes):         ║
║    M  = READ  : ACC <- current tape cube value                        ║
║    M' = WRITE : current tape cube value <- ACC                        ║
║    E  = RIGHT : switch to right tape cube                             ║
║    E' = LEFT  : switch to left tape cube                              ║
║                                                                       ║
╠═══════════════════════════════════════════════════════════════════════╣
║  ARCHITECTURE:                                                        ║
║    CPU Cube: A(Front) B(Right) ACC(Left) PC(Back) Z(Up) C(Down)       ║
║    Tape Cubes: Infinite chain, each stores 8 bits on Front face       ║
╚═══════════════════════════════════════════════════════════════════════╝
""")


def main():
    """Main entry point."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print_instructions()
        return
    
    print("Rubik's Cube CPU - Turing Complete!")
    print("Run with --help to see instruction set")
    print()
    
    # Simple example: countdown loop
    print("Example: Countdown from 3 to 0")
    print("Program: D, L', B, D', R2, L2")
    print("  @0: D   (LOAD A)  - ACC = A")
    print("  @1: L'  (DEC)     - ACC--, set Z if 0")
    print("  @2: B   (STORE A) - A = ACC")
    print("  @3: D'  (LOAD B)  - ACC = 0 (jump target)")
    print("  @4: R2  (JNZ)     - if Z=0, jump to 0")
    print("  @5: L2  (HLT)     - halt")
    print()
    
    cpu = create_cpu(a=3, b=0)
    program = ['D', "L'", 'B', "D'", 'R2', 'L2']
    cpu.run(program)


if __name__ == '__main__':
    main()
