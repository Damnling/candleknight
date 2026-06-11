# lighting.py
import pygame
import math
import random
from constants import *

class LightingSystem:
    def __init__(self):
        self.dark=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        self.vignette=self._mk_vignette()
        self.flicker=1.0

    def _mk_vignette(self):
        s=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA)
        cx,cy=SCREEN_WIDTH/2,SCREEN_HEIGHT/2
        md=math.hypot(cx,cy)
        for x in range(0,SCREEN_WIDTH,8):
            for y in range(0,SCREEN_HEIGHT,8):
                d=math.hypot(x-cx,y-cy)/md
                a=int(60*d)
                s.fill((0,0,0,a),(x,y,8,8))
        return s

    def draw(self,surf,player,cam_x,alpha_override=None):
        a=DARKNESS_ALPHA if alpha_override is None else alpha_override
        self.dark.fill((0,0,0,a))
        fr=player.flame/FLAME_MAX
        br=LIGHT_RADIUS_MIN+(LIGHT_RADIUS_MAX-LIGHT_RADIUS_MIN)*fr
        radius=int(br*self.flicker * player.get_light_radius_multiplier())+random.randint(-3,3)
        if radius>0:
            csx=player.x-cam_x+player.width//2
            cy=player.y-10
            for r in range(radius,0,-8):
                al=int(255-(r/radius)*255)
                col=(255,int(180*fr),50,al)
                s=pygame.Surface((radius*2,radius*2),pygame.SRCALPHA)
                pygame.draw.circle(s,col,(radius,radius),r)
                self.dark.blit(s,(csx-radius,cy-radius),special_flags=pygame.BLEND_RGBA_SUB)
        self.dark.blit(self.vignette,(0,0),special_flags=pygame.BLEND_RGBA_ADD)
        surf.blit(self.dark,(0,0))