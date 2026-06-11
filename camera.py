# camera.py
from constants import *

class Camera:
    def __init__(self): self.x = 0
    def update(self, tx):
        target = tx - SCREEN_WIDTH//2
        self.x += (target - self.x) * 0.12
        self.x = max(0, min(self.x, WORLD_WIDTH - SCREEN_WIDTH))