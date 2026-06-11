# hud.py
import pygame
import os
import json
import random
from constants import *

class HUD:
    def __init__(self):
        self.font_lg=pygame.font.Font(None,48)
        self.font_md=pygame.font.Font(None,32)
        self.font_sm=pygame.font.Font(None,24)
        self.death_timer=0; self.death_dur=120
        self.narrative_text = ""
        self.narrative_timer = 0
        self.death_type = "fade"
        self.first_cursed = True
        # Tutorial prompts already shown
        self.shown_prompts = set()

    def show_narrative(self, text, duration=180):
        self.narrative_text = text
        self.narrative_timer = duration

    def show_tutorial(self, text, key):
        """Show tutorial message once per key."""
        if key not in self.shown_prompts:
            self.shown_prompts.add(key)
            self.show_narrative(text, 200)

    def update_narrative(self):
        if self.narrative_timer > 0:
            self.narrative_timer -= 1
            if self.narrative_timer == 0:
                self.narrative_text = ""

    def start_death(self, death_type="fade"):
        self.death_type = death_type
        self.death_timer = self.death_dur

    def draw_flame_bar(self,surf,flame,brazier_buff=False):
        bx,by=20,20; bw,bh=200,15
        pygame.draw.rect(surf,GRAY_DARK,(bx,by,bw,bh),border_radius=5)
        if flame>0:
            fw=int((flame/FLAME_MAX)*bw)
            col=(255,140+int((flame/FLAME_MAX)*115),0)
            pygame.draw.rect(surf,col,(bx,by,fw,bh),border_radius=5)
        if flame > 70: state="Empowered"
        elif flame > 30: state="Vulnerable"
        else: state="Dying"
        txt=self.font_sm.render(state,True,AMBER)
        surf.blit(txt,(bx,by+bh+20))
        if brazier_buff:
            buff_txt = self.font_sm.render("Brazier Resonance", True, ORANGE)
            surf.blit(buff_txt, (bx, by+bh+40))

    def draw_score(self,surf,score):
        txt=self.font_md.render(f"Distance: {int(score)}m",True,AMBER)
        surf.blit(txt,(SCREEN_WIDTH-200,20))

    def draw_narrative(self, surf):
        if self.narrative_text:
            lines = self.narrative_text.split('\n')
            for i, line in enumerate(lines):
                text_surf = self.font_md.render(line, True, AMBER)
                x = SCREEN_WIDTH//2 - text_surf.get_width()//2
                y = 50 + i*30
                surf.blit(text_surf, (x, y))

    def draw_title(self,surf,hs):
        surf.fill(BLACK)
        t=self.font_lg.render("CANDLE KNIGHT",True,AMBER)
        sub=self.font_md.render("Press ENTER to begin",True,ORANGE)
        inst=self.font_sm.render("Arrows/WASD, Space jump, X blast, G shield, Shift dash",True,GRAY_MED)
        best=self.font_sm.render(f"Best: {int(hs)}m",True,GRAY_LIGHT)
        surf.blit(t,(SCREEN_WIDTH//2-t.get_width()//2,100)); surf.blit(sub,(SCREEN_WIDTH//2-sub.get_width()//2,170))
        surf.blit(inst,(SCREEN_WIDTH//2-inst.get_width()//2,220)); surf.blit(best,(SCREEN_WIDTH//2-best.get_width()//2,270))

    def draw_pause(self,surf):
        o=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA); o.fill((0,0,0,200)); surf.blit(o,(0,0))
        p=self.font_lg.render("PAUSED",True,AMBER); r=self.font_sm.render("P resume, Q quit",True,WHITE)
        surf.blit(p,(SCREEN_WIDTH//2-p.get_width()//2,150)); surf.blit(r,(SCREEN_WIDTH//2-r.get_width()//2,220))

    def draw_gameover(self,surf,score,hs,prog=1.0,death_type="fade",stats=None):
        if death_type == "void":
            surf.fill(BLACK)
            t = self.font_lg.render("DEVOURED BY THE VOID", True, RED)
            sub = self.font_sm.render("Press ENTER to try again", True, GRAY_LIGHT)
            surf.blit(t, (SCREEN_WIDTH//2 - t.get_width()//2, SCREEN_HEIGHT//2 - 30))
            surf.blit(sub, (SCREEN_WIDTH//2 - sub.get_width()//2, SCREEN_HEIGHT//2 + 20))
            return
        o=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA); o.fill((0,0,0,int(200*prog))); surf.blit(o,(0,0))
        if prog>=1.0:
            t=self.font_lg.render("The Light Fades",True,RED)
            sc=self.font_md.render(f"Distance: {int(score)}m",True,AMBER)
            hs_txt=self.font_sm.render(f"Best: {int(hs)}m",True,GRAY_LIGHT)
            rs=self.font_sm.render("Press ENTER to try again",True,GRAY_MED)
            surf.blit(t,(SCREEN_WIDTH//2-t.get_width()//2,120))
            surf.blit(sc,(SCREEN_WIDTH//2-sc.get_width()//2,180))
            surf.blit(hs_txt,(SCREEN_WIDTH//2-hs_txt.get_width()//2,210))
            surf.blit(rs,(SCREEN_WIDTH//2-rs.get_width()//2,260))
            if stats:
                y = 290
                for key, val in stats.items():
                    txt = self.font_sm.render(f"{key}: {val}", True, GRAY_LIGHT)
                    surf.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, y))
                    y += 22

    def draw_win(self, surf, score, hs, stats):
        o=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA); o.fill((0,0,0,180)); surf.blit(o,(0,0))
        t=self.font_lg.render("The Bonfire is Lit!",True,AMBER)
        sub=self.font_md.render(f"Distance: {int(score)}m",True,WHITE)
        best=self.font_sm.render(f"Best: {int(hs)}m",True,GRAY_LIGHT)
        rs=self.font_sm.render("Press ENTER to replay",True,GRAY_LIGHT)
        surf.blit(t,(SCREEN_WIDTH//2-t.get_width()//2,80))
        surf.blit(sub,(SCREEN_WIDTH//2-sub.get_width()//2,130))
        surf.blit(best,(SCREEN_WIDTH//2-best.get_width()//2,160))
        # Stats
        if stats:
            y = 190
            for key, val in stats.items():
                txt = self.font_sm.render(f"{key}: {val}", True, GRAY_LIGHT)
                surf.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, y))
                y += 22
        # Encouragement
        encourages = [
            "The flame endures.",
            "You are the new Flame Keeper.",
            "Hope has been rekindled.",
            "The darkness retreats.",
            "A light that will never fade."
        ]
        enc_text = self.font_sm.render(random.choice(encourages), True, AMBER)
        surf.blit(enc_text, (SCREEN_WIDTH//2 - enc_text.get_width()//2, y + 10))
        surf.blit(rs, (SCREEN_WIDTH//2 - rs.get_width()//2, SCREEN_HEIGHT - 40))

    def draw_options(self,surf,sliders):
        surf.fill(BLACK)
        t=self.font_lg.render("Options",True,AMBER); surf.blit(t,(SCREEN_WIDTH//2-t.get_width()//2,30))
        for s in sliders: s.draw(surf,self.font_sm)
        back=self.font_sm.render("O back, F fullscreen",True,GRAY_LIGHT)
        surf.blit(back,(SCREEN_WIDTH//2-back.get_width()//2,SCREEN_HEIGHT-40))

class Slider:
    def __init__(self,x,y,w,mn,mx,init,label=""):
        self.rect=pygame.Rect(x,y,w,20); self.min=mn; self.max=mx; self.value=init; self.handle_r=8; self.label=label; self.dragging=False

    def handle_event(self,event):
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            if self.rect.collidepoint(event.pos): self.dragging=True
        elif event.type==pygame.MOUSEBUTTONUP and event.button==1: self.dragging=False
        elif event.type==pygame.MOUSEMOTION and self.dragging: self._update(event.pos[0])

    def _update(self,mx):
        rel=max(0,min(self.rect.width,mx-self.rect.x))
        self.value=self.min+(rel/self.rect.width)*(self.max-self.min)

    def draw(self,surf,font):
        pygame.draw.rect(surf,GRAY_DARK,self.rect,border_radius=10)
        fw=int((self.value-self.min)/(self.max-self.min)*self.rect.width)
        pygame.draw.rect(surf,AMBER,(self.rect.x,self.rect.y,fw,20),border_radius=10)
        pygame.draw.circle(surf,WHITE,(self.rect.x+fw,self.rect.centery),self.handle_r)
        txt=font.render(f"{self.label}: {int(self.value*100)}%",True,WHITE)
        surf.blit(txt,(self.rect.x,self.rect.y-25))

class HighScoreManager:
    def __init__(self):
        self.path=HIGHSCORE_FILE; self.hs=self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path) as f: return json.load(f).get("high_score",0)
            except: return 0
        return 0

    def save(self,score):
        if score>self.hs:
            self.hs=int(score)
            json.dump({"high_score":self.hs},open(self.path,"w"))