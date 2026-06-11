# entities.py
import pygame
import random
import math
from constants import *

class LightPlatform:
    def __init__(self, x, y, w, h, min_flame=30):
        self.x, self.y = x, y
        self.width, self.height = w, h
        self.min_flame = min_flame
        self.alpha = 0

    def is_solid(self, player, px, py, flame):
        player_center = (player.x + player.width/2, player.y + player.height/2)
        plat_center = (self.x + self.width/2, self.y + self.height/2)
        dist = math.hypot(player_center[0] - plat_center[0], player_center[1] - plat_center[1])
        light_radius = LIGHT_RADIUS_MIN + (LIGHT_RADIUS_MAX - LIGHT_RADIUS_MIN) * (flame / FLAME_MAX)
        if dist < light_radius and flame >= self.min_flame:
            self.alpha = min(255, self.alpha + 20)
            return True
        else:
            self.alpha = max(0, self.alpha - 15)
            return False

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if self.alpha > 0:
            s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            s.fill((40, 40, 50, self.alpha))
            surf.blit(s, (sx, self.y))

class Wall:
    def __init__(self, x, y, w, h):
        self.x, self.y = x, y
        self.width, self.height = w, h
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        pygame.draw.rect(surf, (25, 25, 30), (sx, self.y, self.width, self.height))

class Ember:
    def __init__(self, x, y, cursed=False):
        self.x, self.y = x, y
        self.rect = pygame.Rect(x-8, y-8, 16, 16)
        self.active = True
        self.bob = random.uniform(0, math.pi)
        self.cursed = cursed
        self.special = False

    def draw(self, surf, cam_x):
        if not self.active: return
        sx = self.x - cam_x
        if not (-20 < sx < SCREEN_WIDTH+20): return
        sy = self.y + math.sin(pygame.time.get_ticks()*0.005 + self.bob)*4
        for r in range(12,0,-4):
            s = pygame.Surface((r*2,r*2), pygame.SRCALPHA)
            col = (*DARK_RED, 50) if self.cursed else (*AMBER, 50)
            pygame.draw.circle(s, col, (r,r), r)
            surf.blit(s, (sx - r, sy - r))
        pygame.draw.circle(surf, (255,100,100) if self.cursed else WHITE, (int(sx), int(sy)), 3)

class GroundSpike:
    def __init__(self, x):
        self.x=x; self.w=30; self.h=40; self.y=GROUND_Y-self.h
        self.rect=pygame.Rect(self.x, self.y+10, 30, 30)
        self.active=True

    def draw(self, surf, cam_x):
        if not self.active: return
        sx=self.x-cam_x
        if -50<sx<SCREEN_WIDTH+50:
            pygame.draw.polygon(surf, GRAY_DARK, [(sx,GROUND_Y),(sx+15,self.y),(sx+30,GROUND_Y)])

class Crawler:
    def __init__(self, x):
        self.x=x; self.w=40; self.h=25; self.y=GROUND_Y-self.h
        self.rect=pygame.Rect(self.x,self.y,40,25)
        self.patrol=x; self.sp=1.5; self.dir=1; self.active=True

    def update(self):
        if not self.active: return
        self.x+=self.sp*self.dir; self.rect.x=self.x
        if abs(self.x-self.patrol)>150: self.dir*=-1

    def draw(self, surf, cam_x):
        if not self.active: return
        sx=self.x-cam_x
        if -50<sx<SCREEN_WIDTH+50:
            pygame.draw.ellipse(surf, GRAY_DARK, (sx,self.y,40,25))
            ex=sx+(25 if self.dir==1 else 5)
            pygame.draw.circle(surf, RED, (int(ex),int(self.y+8)),3)
            pygame.draw.circle(surf, RED, (int(ex+10),int(self.y+8)),3)

class ShadowCreature:
    def __init__(self, x, y=None):
        if y is None: y = GROUND_Y - 40
        self.x, self.y = x, y
        self.width, self.height = 24, 40
        self.rect = pygame.Rect(self.x, self.y, 24, 40)
        self.awake = False
        self.speed = 2.5
        self.alpha = 0
        self.stun_timer = 0
        self.state = "idle"
        self.circle_dir = 1
        self.circle_timer = 0

    def update(self, player, light_radius, light_center):
        if self.stun_timer > 0:
            self.stun_timer -= 1
            self.alpha = max(0, self.alpha-5)
            return
        dx = self.x - player.x
        dy = self.y - player.y
        dist = math.hypot(dx, dy)
        in_light = dist < light_radius
        flame_ratio = player.flame / FLAME_MAX

        if flame_ratio > 0.7:
            if in_light:
                self.x += math.copysign(self.speed*1.2, dx)
                self.y += math.copysign(self.speed*0.5, dy)
            self.awake = True
        elif flame_ratio > 0.3:
            self.awake = True
            self.circle_timer += 1
            if self.circle_timer > 120:
                self.circle_dir *= -1
                self.circle_timer = 0
            perp_x = -dy * self.circle_dir * 0.02
            perp_y = dx * self.circle_dir * 0.02
            self.x += (dx * -0.01 + perp_x)
            self.y += (dy * -0.01 + perp_y)
            if dist < 80:
                self.x += math.copysign(self.speed*0.5, dx)
        else:
            self.awake = True
            if dist < 200:
                self.x -= math.copysign(self.speed*1.5, dx)
                self.y -= math.copysign(self.speed*0.5, dy)
            else:
                self.x -= math.copysign(self.speed, dx)

        self.x = max(0, min(WORLD_WIDTH - self.width, self.x))
        self.y = max(50, min(GROUND_Y - self.height, self.y))
        self.rect.x, self.rect.y = self.x, self.y
        self.alpha = min(255, self.alpha+8) if self.awake else max(0, self.alpha-5)

    def stun(self):
        self.stun_timer = SHADOW_STUN_DURATION
        self.awake = False

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if not (-50 < sx < SCREEN_WIDTH+50) or self.alpha <= 0: return
        s = pygame.Surface((24,40), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (10,10,15,self.alpha), (0,0,24,40))
        if self.awake and self.stun_timer==0:
            pygame.draw.circle(s, RED, (6,10), 3)
            pygame.draw.circle(s, RED, (18,10), 3)
        surf.blit(s, (sx, self.y))

class Brazier:
    def __init__(self, x):
        self.x=x; self.y=GROUND_Y-30; self.radius=120; self.active=True; self.lit=False
        self.guardian_defeated = False

    def ignite(self):
        if not self.lit:
            self.lit = True
            self.radius = 200

    def draw(self, surf, cam_x):
        sx=self.x-cam_x
        if -50<sx<SCREEN_WIDTH+50:
            col = ORANGE if self.lit else GRAY_MED
            pygame.draw.rect(surf, col, (sx, self.y, 20, 30))
            if self.lit:
                pygame.draw.circle(surf, ORANGE, (sx+10, self.y-5), 12+random.randint(-1,1))
                pygame.draw.circle(surf, WHITE, (sx+10, self.y-5), 5)

class MemoryFragment:
    def __init__(self, x, y, lore_text):
        self.x, self.y = x, y
        self.rect = pygame.Rect(x-10, y-10, 20, 20)
        self.active = True
        self.lore = lore_text

    def draw(self, surf, cam_x):
        if not self.active: return
        sx = self.x - cam_x
        if -20 < sx < SCREEN_WIDTH+20:
            pygame.draw.circle(surf, (100,100,255), (int(sx), int(self.y)), 8)
            pygame.draw.circle(surf, WHITE, (int(sx), int(self.y)), 3)

class Watcher:
    def __init__(self, x, y, gaze_range=200):
        self.x, self.y = x, y
        self.rect = pygame.Rect(x-10, y-10, 20, 20)
        self.gaze_range = gaze_range
        self.active = True
        self.drain_rate = 0.05
        self.alpha = 80

    def update(self, player):
        if not self.active: return
        dist = math.hypot(self.x - player.x, self.y - player.y)
        if dist < self.gaze_range and player.flame > 0:
            player.flame = max(0, player.flame - self.drain_rate)
        self.alpha = 150 if dist < self.gaze_range else 80

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if -50 < sx < SCREEN_WIDTH+50:
            s = pygame.Surface((20,20), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (80,80,200, self.alpha), (0,0,20,20))
            pygame.draw.circle(s, WHITE, (10,10), 3)
            surf.blit(s, (sx-10, self.y-10))

class BossShadow:
    def __init__(self, x, linked_brazier_index):
        self.x = x; self.y = GROUND_Y - 60
        self.width, self.height = 60, 60
        self.rect = pygame.Rect(self.x, self.y, 60, 60)
        self.health = 5
        self.active = True
        self.alpha = 0
        self.attack_cooldown = 0
        self.linked_brazier = linked_brazier_index
        self.drop_ember = None

    def update(self, player):
        if not self.active: return
        self.alpha = min(255, self.alpha + 2)
        dx = player.x - self.x
        if abs(dx) > 100:
            self.x += math.copysign(1.5, dx)
        self.rect.x = self.x
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        else:
            if abs(dx) < 80 and player.flame > 0:
                player.flame = max(0, player.flame - 0.1)
                self.attack_cooldown = 30

    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.active = False
            self.drop_ember = Ember(self.x + 30, self.y + 30, cursed=False)
            self.drop_ember.special = True
            return True
        return False

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if -80 < sx < SCREEN_WIDTH+80:
            s = pygame.Surface((60,60), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (30,30,40,self.alpha), (0,0,60,60))
            pygame.draw.circle(s, RED, (20,25), 5)
            pygame.draw.circle(s, RED, (40,25), 5)
            surf.blit(s, (sx, self.y))

class CompanionWisp:
    def __init__(self):
        self.x, self.y = 0, 0
        self.target_x, self.target_y = 0, 0
        self.alpha = 150
        self.warning = False

    def update(self, player, enemies):
        self.target_x = player.x + player.width//2 + (40 if player.facing_right else -40)
        self.target_y = player.y - 30
        self.x += (self.target_x - self.x) * 0.1
        self.y += (self.target_y - self.y) * 0.1
        danger = False
        for e in enemies:
            if hasattr(e, 'active') and e.active and hasattr(e, 'x'):
                if math.hypot(self.x - e.x, self.y - e.y) < 100:
                    danger = True; break
        self.warning = danger
        self.alpha = 200 if danger else 120

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if -20 < sx < SCREEN_WIDTH+20:
            col = (255,100,100, self.alpha) if self.warning else (200,200,255, self.alpha)
            s = pygame.Surface((12,12), pygame.SRCALPHA)
            pygame.draw.circle(s, col, (6,6), 6)
            surf.blit(s, (sx-6, self.y-6))

class GhostKnight:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width, self.height = 30, 60
        self.alpha = 0
        self.active = True

    def update(self, player):
        dist = math.hypot(self.x - player.x, self.y - player.y)
        if 150 < dist < 500:
            self.alpha = min(200, self.alpha + 2)
        else:
            self.alpha = max(0, self.alpha - 3)

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if self.alpha > 0 and -50 < sx < SCREEN_WIDTH+50:
            s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.rect(s, (40,40,60, self.alpha), (0,0,self.width, self.height//2))
            pygame.draw.circle(s, (40,40,60, self.alpha), (self.width//2, 0), self.width//2)
            pygame.draw.rect(s, (80,80,100, self.alpha), (self.width//2-2, -10, 4, 10))
            pygame.draw.circle(s, (255,200,100, self.alpha), (self.width//2, -12), 4)
            surf.blit(s, (sx, self.y))