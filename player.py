# player.py
import pygame
import math
import random
from constants import *

class Player:
    def __init__(self):
        self.width, self.height = 24, 46
        self.x, self.y = 150, GROUND_Y - self.height
        self.vel_x, self.vel_y = 0, 0
        self.on_ground = True
        self.coyote_timer = 0
        self.jump_buffer_timer = 0
        self.flame = FLAME_MAX
        self.invincible = 0
        self.facing_right = True
        self.attack_timer = 0
        self.attack_cooldown_timer = 0
        self.attack_hitbox = None
        self.near_brazier = False
        self.max_jumps = 1

        self.dash_timer = 0
        self.dash_cooldown = 0
        self.shield_timer = 0
        self.shield_cost_per_frame = 0.5
        self.wall_sliding = False
        self.wall_jump_dir = 0

        self.brazier_buff = False

    @property
    def rect(self): return pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self, keys, shadows, platforms, walls):
        move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        if move_left: self.facing_right = False
        elif move_right: self.facing_right = True

        # Dash
        if keys[pygame.K_LSHIFT] and self.dash_cooldown <= 0 and self.flame >= 5:
            self.dash_timer = 10
            self.dash_cooldown = 30
            self.flame -= 5
            self.vel_x = (PLAYER_SPEED * 3) * (1 if self.facing_right else -1)
            self.vel_y = 0

        if self.dash_timer > 0:
            self.dash_timer -= 1
            self.vel_x *= 0.9
            if self.dash_timer == 0:
                self.vel_x = max(-PLAYER_SPEED, min(PLAYER_SPEED, self.vel_x))
        else:
            if move_left: self.vel_x -= ACCELERATION
            elif move_right: self.vel_x += ACCELERATION
            else: self.vel_x *= FRICTION
            self.vel_x = max(-PLAYER_SPEED, min(PLAYER_SPEED, self.vel_x))
        self.x += self.vel_x
        self.x = max(0, min(self.x, WORLD_WIDTH - self.width))

        # Shield
        if keys[pygame.K_g] and self.flame > 0:
            self.shield_timer = 2
        else:
            self.shield_timer = 0
        if self.shield_timer > 0:
            self.flame = max(0, self.flame - self.shield_cost_per_frame)
            self.invincible = 5

        # Wall slide/jump
        self.wall_sliding = False
        on_wall = False
        wall_left = False
        if self.x <= 0:
            on_wall = True; wall_left = True
        elif self.x >= WORLD_WIDTH - self.width:
            on_wall = True; wall_left = False
        for w in walls:
            if self.rect.colliderect(w.rect):
                if self.vel_x > 0:
                    self.x = w.x - self.width
                    on_wall = True; wall_left = False
                elif self.vel_x < 0:
                    self.x = w.x + w.width
                    on_wall = True; wall_left = True
        if on_wall and not self.on_ground and self.vel_y > 0:
            self.wall_sliding = True
            self.vel_y = min(self.vel_y, 2)
            if keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]:
                self.vel_y = JUMP_VELOCITY * 0.8
                self.vel_x = (PLAYER_SPEED * 1.5) * (-1 if wall_left else 1)
                return

        if not self.dash_timer:
            self.vel_y += GRAVITY
        self.y += self.vel_y

        grounded = False
        if self.y >= GROUND_Y - self.height:
            self.y = GROUND_Y - self.height
            self.vel_y = 0
            grounded = True
        else:
            for p in platforms:
                if p.is_solid(self, self.x, self.y + self.height, self.flame):
                    if (self.vel_y >= 0 and
                        self.x + self.width > p.x and self.x < p.x + p.width and
                        self.y + self.height >= p.y and self.y + self.height - self.vel_y <= p.y):
                        self.y = p.y - self.height
                        self.vel_y = 0
                        grounded = True
                        break
        self.on_ground = grounded

        if self.on_ground: self.coyote_timer = COYOTE_TIME_FRAMES
        else: self.coyote_timer = max(0, self.coyote_timer - 1)
        self.jump_buffer_timer = max(0, self.jump_buffer_timer - 1)
        if self.invincible > 0 and not self.shield_timer: self.invincible -= 1
        if self.attack_timer > 0: self.attack_timer -= 1
        if self.attack_timer == 0: self.attack_hitbox = None
        if self.attack_cooldown_timer > 0: self.attack_cooldown_timer -= 1
        if self.dash_cooldown > 0: self.dash_cooldown -= 1

        self.near_brazier = False
        if not self.shield_timer:
            drain = FLAME_DRAIN_PER_FRAME
            if self.x > DARKNESS_DRAIN_DISTANCE:
                drain += (self.x - DARKNESS_DRAIN_DISTANCE) / 3000 * 0.02
            for sh in shadows:
                if abs(sh.x - self.x) < 150 and sh.awake:
                    dist = max(1, math.hypot(sh.x - self.x, sh.y - self.y))
                    drain += 0.01 * (1 - dist / 150)
            self.flame = max(0, self.flame - drain)

    def jump(self):
        if self.coyote_timer > 0:
            self.vel_y = JUMP_VELOCITY
            self.coyote_timer = 0
            return True
        return False

    def collect_ember(self, amount=FLAME_EMBER_RESTORE):
        self.flame = min(FLAME_MAX, self.flame + amount)

    def take_damage(self, amount):
        if self.invincible <= 0:
            self.flame = max(0, self.flame - amount)
            self.invincible = INVINCIBLE_FRAMES
            self.vel_y = -5
            self.vel_x = -6 if self.facing_right else 6

    def attack(self):
        if self.flame < ATTACK_FLAME_COST or self.attack_cooldown_timer > 0: return False
        self.flame -= ATTACK_FLAME_COST
        self.attack_cooldown_timer = ATTACK_COOLDOWN
        self.attack_timer = ATTACK_DURATION
        cx = self.x + self.width//2 + (30 if self.facing_right else -30)
        cy = self.y + self.height//2
        self.attack_hitbox = pygame.Rect(cx - ATTACK_RADIUS, cy - ATTACK_RADIUS, ATTACK_RADIUS*2, ATTACK_RADIUS*2)
        return True

    def apply_brazier_buff(self, active):
        self.brazier_buff = active

    def get_light_radius_multiplier(self):
        return 1.3 if self.brazier_buff else 1.0

    def get_attack_cooldown_multiplier(self):
        return 0.5 if self.brazier_buff else 1.0

    def draw(self, surf, cam_x):
        sx = self.x - cam_x
        if self.invincible > 0 and (self.invincible // 4) % 2 == 0:
            return

        # Shield visual (unchanged)
        if self.shield_timer > 0:
            shield_radius = 35
            s = pygame.Surface((shield_radius*2, shield_radius*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 200, 100), (shield_radius, shield_radius), shield_radius)
            surf.blit(s, (sx + self.width//2 - shield_radius, self.y + self.height//2 - shield_radius))

        # ---- Knight Silhouette ----
        # Body / tabard
        body_color = GRAY_DARK
        tabard_color = GRAY_MED
        # Legs (two small rectangles)
        leg_w = 6
        leg_h = 12
        pygame.draw.rect(surf, body_color, (sx + 6, self.y + self.height - leg_h, leg_w, leg_h))
        pygame.draw.rect(surf, body_color, (sx + self.width - 6 - leg_w, self.y + self.height - leg_h, leg_w, leg_h))
        # Torso (armor)
        pygame.draw.rect(surf, body_color, (sx + 4, self.y + 10, self.width - 8, 26), border_radius=4)
        # Tabard stripe
        pygame.draw.rect(surf, tabard_color, (sx + self.width//2 - 4, self.y + 12, 8, 24), border_radius=2)
        # Shoulders (small rectangles)
        shoulder_w, shoulder_h = 10, 8
        pygame.draw.rect(surf, tabard_color, (sx, self.y + 12, shoulder_w, shoulder_h))
        pygame.draw.rect(surf, tabard_color, (sx + self.width - shoulder_w, self.y + 12, shoulder_w, shoulder_h))

        # Head / Helm
        head_radius = 8
        head_center_x = sx + self.width//2
        head_center_y = self.y + 6
        pygame.draw.circle(surf, body_color, (head_center_x, head_center_y), head_radius)
        # Visor slit
        visor_y = head_center_y + 2
        pygame.draw.line(surf, GRAY_LIGHT, (head_center_x - 4, visor_y), (head_center_x + 4, visor_y), 2)
        # Helmet plume (small triangle or line)
        plume_points = [(head_center_x, head_center_y - head_radius),
                        (head_center_x - 4, head_center_y - head_radius - 6),
                        (head_center_x + 4, head_center_y - head_radius - 6)]
        pygame.draw.polygon(surf, DARK_RED, plume_points)

        # Candle holder (small rectangle on top of head)
        candle_w, candle_h = 6, 12
        candle_x = head_center_x - candle_w//2
        candle_y = head_center_y - head_radius - candle_h - 6  # above plume
        pygame.draw.rect(surf, GRAY_MED, (candle_x, candle_y, candle_w, candle_h))
        # Flame (flickering)
        flame_radius = 5 + random.randint(-1, 1)
        flame_color = ORANGE if random.random() < 0.7 else AMBER
        flame_x = candle_x + candle_w//2
        flame_y = candle_y - flame_radius//2
        pygame.draw.circle(surf, flame_color, (flame_x, flame_y), flame_radius)
        pygame.draw.circle(surf, WHITE, (flame_x, flame_y), max(1, flame_radius//2))

        # Attack blast effect (unchanged)
        if self.attack_timer > 0 and self.attack_hitbox:
            br = int(ATTACK_RADIUS * (self.attack_timer/ATTACK_DURATION)*1.5)
            alpha = int(150 * (self.attack_timer/ATTACK_DURATION))
            s = pygame.Surface((br*2, br*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255,200,100,alpha), (br, br), br)
            surf.blit(s, (self.attack_hitbox.centerx - cam_x - br, self.attack_hitbox.centery - br))