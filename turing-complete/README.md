# Rubik's Cube CPU (Turing Complete)

A Turing-complete 8-bit CPU where **ALL state is stored on Rubik's Cubes**.

## Architecture

```
┌─────────────────┐     ┌───────┬───────┬───────┬───────┬─────┐
│    CPU CUBE     │     │ TAPE  │ TAPE  │ TAPE  │ TAPE  │ ... │
│                 │     │ CUBE  │ CUBE  │ CUBE  │ CUBE  │     │
│  A  B  ACC  PC  │     │  -2   │  -1   │   0   │   1   │     │
│  Z  C           │     │       │       │  ▲    │       │     │
└─────────────────┘     └───────┴───────┴───┼───┴───────┴─────┘
                                            │
                                      tape head
```

### CPU Cube
One cube stores all CPU registers and flags:

| Component | Location | Size |
|-----------|----------|------|
| Register A | Front face | 8 bits |
| Register B | Right face | 8 bits |
| Accumulator | Left face | 8 bits |
| Program Counter | Back face | 8 bits |
| Zero Flag | Up center | 1 bit |
| Carry Flag | Down center | 1 bit |

### Tape Cubes
Infinite chain of cubes for memory (like a Turing machine tape):
- Each cube = one memory cell (8 bits on Front face)
- Extends infinitely in both directions
- `E` = switch to right cube, `E'` = switch to left cube

## Bit Encoding

Every sticker encodes one bit:
- **White** = 0
- **Red** = 1

## Instruction Set

All instructions are cube rotations:

### Arithmetic & Logic (face rotations)
| Rotation | Instruction | Operation |
|----------|-------------|-----------|
| `U` | XOR | `ACC ← A XOR B` |
| `U'` | AND | `ACC ← A AND B` |
| `R` | ADD | `ACC ← A + B` |
| `R'` | SUB | `ACC ← A - B` |
| `L` | INC | `ACC ← ACC + 1` |
| `L'` | DEC | `ACC ← ACC - 1` |

### Data Movement (face rotations)
| Rotation | Instruction | Operation |
|----------|-------------|-----------|
| `F` | MOV | `A ← B` |
| `F'` | MOV | `B ← A` |
| `D` | LOAD | `ACC ← A` |
| `D'` | LOAD | `ACC ← B` |
| `B` | STORE | `A ← ACC` |
| `B'` | STORE | `B ← ACC` |

### Control Flow (double rotations)
| Rotation | Instruction | Operation |
|----------|-------------|-----------|
| `U2` | JZ | Jump to ACC if Z=1 |
| `R2` | JNZ | Jump to ACC if Z=0 |
| `F2` | JC | Jump to ACC if C=1 |
| `D2` | JNC | Jump to ACC if C=0 |
| `B2` | JMP | Unconditional jump |
| `L2` | HLT | Halt execution |

### Tape Operations (slice moves = cube switching)
| Rotation | Instruction | Operation |
|----------|-------------|-----------|
| `M` | READ | `ACC ← Tape[head]` |
| `M'` | WRITE | `Tape[head] ← ACC` |
| `E` | RIGHT | Move head to right cube |
| `E'` | LEFT | Move head to left cube |

## Turing Completeness

This system is **provably Turing complete**:

| Requirement | Implementation |
|-------------|----------------|
| Conditional branching | JZ, JNZ, JC, JNC |
| Unconditional jumps | JMP |
| Unbounded memory | Infinite chain of tape cubes |
| Read/write memory | READ, WRITE |
| Halt condition | HLT |

## Usage

```bash
python main.py          # Run example
python main.py --help   # Show instruction set
```

### Example: Countdown Loop

```python
from cpu import create_cpu

# Count down from 5 to 0
cpu = create_cpu(a=5, b=0)
program = [
    'D',    # @0: LOAD A -> ACC = A
    "L'",   # @1: DEC -> ACC--, set Z if 0
    'B',    # @2: STORE A -> A = ACC
    "D'",   # @3: LOAD B -> ACC = 0 (jump target)
    'R2',   # @4: JNZ -> if Z=0, jump to 0
    'L2',   # @5: HLT -> halt
]
cpu.run(program)
```

## Files

```
cube.py  - Rubik's Cube representation + rotations
cpu.py   - CPU cube + tape cubes + execution
main.py  - Entry point
```
