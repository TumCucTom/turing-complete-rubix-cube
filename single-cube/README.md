# Single-Cube 8-bit Machine

A simple 8-bit CPU that runs entirely on **ONE Rubik's Cube**.

## Architecture

All state fits on a single 3x3x3 cube (54 bits):

| Component | Location | Size |
|-----------|----------|------|
| Register A | Front face | 8 bits |
| Register B | Right face | 8 bits |
| Accumulator | Left face | 8 bits |
| Result | Back face | 8 bits |
| Zero Flag | Up center | 1 bit |
| Carry Flag | Down center | 1 bit |

## Limitations

This is **NOT Turing complete** - it's a simple calculator:

- **NO jumps** (no control flow)
- **NO loops** (linear execution only)
- **NO infinite memory** (just one cube)
- **Simple arithmetic** (ADD, SUB, XOR, AND, etc.)
- **Data movement** (LOAD, STORE, MOV)

Programs execute linearly from start to finish, like a calculator.

## Instruction Set

### Arithmetic & Logic
| Rotation | Instruction | Operation |
|----------|-------------|-----------|
| `U` | XOR | `ACC ← A XOR B` |
| `U'` | AND | `ACC ← A AND B` |
| `R` | ADD | `ACC ← A + B` |
| `R'` | SUB | `ACC ← A - B` |
| `L` | INC | `ACC ← ACC + 1` |
| `L'` | DEC | `ACC ← ACC - 1` |

### Data Movement
| Rotation | Instruction | Operation |
|----------|-------------|-----------|
| `F` | MOV | `A ← B` |
| `F'` | MOV | `B ← A` |
| `D` | LOAD | `ACC ← A` |
| `D'` | LOAD | `ACC ← B` |
| `B` | STORE | `A ← ACC` |
| `B'` | STORE | `B ← ACC` |
| `B2` | SAVE | `RESULT ← ACC` |

## Usage

```bash
python main.py          # Run example
python main.py --help   # Show instruction set
```

### Example: Addition

```python
from cpu import create_cpu

cpu = create_cpu(a=42, b=73)
program = ['R', 'B2']  # ADD, then SAVE result
cpu.run(program)
print(f"Result: {cpu.RESULT}")  # 115
```

## Files

```
cube.py  - Rubik's Cube representation
cpu.py   - Single-cube CPU implementation
main.py  - Entry point
```

