"""
cube.py - Rubik's Cube Representation

A pure Rubik's Cube data structure where all data is stored as sticker colors.

=== BIT ENCODING ===

Each sticker encodes a single bit:
  - White (W) = 0
  - Red (R)   = 1

=== CUBE LAYOUT ===

Standard Rubik's Cube with 6 faces, each a 3x3 grid:
  U = Up (top)
  D = Down (bottom)
  F = Front
  B = Back
  L = Left
  R = Right

Each face indexed as:
  [0][0] [0][1] [0][2]
  [1][0] [1][1] [1][2]
  [2][0] [2][1] [2][2]

Total: 54 stickers = 54 bits

=== ROTATION NOTATION ===

  U, U' = Up face clockwise / counter-clockwise
  D, D' = Down face clockwise / counter-clockwise
  F, F' = Front face clockwise / counter-clockwise
  B, B' = Back face clockwise / counter-clockwise
  L, L' = Left face clockwise / counter-clockwise
  R, R' = Right face clockwise / counter-clockwise
  
  X2 = Double rotation (e.g., U2 = U + U)
  
Slice moves (middle layers):
  M, M' = Middle layer (between L and R)
  E, E' = Equator layer (between U and D)
  S, S' = Standing layer (between F and B)

"""

from typing import Dict, List, Tuple
from copy import deepcopy


# Bit encoding
BIT_COLORS = {0: 'W', 1: 'R'}  # White = 0, Red = 1
COLOR_BITS = {'W': 0, 'R': 1, 'O': 1, 'B': 1, 'G': 1, 'Y': 1}


class RubiksCube:
    """
    A 3x3x3 Rubik's Cube represented as 6 faces of 3x3 sticker grids.
    All data is stored as sticker colors encoding bits.
    """
    
    def __init__(self, initial_state: Dict[str, List[List[str]]] = None):
        """Initialize cube. Default is all-white (all zeros)."""
        if initial_state:
            self.faces = deepcopy(initial_state)
        else:
            # All white = all zeros
            self.faces = {
                face: [['W' for _ in range(3)] for _ in range(3)]
                for face in ['U', 'D', 'F', 'B', 'L', 'R']
            }
    
    # === BIT ACCESS ===
    
    def get_bit(self, face: str, row: int, col: int) -> int:
        """Read a bit from a sticker position."""
        color = self.faces[face][row][col]
        return COLOR_BITS.get(color, 0)
    
    def set_bit(self, face: str, row: int, col: int, bit: int):
        """Write a bit to a sticker position."""
        self.faces[face][row][col] = BIT_COLORS[bit & 1]
    
    def get_byte(self, positions: List[Tuple[str, int, int]]) -> int:
        """Read 8 bits from positions (MSB first) as a byte."""
        value = 0
        for i, (face, row, col) in enumerate(positions[:8]):
            value |= (self.get_bit(face, row, col) << (7 - i))
        return value
    
    def set_byte(self, positions: List[Tuple[str, int, int]], value: int):
        """Write a byte to 8 positions (MSB first)."""
        for i, (face, row, col) in enumerate(positions[:8]):
            self.set_bit(face, row, col, (value >> (7 - i)) & 1)
    
    # === FACE ROTATION HELPERS ===
    
    def _rotate_face_cw(self, face: str):
        """Rotate face 90° clockwise (face only, not edges)."""
        f = self.faces[face]
        self.faces[face] = [
            [f[2][0], f[1][0], f[0][0]],
            [f[2][1], f[1][1], f[0][1]],
            [f[2][2], f[1][2], f[0][2]],
        ]
    
    def _rotate_face_ccw(self, face: str):
        """Rotate face 90° counter-clockwise."""
        f = self.faces[face]
        self.faces[face] = [
            [f[0][2], f[1][2], f[2][2]],
            [f[0][1], f[1][1], f[2][1]],
            [f[0][0], f[1][0], f[2][0]],
        ]
    
    # === STANDARD ROTATIONS ===
    
    def rotate_U(self):
        """Up face clockwise."""
        self._rotate_face_cw('U')
        temp = self.faces['F'][0][:]
        self.faces['F'][0] = self.faces['R'][0][:]
        self.faces['R'][0] = self.faces['B'][0][:]
        self.faces['B'][0] = self.faces['L'][0][:]
        self.faces['L'][0] = temp
    
    def rotate_U_prime(self):
        """Up face counter-clockwise."""
        self._rotate_face_ccw('U')
        temp = self.faces['F'][0][:]
        self.faces['F'][0] = self.faces['L'][0][:]
        self.faces['L'][0] = self.faces['B'][0][:]
        self.faces['B'][0] = self.faces['R'][0][:]
        self.faces['R'][0] = temp
    
    def rotate_D(self):
        """Down face clockwise."""
        self._rotate_face_cw('D')
        temp = self.faces['F'][2][:]
        self.faces['F'][2] = self.faces['L'][2][:]
        self.faces['L'][2] = self.faces['B'][2][:]
        self.faces['B'][2] = self.faces['R'][2][:]
        self.faces['R'][2] = temp
    
    def rotate_D_prime(self):
        """Down face counter-clockwise."""
        self._rotate_face_ccw('D')
        temp = self.faces['F'][2][:]
        self.faces['F'][2] = self.faces['R'][2][:]
        self.faces['R'][2] = self.faces['B'][2][:]
        self.faces['B'][2] = self.faces['L'][2][:]
        self.faces['L'][2] = temp
    
    def rotate_F(self):
        """Front face clockwise."""
        self._rotate_face_cw('F')
        temp = self.faces['U'][2][:]
        self.faces['U'][2] = [self.faces['L'][2][2], self.faces['L'][1][2], self.faces['L'][0][2]]
        for i in range(3):
            self.faces['L'][i][2] = self.faces['D'][0][i]
        self.faces['D'][0] = [self.faces['R'][2][0], self.faces['R'][1][0], self.faces['R'][0][0]]
        for i in range(3):
            self.faces['R'][i][0] = temp[i]
    
    def rotate_F_prime(self):
        """Front face counter-clockwise."""
        self._rotate_face_ccw('F')
        temp = self.faces['U'][2][:]
        self.faces['U'][2] = [self.faces['R'][0][0], self.faces['R'][1][0], self.faces['R'][2][0]]
        for i in range(3):
            self.faces['R'][i][0] = self.faces['D'][0][2 - i]
        self.faces['D'][0] = [self.faces['L'][0][2], self.faces['L'][1][2], self.faces['L'][2][2]]
        for i in range(3):
            self.faces['L'][i][2] = temp[2 - i]
    
    def rotate_B(self):
        """Back face clockwise."""
        self._rotate_face_cw('B')
        temp = self.faces['U'][0][:]
        self.faces['U'][0] = [self.faces['R'][0][2], self.faces['R'][1][2], self.faces['R'][2][2]]
        for i in range(3):
            self.faces['R'][i][2] = self.faces['D'][2][2 - i]
        self.faces['D'][2] = [self.faces['L'][0][0], self.faces['L'][1][0], self.faces['L'][2][0]]
        for i in range(3):
            self.faces['L'][i][0] = temp[2 - i]
    
    def rotate_B_prime(self):
        """Back face counter-clockwise."""
        self._rotate_face_ccw('B')
        temp = self.faces['U'][0][:]
        self.faces['U'][0] = [self.faces['L'][2][0], self.faces['L'][1][0], self.faces['L'][0][0]]
        for i in range(3):
            self.faces['L'][i][0] = self.faces['D'][2][i]
        self.faces['D'][2] = [self.faces['R'][2][2], self.faces['R'][1][2], self.faces['R'][0][2]]
        for i in range(3):
            self.faces['R'][i][2] = temp[i]
    
    def rotate_L(self):
        """Left face clockwise."""
        self._rotate_face_cw('L')
        temp = [self.faces['U'][i][0] for i in range(3)]
        for i in range(3):
            self.faces['U'][i][0] = self.faces['B'][2 - i][2]
        for i in range(3):
            self.faces['B'][i][2] = self.faces['D'][2 - i][0]
        for i in range(3):
            self.faces['D'][i][0] = self.faces['F'][i][0]
        for i in range(3):
            self.faces['F'][i][0] = temp[i]
    
    def rotate_L_prime(self):
        """Left face counter-clockwise."""
        self._rotate_face_ccw('L')
        temp = [self.faces['U'][i][0] for i in range(3)]
        for i in range(3):
            self.faces['U'][i][0] = self.faces['F'][i][0]
        for i in range(3):
            self.faces['F'][i][0] = self.faces['D'][i][0]
        for i in range(3):
            self.faces['D'][i][0] = self.faces['B'][2 - i][2]
        for i in range(3):
            self.faces['B'][i][2] = temp[2 - i]
    
    def rotate_R(self):
        """Right face clockwise."""
        self._rotate_face_cw('R')
        temp = [self.faces['U'][i][2] for i in range(3)]
        for i in range(3):
            self.faces['U'][i][2] = self.faces['F'][i][2]
        for i in range(3):
            self.faces['F'][i][2] = self.faces['D'][i][2]
        for i in range(3):
            self.faces['D'][i][2] = self.faces['B'][2 - i][0]
        for i in range(3):
            self.faces['B'][i][0] = temp[2 - i]
    
    def rotate_R_prime(self):
        """Right face counter-clockwise."""
        self._rotate_face_ccw('R')
        temp = [self.faces['U'][i][2] for i in range(3)]
        for i in range(3):
            self.faces['U'][i][2] = self.faces['B'][2 - i][0]
        for i in range(3):
            self.faces['B'][i][0] = self.faces['D'][2 - i][2]
        for i in range(3):
            self.faces['D'][i][2] = self.faces['F'][i][2]
        for i in range(3):
            self.faces['F'][i][2] = temp[i]
    
    # === SLICE MOVES (Middle layers) ===
    
    def rotate_M(self):
        """M slice: middle layer between L and R, follows L direction."""
        temp = [self.faces['U'][i][1] for i in range(3)]
        for i in range(3):
            self.faces['U'][i][1] = self.faces['B'][2 - i][1]
        for i in range(3):
            self.faces['B'][i][1] = self.faces['D'][2 - i][1]
        for i in range(3):
            self.faces['D'][i][1] = self.faces['F'][i][1]
        for i in range(3):
            self.faces['F'][i][1] = temp[i]
    
    def rotate_M_prime(self):
        """M' slice: opposite of M."""
        temp = [self.faces['U'][i][1] for i in range(3)]
        for i in range(3):
            self.faces['U'][i][1] = self.faces['F'][i][1]
        for i in range(3):
            self.faces['F'][i][1] = self.faces['D'][i][1]
        for i in range(3):
            self.faces['D'][i][1] = self.faces['B'][2 - i][1]
        for i in range(3):
            self.faces['B'][i][1] = temp[2 - i]
    
    def rotate_E(self):
        """E slice: equator between U and D, follows D direction."""
        temp = self.faces['F'][1][:]
        self.faces['F'][1] = self.faces['L'][1][:]
        self.faces['L'][1] = self.faces['B'][1][:]
        self.faces['B'][1] = self.faces['R'][1][:]
        self.faces['R'][1] = temp
    
    def rotate_E_prime(self):
        """E' slice: opposite of E."""
        temp = self.faces['F'][1][:]
        self.faces['F'][1] = self.faces['R'][1][:]
        self.faces['R'][1] = self.faces['B'][1][:]
        self.faces['B'][1] = self.faces['L'][1][:]
        self.faces['L'][1] = temp
    
    def rotate_S(self):
        """S slice: standing between F and B, follows F direction."""
        temp = self.faces['U'][1][:]
        self.faces['U'][1] = [self.faces['L'][2][1], self.faces['L'][1][1], self.faces['L'][0][1]]
        for i in range(3):
            self.faces['L'][i][1] = self.faces['D'][1][i]
        self.faces['D'][1] = [self.faces['R'][2][1], self.faces['R'][1][1], self.faces['R'][0][1]]
        for i in range(3):
            self.faces['R'][i][1] = temp[i]
    
    def rotate_S_prime(self):
        """S' slice: opposite of S."""
        temp = self.faces['U'][1][:]
        self.faces['U'][1] = [self.faces['R'][0][1], self.faces['R'][1][1], self.faces['R'][2][1]]
        for i in range(3):
            self.faces['R'][i][1] = self.faces['D'][1][2 - i]
        self.faces['D'][1] = [self.faces['L'][0][1], self.faces['L'][1][1], self.faces['L'][2][1]]
        for i in range(3):
            self.faces['L'][i][1] = temp[2 - i]
    
    # === ROTATION DISPATCHER ===
    
    def rotate(self, move: str):
        """Apply a rotation by name."""
        rotations = {
            'U': self.rotate_U, "U'": self.rotate_U_prime,
            'D': self.rotate_D, "D'": self.rotate_D_prime,
            'F': self.rotate_F, "F'": self.rotate_F_prime,
            'B': self.rotate_B, "B'": self.rotate_B_prime,
            'L': self.rotate_L, "L'": self.rotate_L_prime,
            'R': self.rotate_R, "R'": self.rotate_R_prime,
            'M': self.rotate_M, "M'": self.rotate_M_prime,
            'E': self.rotate_E, "E'": self.rotate_E_prime,
            'S': self.rotate_S, "S'": self.rotate_S_prime,
        }
        
        # Handle double rotations (e.g., U2)
        if move.endswith('2'):
            base = move[:-1]
            if base in rotations:
                rotations[base]()
                rotations[base]()
                return
        
        if move in rotations:
            rotations[move]()
        else:
            raise ValueError(f"Unknown rotation: {move}")
    
    def copy(self) -> 'RubiksCube':
        """Deep copy of the cube."""
        return RubiksCube(self.faces)
    
    def __repr__(self) -> str:
        """Simple string representation."""
        lines = []
        for face in ['U', 'F', 'R', 'B', 'L', 'D']:
            bits = ''.join(str(self.get_bit(face, r, c)) for r in range(3) for c in range(3))
            lines.append(f"{face}: {bits}")
        return '\n'.join(lines)
