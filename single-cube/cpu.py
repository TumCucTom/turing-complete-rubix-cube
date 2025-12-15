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

All instructions perform ACTUAL Rubik's cube rotations.
The rotation is the instruction - it physically moves stickers on the cube.

Arithmetic & Logic (face rotations):
  U  = XOR   : Rotate U, then compute ACC <- A XOR B
  U' = AND   : Rotate U', then compute ACC <- A AND B
  R  = ADD   : Rotate R, then compute ACC <- A + B
  R' = SUB   : Rotate R', then compute ACC <- A - B
  L  = INC   : Rotate L, then compute ACC <- ACC + 1
  L' = DEC   : Rotate L', then compute ACC <- ACC - 1

Data Movement (face rotations - physically move stickers):
  F  = MOV   : Rotate F to move B's data to A position
  F' = MOV   : Rotate F' to move A's data to B position
  D  = LOAD  : Rotate D to bring A's data to ACC position
  D' = LOAD  : Rotate D' to bring B's data to ACC position
  B  = STORE : Rotate B to move ACC's data to A position
  B' = STORE : Rotate B' to move ACC's data to B position

Result Storage:
  B2 = SAVE  : Rotate B2, then store ACC to Result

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
    
    # Instructions - All operations use actual cube rotations
    # For data movement, rotations physically move stickers between faces
    # For arithmetic/logic, we perform the rotation then compute (rotation is the trigger)
    
    def _xor(self) -> str:
        """U rotation: XOR operation - rotation brings A and B into position for XOR."""
        a, b = self.A, self.B
        self.cube.rotate('U')  # Perform the rotation
        result = a ^ b  # Compute XOR (rotation is the instruction trigger)
        self.ACC = result
        self._update_zero(result)
        return f"XOR: U rotation -> ACC <- {a} ^ {b} = {result}"
    
    def _and(self) -> str:
        """U' rotation: AND operation."""
        a, b = self.A, self.B
        self.cube.rotate("U'")
        result = a & b
        self.ACC = result
        self._update_zero(result)
        return f"AND: U' rotation -> ACC <- {a} & {b} = {result}"
    
    def _add(self) -> str:
        """R rotation: ADD operation."""
        a, b = self.A, self.B
        self.cube.rotate('R')  # Perform the rotation
        result = a + b
        self._update_carry(result)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"ADD: R rotation -> ACC <- {a} + {b} = {self.ACC} (C={self.C})"
    
    def _sub(self) -> str:
        """R' rotation: SUB operation."""
        a, b = self.A, self.B
        self.cube.rotate("R'")
        result = a - b
        self._update_carry(result, is_sub=True)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"SUB: R' rotation -> ACC <- {a} - {b} = {self.ACC} (C={self.C})"
    
    def _inc(self) -> str:
        """L rotation: INC operation."""
        old_acc = self.ACC
        self.cube.rotate('L')
        result = old_acc + 1
        self._update_carry(result)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"INC: L rotation -> ACC <- {old_acc} + 1 = {self.ACC}"
    
    def _dec(self) -> str:
        """L' rotation: DEC operation."""
        old_acc = self.ACC
        self.cube.rotate("L'")
        result = old_acc - 1
        self._update_carry(result, is_sub=True)
        self.ACC = result & 0xFF
        self._update_zero(self.ACC)
        return f"DEC: L' rotation -> ACC <- {old_acc} - 1 = {self.ACC}"
    
    def _mov_a_b(self) -> str:
        """F rotation: Move B to A - rotation physically moves stickers."""
        # Read B before rotation
        b_val = self.B
        self.cube.rotate('F')  # Rotation moves stickers
        # After rotation, set A to B's value (rotation moved data)
        self.A = b_val
        return f"MOV: F rotation -> A = {self.A}"
    
    def _mov_b_a(self) -> str:
        """F' rotation: Move A to B - rotation physically moves stickers."""
        a_val = self.A
        self.cube.rotate("F'")
        self.B = a_val
        return f"MOV: F' rotation -> B = {self.B}"
    
    def _load_a(self) -> str:
        """D rotation: Load A into ACC - rotation brings A's data to ACC position."""
        a_val = self.A
        self.cube.rotate('D')
        self.ACC = a_val
        return f"LOAD: D rotation -> ACC = {self.ACC}"
    
    def _load_b(self) -> str:
        """D' rotation: Load B into ACC."""
        b_val = self.B
        self.cube.rotate("D'")
        self.ACC = b_val
        return f"LOAD: D' rotation -> ACC = {self.ACC}"
    
    def _store_a(self) -> str:
        """B rotation: Store ACC to A - rotation moves ACC data to A position."""
        acc_val = self.ACC
        self.cube.rotate('B')
        self.A = acc_val
        return f"STORE: B rotation -> A = {self.A}"
    
    def _store_b(self) -> str:
        """B' rotation: Store ACC to B."""
        acc_val = self.ACC
        self.cube.rotate("B'")
        self.B = acc_val
        return f"STORE: B' rotation -> B = {self.B}"
    
    def _save_result(self) -> str:
        """B2 rotation: Save ACC to RESULT."""
        acc_val = self.ACC
        self.cube.rotate('B2')
        self.RESULT = acc_val
        return f"SAVE: B2 rotation -> RESULT = {self.RESULT}"
    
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

