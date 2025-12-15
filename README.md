# Rubik's Cube CPU Simulators

Two implementations of CPUs that run on Rubik's Cubes:

## Folder Structure

```
cpu-cube/
├── turing-complete/    # Full Turing-complete CPU with infinite tape
└── single-cube/        # Simple 8-bit calculator on one cube
```

## turing-complete/

**Turing-complete CPU** with:
- CPU Cube (registers, flags, PC)
- Infinite tape of cubes (memory)
- Conditional jumps (JZ, JNZ, JC, JNC)
- Unconditional jumps (JMP)
- Loops and control flow
- Halt instruction

**Can compute any computable function** (given enough time and cubes).

See `turing-complete/README.md` for details.

## single-cube/

**Simple 8-bit calculator** on ONE cube:
- CPU state on single cube (A, B, ACC, RESULT, flags)
- NO jumps (no control flow)
- NO loops (linear execution only)
- NO infinite memory (just one cube)

**Simple calculator** - programs execute linearly from start to finish.

See `single-cube/README.md` for details.

## Quick Start

### Turing-Complete Version
```bash
cd turing-complete
python main.py
```

### Single-Cube Version
```bash
cd single-cube
python main.py
```

## Key Differences

| Feature | Turing-Complete | Single-Cube |
|---------|----------------|------------|
| **Cubes used** | 1 CPU + ∞ tape cubes | 1 cube only |
| **Memory** | Infinite tape | Fixed (54 bits) |
| **Jumps** | Yes | No |
| **Loops** | Yes | No |
| **Turing complete** | Yes | No |
| **Complexity** | Full CPU | Calculator |

Both implementations store all data as sticker colors on Rubik's Cubes!
