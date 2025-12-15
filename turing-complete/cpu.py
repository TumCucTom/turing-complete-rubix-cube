"""
cpu.py - Turing-Complete Rubik's Cube CPU

=== PURE CUBE ARCHITECTURE ===

EVERYTHING is represented using Rubik's Cubes:

1. CPU CUBE - One cube holds all CPU state:
   - Register A (8 bits): Front face, top 8 stickers
   - Register B (8 bits): Right face, top 8 stickers
   - Accumulator (8 bits): Left face, top 8 stickers
   - Program Counter (8 bits): Back face, top 8 stickers
   - Zero Flag (1 bit): Up face center [1][1]
   - Carry Flag (1 bit): Down face center [1][1]

2. TAPE CUBES - Infinite chain of cubes as memory tape:
   - Each cube is one "cell" storing 8 bits
   - Cell value stored on Front face, top 8 stickers
   - Moving LEFT/RIGHT switches to adjacent cube
   - Tape extends infinitely in both directions

3. ALL OPERATIONS are cube rotations or cube switches:
   - Face rotations = CPU instructions
   - Switching active tape cube = moving tape head

=== INSTRUCTION SET ===

FACE ROTATIONS ON CPU CUBE (Arithmetic & Logic):
  U  = XOR   : ACC <- A XOR B
  U' = AND   : ACC <- A AND B
  R  = ADD   : ACC <- A + B
  R' = SUB   : ACC <- A - B
  L  = INC   : ACC <- ACC + 1
  L' = DEC   : ACC <- ACC - 1

FACE ROTATIONS ON CPU CUBE (Data Movement):
  F  = MOV   : A <- B
  F' = MOV   : B <- A
  D  = LOAD  : ACC <- A
  D' = LOAD  : ACC <- B
  B  = STORE : A <- ACC
  B' = STORE : B <- ACC

DOUBLE ROTATIONS (Control Flow):
  U2 = JZ    : Jump to ACC if Zero flag set
  R2 = JNZ   : Jump to ACC if Zero flag clear
  F2 = JC    : Jump to ACC if Carry flag set
  D2 = JNC   : Jump to ACC if Carry flag clear
  B2 = JMP   : Unconditional jump to ACC
  L2 = HLT   : Halt

SLICE MOVES (Memory Tape - operates on tape cubes):
  M  = READ  : ACC <- current tape cube value
  M' = WRITE : current tape cube value <- ACC
  E  = RIGHT : switch to right tape cube (move head right)
  E' = LEFT  : switch to left tape cube (move head left)

=== TURING COMPLETENESS ===

This system is Turing complete because:
1. Conditional branching (JZ, JNZ, JC, JNC)
2. Unconditional jumps (JMP)
3. Infinite memory tape (chain of cubes)
4. Read/write tape (READ, WRITE)
5. Halt condition (HLT)

"""

from typing import List, Dict, Tuple, Optional
from cube import RubiksCube


# =============================================================================
# STICKER MAPPINGS ON CPU CUBE
# =============================================================================

# Each 8-bit value uses the first 8 stickers of a face (reading order)
def _face_byte_positions(face: str) -> List[Tuple[str, int, int]]:
    """Get 8 sticker positions for a byte on a face."""
    return [
        (face, 0, 0), (face, 0, 1), (face, 0, 2),
        (face, 1, 0), (face, 1, 1), (face, 1, 2),
        (face, 2, 0), (face, 2, 1),
    ]

CPU_MAP = {
    'A': _face_byte_positions('F'),    # Register A on Front face
    'B': _face_byte_positions('R'),    # Register B on Right face
    'ACC': _face_byte_positions('L'),  # Accumulator on Left face
    'PC': _face_byte_positions('B'),   # Program Counter on Back face
    'Z': ('U', 1, 1),                  # Zero flag on Up center
    'C': ('D', 1, 1),                  # Carry flag on Down center
}

# Tape cubes store their value on Front face
TAPE_VALUE_POSITIONS = _face_byte_positions('F')


# =============================================================================
# TAPE CUBE CHAIN (Infinite Memory)
# =============================================================================

class CubeTape:
    """
    Infinite memory tape made of Rubik's Cubes.
    
    Each cube is one cell storing 8 bits.
    The tape extends infinitely in both directions.
    """
    
    def __init__(self):
        # Tape stored as dict: position -> RubiksCube
        # Negative positions extend left, positive extend right
        self._cubes: Dict[int, RubiksCube] = {}
        self._head: int = 0  # Current position
    
    def _ensure_cube(self, pos: int) -> RubiksCube:
        """Get or create cube at position."""
        if pos not in self._cubes:
            self._cubes[pos] = RubiksCube()  # New cube (all zeros)
        return self._cubes[pos]
    
    @property
    def position(self) -> int:
        """Current head position."""
        return self._head
    
    @property
    def current_cube(self) -> RubiksCube:
        """Get the cube at current head position."""
        return self._ensure_cube(self._head)
    
    def read(self) -> int:
        """Read 8-bit value from current tape cube."""
        cube = self.current_cube
        return cube.get_byte(TAPE_VALUE_POSITIONS)
    
    def write(self, value: int):
        """Write 8-bit value to current tape cube."""
        cube = self.current_cube
        cube.set_byte(TAPE_VALUE_POSITIONS, value & 0xFF)
    
    def move_right(self):
        """Move head to right cube (E rotation)."""
        self._head += 1
    
    def move_left(self):
        """Move head to left cube (E' rotation)."""
        self._head -= 1
    
    def rotate_current(self, move: str):
        """Apply a rotation to the current tape cube."""
        self.current_cube.rotate(move)


# =============================================================================
# CUBE CPU
# =============================================================================

class CubeCPU:
    """
    Turing-complete CPU where all state is stored on Rubik's Cubes.
    
    - One CPU cube holds registers, flags, PC
    - A chain of tape cubes provides infinite memory
    - All operations are cube rotations or cube switches
    """
    
    MAX_INSTRUCTIONS = 10000  # Safety limit for infinite loops
    
    def __init__(self):
        self.cpu_cube = RubiksCube()  # The CPU state cube
        self.tape = CubeTape()        # Infinite tape of cubes
        self.halted = False
        self._jump_target: Optional[int] = None
    
    # =========================================================================
    # REGISTER ACCESS (read/write CPU cube stickers)
    # =========================================================================
    
    def _get_reg(self, name: str) -> int:
        """Read 8-bit register from CPU cube."""
        return self.cpu_cube.get_byte(CPU_MAP[name])
    
    def _set_reg(self, name: str, value: int):
        """Write 8-bit register to CPU cube."""
        self.cpu_cube.set_byte(CPU_MAP[name], value & 0xFF)
    
    def _get_flag(self, name: str) -> int:
        """Read flag bit from CPU cube."""
        face, row, col = CPU_MAP[name]
        return self.cpu_cube.get_bit(face, row, col)
    
    def _set_flag(self, name: str, value: int):
        """Write flag bit to CPU cube."""
        face, row, col = CPU_MAP[name]
        self.cpu_cube.set_bit(face, row, col, value & 1)
    
    # Register properties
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
    def PC(self) -> int: return self._get_reg('PC')
    @PC.setter
    def PC(self, v: int): self._set_reg('PC', v)
    
    @property
    def Z(self) -> int: return self._get_flag('Z')
    @Z.setter
    def Z(self, v: int): self._set_flag('Z', v)
    
    @property
    def C(self) -> int: return self._get_flag('C')
    @C.setter
    def C(self, v: int): self._set_flag('C', v)
    
    # =========================================================================
    # FLAG HELPERS
    # =========================================================================
    
    def _update_zero(self, result: int):
        self.Z = 1 if (result & 0xFF) == 0 else 0
    
    def _update_carry(self, result: int, is_sub: bool = False):
        self.C = 1 if (result < 0 if is_sub else result > 0xFF) else 0
    
    # =========================================================================
    # INSTRUCTION IMPLEMENTATIONS
    # =========================================================================
    
    # --- Arithmetic & Logic ---
    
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
    
    # --- Data Movement ---
    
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
    
    # --- Control Flow ---
    
    def _jz(self) -> Tuple[str, bool]:
        if self.Z == 1:
            self._jump_target = self.ACC
            return f"JZ: Z=1, jump to {self.ACC}", True
        return f"JZ: Z=0, no jump", False
    
    def _jnz(self) -> Tuple[str, bool]:
        if self.Z == 0:
            self._jump_target = self.ACC
            return f"JNZ: Z=0, jump to {self.ACC}", True
        return f"JNZ: Z=1, no jump", False
    
    def _jc(self) -> Tuple[str, bool]:
        if self.C == 1:
            self._jump_target = self.ACC
            return f"JC: C=1, jump to {self.ACC}", True
        return f"JC: C=0, no jump", False
    
    def _jnc(self) -> Tuple[str, bool]:
        if self.C == 0:
            self._jump_target = self.ACC
            return f"JNC: C=0, jump to {self.ACC}", True
        return f"JNC: C=1, no jump", False
    
    def _jmp(self) -> Tuple[str, bool]:
        self._jump_target = self.ACC
        return f"JMP: jump to {self.ACC}", True
    
    def _hlt(self) -> str:
        self.halted = True
        return "HLT: halted"
    
    # --- Tape Operations (using tape cubes) ---
    
    def _read(self) -> str:
        """Read from current tape cube into ACC."""
        value = self.tape.read()
        self.ACC = value
        self._update_zero(value)
        return f"READ: ACC <- Tape[{self.tape.position}] = {value}"
    
    def _write(self) -> str:
        """Write ACC to current tape cube."""
        self.tape.write(self.ACC)
        return f"WRITE: Tape[{self.tape.position}] <- {self.ACC}"
    
    def _right(self) -> str:
        """Switch to right tape cube."""
        self.tape.move_right()
        return f"RIGHT: tape head -> position {self.tape.position}"
    
    def _left(self) -> str:
        """Switch to left tape cube."""
        self.tape.move_left()
        return f"LEFT: tape head -> position {self.tape.position}"
    
    # =========================================================================
    # INSTRUCTION DISPATCH
    # =========================================================================
    
    INSTRUCTIONS = {
        # Arithmetic & Logic
        'U': '_xor', "U'": '_and',
        'R': '_add', "R'": '_sub',
        'L': '_inc', "L'": '_dec',
        # Data Movement
        'F': '_mov_a_b', "F'": '_mov_b_a',
        'D': '_load_a', "D'": '_load_b',
        'B': '_store_a', "B'": '_store_b',
        # Control Flow (double rotations)
        'U2': '_jz', 'R2': '_jnz',
        'F2': '_jc', 'D2': '_jnc',
        'B2': '_jmp', 'L2': '_hlt',
        # Tape Operations (slice moves)
        'M': '_read', "M'": '_write',
        'E': '_right', "E'": '_left',
    }
    
    def execute(self, instruction: str) -> str:
        """Execute one instruction (cube rotation)."""
        if instruction not in self.INSTRUCTIONS:
            raise ValueError(f"Unknown instruction: {instruction}")
        
        self._jump_target = None
        method = getattr(self, self.INSTRUCTIONS[instruction])
        result = method()
        
        # Handle jump vs normal PC increment
        if isinstance(result, tuple):
            desc, jumped = result
            if jumped and self._jump_target is not None:
                self.PC = self._jump_target
            else:
                self.PC = (self.PC + 1) & 0xFF
            return desc
        else:
            self.PC = (self.PC + 1) & 0xFF
            return result
    
    def run(self, program: List[str], verbose: bool = True) -> int:
        """
        Run a program (list of instructions).
        
        Returns number of instructions executed.
        """
        self.halted = False
        self.PC = 0
        executed = 0
        
        if verbose:
            print(f"=== START ===")
            self.print_state()
        
        while not self.halted and executed < self.MAX_INSTRUCTIONS:
            pc = self.PC
            if pc < 0 or pc >= len(program):
                break
            
            instr = program[pc]
            desc = self.execute(instr)
            executed += 1
            
            if verbose:
                print(f"[{executed}] @{pc} {instr}: {desc}")
                self.print_state()
        
        if verbose:
            status = "HALTED" if self.halted else "COMPLETE"
            print(f"=== {status} ({executed} instructions) ===")
        
        return executed
    
    def print_state(self):
        """Print current CPU and tape state."""
        print(f"  A={self.A:3d} B={self.B:3d} ACC={self.ACC:3d} | Z={self.Z} C={self.C} | PC={self.PC}")
        print(f"  Tape: pos={self.tape.position}, value={self.tape.read()}")


# =============================================================================
# HELPER
# =============================================================================

def create_cpu(a: int = 0, b: int = 0, acc: int = 0) -> CubeCPU:
    """Create CPU with initial register values."""
    cpu = CubeCPU()
    cpu.A = a
    cpu.B = b
    cpu.ACC = acc
    return cpu
