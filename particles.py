# particles.py
import pygame
import random
import math
from constants import *

class Particle:
    def __init__(self, x, y, vx, vy, life, color, size=2, ash=False):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color = color; self.size = size; self.ash = ash

    def update(self):
        self.x += self.vx; self.y += self.vy; self.life -= 1
        if not self.ash: self.vy += 0.1; self.size *= 0.99
        else: self.vy = 0.5; self.vx = math.sin(pygame.time.get_ticks()*0.001 + self.y) * 0.5

    def draw(self, surf, cam_x, lc=None, lr=0):
        if self.life <= 0: return
        sx = self.x - cam_x
        if not (-20 < sx < SCREEN_WIDTH+20): return
        if self.ash and lc and math.hypot(sx - lc[0], self.y - lc[1]) > lr: return
        alpha = int(255 * (self.life / self.max_life))
        color = (*self.color, alpha)
        s = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (int(self.size), int(self.size)), int(self.size))
        surf.blit(s, (int(sx), int(self.y)))

class ParticleSystem:
    def __init__(self): self.particles = []

    def emit(self, x, y, count, color, lr, sr, size=2, dir=0):
        for _ in range(count):
            angle = dir + random.uniform(-0.5, 0.5)
            speed = random.uniform(*sr)
            vx, vy = math.cos(angle)*speed, math.sin(angle)*speed
            self.particles.append(Particle(x, y, vx, vy, random.randint(*lr), color, size))

    def emit_ash(self, cam_x):
        x = cam_x + random.randint(0, SCREEN_WIDTH)
        y = -10
        self.particles.append(Particle(x, y, 0, 0, random.randint(300, 600),
                                       (180,180,190), random.uniform(1,3), ash=True))

    def update(self, cam_x, heavy=False):
        self.particles = [p for p in self.particles if p.life > 0 and p.y < SCREEN_HEIGHT]
        for p in self.particles: p.update()
        if random.random() < (0.6 if heavy else 0.3): self.emit_ash(cam_x)

    def draw(self, surf, cam_x, lc=None, lr=0):
        for p in self.particles: p.draw(surf, cam_x, lc, lr)