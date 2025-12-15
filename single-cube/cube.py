"""
cube.py - Single Rubik's Cube for 8-bit Machine

A 3x3x3 Rubik's Cube where all data is stored as sticker colors.

=== BIT ENCODING ===
  White (W) = 0
  Red (R)   = 1

=== CUBE LAYOUT ===
  6 faces × 9 stickers = 54 bits total

"""

from typing import Dict, List, Tuple
from copy import deepcopy


BIT_COLORS = {0: 'W', 1: 'R'}
COLOR_BITS = {'W': 0, 'R': 1, 'O': 1, 'B': 1, 'G': 1, 'Y': 1}


class RubiksCube:
    """A 3x3x3 Rubik's Cube with 54 stickers encoding bits."""
    
    def __init__(self, initial_state: Dict[str, List[List[str]]] = None):
        if initial_state:
            self.faces = deepcopy(initial_state)
        else:
            self.faces = {
                face: [['W' for _ in range(3)] for _ in range(3)]
                for face in ['U', 'D', 'F', 'B', 'L', 'R']
            }
    
    def get_bit(self, face: str, row: int, col: int) -> int:
        return COLOR_BITS.get(self.faces[face][row][col], 0)
    
    def set_bit(self, face: str, row: int, col: int, bit: int):
        self.faces[face][row][col] = BIT_COLORS[bit & 1]
    
    def get_byte(self, positions: List[Tuple[str, int, int]]) -> int:
        value = 0
        for i, (face, row, col) in enumerate(positions[:8]):
            value |= (self.get_bit(face, row, col) << (7 - i))
        return value
    
    def set_byte(self, positions: List[Tuple[str, int, int]], value: int):
        for i, (face, row, col) in enumerate(positions[:8]):
            self.set_bit(face, row, col, (value >> (7 - i)) & 1)
    
    def _rotate_face_cw(self, face: str):
        f = self.faces[face]
        self.faces[face] = [
            [f[2][0], f[1][0], f[0][0]],
            [f[2][1], f[1][1], f[0][1]],
            [f[2][2], f[1][2], f[0][2]],
        ]
    
    def _rotate_face_ccw(self, face: str):
        f = self.faces[face]
        self.faces[face] = [
            [f[0][2], f[1][2], f[2][2]],
            [f[0][1], f[1][1], f[2][1]],
            [f[0][0], f[1][0], f[2][0]],
        ]
    
    def rotate_U(self):
        self._rotate_face_cw('U')
        temp = self.faces['F'][0][:]
        self.faces['F'][0] = self.faces['R'][0][:]
        self.faces['R'][0] = self.faces['B'][0][:]
        self.faces['B'][0] = self.faces['L'][0][:]
        self.faces['L'][0] = temp
    
    def rotate_U_prime(self):
        self._rotate_face_ccw('U')
        temp = self.faces['F'][0][:]
        self.faces['F'][0] = self.faces['L'][0][:]
        self.faces['L'][0] = self.faces['B'][0][:]
        self.faces['B'][0] = self.faces['R'][0][:]
        self.faces['R'][0] = temp
    
    def rotate_D(self):
        self._rotate_face_cw('D')
        temp = self.faces['F'][2][:]
        self.faces['F'][2] = self.faces['L'][2][:]
        self.faces['L'][2] = self.faces['B'][2][:]
        self.faces['B'][2] = self.faces['R'][2][:]
        self.faces['R'][2] = temp
    
    def rotate_D_prime(self):
        self._rotate_face_ccw('D')
        temp = self.faces['F'][2][:]
        self.faces['F'][2] = self.faces['R'][2][:]
        self.faces['R'][2] = self.faces['B'][2][:]
        self.faces['B'][2] = self.faces['L'][2][:]
        self.faces['L'][2] = temp
    
    def rotate_F(self):
        self._rotate_face_cw('F')
        temp = self.faces['U'][2][:]
        self.faces['U'][2] = [self.faces['L'][2][2], self.faces['L'][1][2], self.faces['L'][0][2]]
        for i in range(3):
            self.faces['L'][i][2] = self.faces['D'][0][i]
        self.faces['D'][0] = [self.faces['R'][2][0], self.faces['R'][1][0], self.faces['R'][0][0]]
        for i in range(3):
            self.faces['R'][i][0] = temp[i]
    
    def rotate_F_prime(self):
        self._rotate_face_ccw('F')
        temp = self.faces['U'][2][:]
        self.faces['U'][2] = [self.faces['R'][0][0], self.faces['R'][1][0], self.faces['R'][2][0]]
        for i in range(3):
            self.faces['R'][i][0] = self.faces['D'][0][2 - i]
        self.faces['D'][0] = [self.faces['L'][0][2], self.faces['L'][1][2], self.faces['L'][2][2]]
        for i in range(3):
            self.faces['L'][i][2] = temp[2 - i]
    
    def rotate_B(self):
        self._rotate_face_cw('B')
        temp = self.faces['U'][0][:]
        self.faces['U'][0] = [self.faces['R'][0][2], self.faces['R'][1][2], self.faces['R'][2][2]]
        for i in range(3):
            self.faces['R'][i][2] = self.faces['D'][2][2 - i]
        self.faces['D'][2] = [self.faces['L'][0][0], self.faces['L'][1][0], self.faces['L'][2][0]]
        for i in range(3):
            self.faces['L'][i][0] = temp[2 - i]
    
    def rotate_B_prime(self):
        self._rotate_face_ccw('B')
        temp = self.faces['U'][0][:]
        self.faces['U'][0] = [self.faces['L'][2][0], self.faces['L'][1][0], self.faces['L'][0][0]]
        for i in range(3):
            self.faces['L'][i][0] = self.faces['D'][2][i]
        self.faces['D'][2] = [self.faces['R'][2][2], self.faces['R'][1][2], self.faces['R'][0][2]]
        for i in range(3):
            self.faces['R'][i][2] = temp[i]
    
    def rotate_L(self):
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
    
    def rotate(self, move: str):
        """Apply rotation by name."""
        rotations = {
            'U': self.rotate_U, "U'": self.rotate_U_prime,
            'D': self.rotate_D, "D'": self.rotate_D_prime,
            'F': self.rotate_F, "F'": self.rotate_F_prime,
            'B': self.rotate_B, "B'": self.rotate_B_prime,
            'L': self.rotate_L, "L'": self.rotate_L_prime,
            'R': self.rotate_R, "R'": self.rotate_R_prime,
        }
        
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
        return RubiksCube(self.faces)

