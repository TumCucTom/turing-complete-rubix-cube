"""
cpu.py - Single-Cube 8-bit Machine

A simple 8-bit CPU that runs entirely on ONE Rubik's Cube.

=== ARCHITECTURE ===

All state fits on a single 3x3x3 cube (54 bits):

  Register A (8 bits):  Front face, top 8 stickers
  Register B (8 bits):  Right face, top 8 stickers
  Accumulator (8 bits): Left face, top 8 stickers
  Result (8 bits):      Back face, top 8 stickers
  Zero Flag (1 bit):    Up face center [1][1]
  Carry Flag (1 bit):   Down face center [1][1]

Remaining stickers: available for temporary storage

=== LIMITATIONS ===

- NO jumps (no control flow)
- NO loops (linear execution only)
- NO infinite memory (just one cube)
- NO tape operations

This is a simple calculator - programs execute linearly from start to finish.

=== INSTRUCTION SET ===

Arithmetic & Logic (face rotations):
  U  = XOR   : ACC <- A XOR B
  U' = AND   : ACC <- A AND B
  R  = ADD   : ACC <- A + B
  R' = SUB   : ACC <- A - B
  L  = INC   : ACC <- ACC + 1
  L' = DEC   : ACC <- ACC - 1

Data Movement (face rotations):
  F  = MOV   : A <- B
  F' = MOV   : B <- A
  D  = LOAD  : ACC <- A
  D' = LOAD  : ACC <- B
  B  = STORE : A <- ACC
  B' = STORE : B <- ACC

Result Storage:
  B2 = SAVE  : Result <- ACC (store final result)

"""

from typing import List
from cube import RubiksCube


def _face_byte_positions(face: str) -> List[tuple]:
    """Get 8 sticker positions for a byte on a face."""
    return [
        (face, 0, 0), (face, 0, 1), (face, 0, 2),
        (face, 1, 0), (face, 1, 1), (face, 1, 2),
        (face, 2, 0), (face, 2, 1),
    ]

CUBE_MAP = {
    'A': _face_byte_positions('F'),    # Register A on Front
    'B': _face_byte_positions('R'),    # Register B on Right
    'ACC': _face_byte_positions('L'),  # Accumulator on Left
    'RESULT': _face_byte_positions('B'), # Result on Back
    'Z': ('U', 1, 1),                  # Zero flag on Up center
    'C': ('D', 1, 1),                   # Carry flag on Down center
}


class SingleCubeCPU:
    """
    Simple 8-bit CPU running on a single Rubik's Cube.
    
    No jumps, no loops, no infinite memory - just a calculator.
    """
    
    def __init__(self):
        self.cube = RubiksCube()
    
    # Register access
    def _get_reg(self, name: str) -> int:
        return self.cube.get_byte(CUBE_MAP[name])
    
    def _set_reg(self, name: str, value: int):
        self.cube.set_byte(CUBE_MAP[name], value & 0xFF)
    
    def _get_flag(self, name: str) -> int:
        face, row, col = CUBE_MAP[name]
        return self.cube.get_bit(face, row, col)
    
    def _set_flag(self, name: str, value: int):
        face, row, col = CUBE_MAP[name]
        self.cube.set_bit(face, row, col, value & 1)
    
    @property
    def A(self) -> int: return self._get_reg('A')
    @A.setter
    def A(self, v: int): self._set_reg('A', v)
    
    @property
    def B(self) -> int: return self._get_reg('B')
    @B.setter
    def B(self, v: int): self._set_reg('B', v)
    
    @property
    def ACC(self) -> int: return self._get_reg('ACC')
    @ACC.setter
    def ACC(self, v: int): self._set_reg('ACC', v)
    
    @property
    def RESULT(self) -> int: return self._get_reg('RESULT')
    @RESULT.setter
    def RESULT(self, v: int): self._set_reg('RESULT', v)
    
    @property
    def Z(self) -> int: return self._get_flag('Z')
    @Z.setter
    def Z(self, v: int): self._set_flag('Z', v)
    
    @property
    def C(self) -> int: return self._get_flag('C')
    @C.setter
    def C(self, v: int): self._set_flag('C', v)
    
    def _update_zero(self, result: int):
        self.Z = 1 if (result & 0xFF) == 0 else 0
    
    def _update_carry(self, result: int, is_sub: bool = False):
        self.C = 1 if (result < 0 if is_sub else result > 0xFF) else 0
    
    # Instructions
    def _xor(self) -> str:
        result = self.A ^ self.B
        self.ACC = result
        self._update_zero(result)
        return f"XOR: ACC <- {self.A} ^ {self.B} = {result}"
    
    def _and(self) -> str:
        result = self.A & self.B
        self.ACC = result
        self._update_zero(result)
        return f"AND: ACC <- {self.A} & {self.B} = {result}"
    
    def _add(self) -> str:
        a, b = self.A, self.B
        result = a + b
        self._update_carry(result)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"ADD: ACC <- {a} + {b} = {self.ACC} (C={self.C})"
    
    def _sub(self) -> str:
        a, b = self.A, self.B
        result = a - b
        self._update_carry(result, is_sub=True)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"SUB: ACC <- {a} - {b} = {self.ACC} (C={self.C})"
    
    def _inc(self) -> str:
        result = self.ACC + 1
        self._update_carry(result)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"INC: ACC <- {self.ACC}"
    
    def _dec(self) -> str:
        result = self.ACC - 1
        self._update_carry(result, is_sub=True)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"DEC: ACC <- {self.ACC}"
    
    def _mov_a_b(self) -> str:
        self.A = self.B
        return f"MOV: A <- B = {self.A}"
    
    def _mov_b_a(self) -> str:
        self.B = self.A
        return f"MOV: B <- A = {self.B}"
    
    def _load_a(self) -> str:
        self.ACC = self.A
        return f"LOAD: ACC <- A = {self.ACC}"
    
    def _load_b(self) -> str:
        self.ACC = self.B
        return f"LOAD: ACC <- B = {self.ACC}"
    
    def _store_a(self) -> str:
        self.A = self.ACC
        return f"STORE: A <- ACC = {self.A}"
    
    def _store_b(self) -> str:
        self.B = self.ACC
        return f"STORE: B <- ACC = {self.B}"
    
    def _save_result(self) -> str:
        self.RESULT = self.ACC
        return f"SAVE: RESULT <- ACC = {self.RESULT}"
    
    INSTRUCTIONS = {
        'U': '_xor', "U'": '_and',
        'R': '_add', "R'": '_sub',
        'L': '_inc', "L'": '_dec',
        'F': '_mov_a_b', "F'": '_mov_b_a',
        'D': '_load_a', "D'": '_load_b',
        'B': '_store_a', "B'": '_store_b',
        'B2': '_save_result',
    }
    
    def execute(self, instruction: str) -> str:
        """Execute one instruction."""
        if instruction not in self.INSTRUCTIONS:
            raise ValueError(f"Unknown instruction: {instruction}")
        
        method = getattr(self, self.INSTRUCTIONS[instruction])
        return method()
    
    def run(self, program: List[str], verbose: bool = True):
        """Run a program (linear execution, no jumps)."""
        if verbose:
            print("=== START ===")
            self.print_state()
        
        for i, instr in enumerate(program):
            desc = self.execute(instr)
            if verbose:
                print(f"[{i+1}] {instr}: {desc}")
                self.print_state()
        
        if verbose:
            print("=== COMPLETE ===")
    
    def print_state(self):
        """Print current state."""
        print(f"  A={self.A:3d} B={self.B:3d} ACC={self.ACC:3d} RESULT={self.RESULT:3d} | Z={self.Z} C={self.C}")


def create_cpu(a: int = 0, b: int = 0) -> SingleCubeCPU:
    """Create CPU with initial values."""
    cpu = SingleCubeCPU()
    cpu.A = a
    cpu.B = b
    return cpu

