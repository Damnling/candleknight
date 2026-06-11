# game.py
import pygame
import random
import math
import sys
from constants import *
from audio import SoundManager
from particles import ParticleSystem
from camera import Camera
from player import Player
from entities import CompanionWisp, Ember, ShadowCreature
from lighting import LightingSystem
from hud import HUD, Slider, HighScoreManager
from world import generate_world

class Game:
    def __init__(self):
        pygame.init(); pygame.mixer.init()
        self.screen=pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
        pygame.display.set_caption("Candle Knight: The Psychological Pilgrimage")
        self.clock=pygame.time.Clock()
        self.sounds=SoundManager()
        self.hud=HUD()
        self.hsm=HighScoreManager()
        self.fullscreen=False
        self.state="TITLE"
        self.sliders=[Slider(200,120,400,0,1,self.sounds.master_vol,"Master"),
                      Slider(200,180,400,0,1,self.sounds.sfx_vol,"SFX"),
                      Slider(200,240,400,0,1,self.sounds.amb_vol,"Ambient")]
        self.flicker_active=False; self.flicker_timer=0; self.next_flicker=1500
        self.surge_active=False; self.surge_timer=0; self.next_surge=2000
        self.final_chase=False; self.giant_shadow=None
        self.companion = CompanionWisp()
        # Stats tracking
        self.embers_collected = 0
        self.enemies_defeated = 0    # includes destroyed spikes, crawlers, killed bosses
        self.lore_fragments = 0
        self.final_boss_spawned = False
        self.final_boss = None
        self.death_triggered = False  # prevent double death
        self.reset()

    def reset(self):
        self.player=Player()
        self.camera=Camera()
        self.particles=ParticleSystem()
        self.lighting=LightingSystem()
        (self.shadows,self.embers,self.spikes,self.crawlers,
         self.platforms,self.braziers,self.memories,self.watchers,
         self.bosses,self.walls,self.ghost_knights) = generate_world()
        self.goal_x=WORLD_WIDTH-300
        self.score=0
        self.sounds.stop_ambient(); self.sounds.stop_heartbeat(); self.sounds.stop_crackle()
        self.hud.death_timer=0
        self.hud.death_type="fade"
        self.final_chase=False; self.giant_shadow=None
        self.flicker_active=False; self.surge_active=False
        self.companion = CompanionWisp()
        self.hud.first_cursed = True
        self.embers_collected = 0
        self.enemies_defeated = 0
        self.lore_fragments = 0
        self.final_boss_spawned = False
        self.final_boss = None
        self.death_triggered = False

    def run(self):
        running=True
        while running:
            keys=pygame.key.get_pressed()
            for event in pygame.event.get():
                if event.type==pygame.QUIT: running=False
                if self.state in["TITLE","DEAD","WIN"]:
                    if event.type==pygame.KEYDOWN and event.key==pygame.K_RETURN:
                        self.reset(); self.state="PLAYING"; self.sounds.start_ambient()
                if self.state=="TITLE":
                    if event.type==pygame.KEYDOWN and event.key==pygame.K_o: self.state="OPTIONS"
                elif self.state=="OPTIONS":
                    if event.type==pygame.KEYDOWN:
                        if event.key==pygame.K_o: self.state="TITLE"
                        elif event.key==pygame.K_f:
                            self.fullscreen=not self.fullscreen
                            fl=pygame.FULLSCREEN if self.fullscreen else 0
                            self.screen=pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT),fl)
                    for s in self.sliders: s.handle_event(event)
                elif self.state=="PLAYING":
                    if event.type==pygame.KEYDOWN:
                        if event.key in(pygame.K_SPACE,pygame.K_UP,pygame.K_w):
                            if self.player.jump(): self.sounds.play_jump()
                        elif event.key == pygame.K_x:
                            if self.player.attack():
                                self.sounds.play_blast()
                                bx=self.player.x+self.player.width//2+(25 if self.player.facing_right else -25)
                                by=self.player.y+self.player.height//2
                                self.particles.emit(bx,by,20,(255,220,100),(10,20),(3,7),size=4,dir=math.pi*2)
                                # Destroy obstacles
                                for sp in self.spikes:
                                    if sp.active and self.player.attack_hitbox.colliderect(sp.rect):
                                        sp.active=False
                                        self.particles.emit(sp.x+15,sp.y,10,GRAY_LIGHT,(15,25),(2,4))
                                        self.enemies_defeated += 1
                                for cr in self.crawlers:
                                    if cr.active and self.player.attack_hitbox.colliderect(cr.rect):
                                        cr.active=False
                                        self.particles.emit(cr.x+20,cr.y,10,GRAY_LIGHT,(15,25),(2,4))
                                        self.enemies_defeated += 1
                                for sh in self.shadows:
                                    if sh.rect.colliderect(self.player.attack_hitbox): sh.stun()
                                # Damage bosses
                                for boss in self.bosses:
                                    if boss.active and self.player.attack_hitbox.colliderect(boss.rect):
                                        if boss.take_damage():
                                            self.particles.emit(boss.x+30,boss.y,30,AMBER,(30,50),(5,10))
                                            if boss.drop_ember:
                                                self.embers.append(boss.drop_ember)
                                            self.enemies_defeated += 1
                                            # If final boss defeated, trigger win
                                            if boss == self.final_boss:
                                                self.state="WIN"
                                                self.sounds.stop_ambient(); self.sounds.stop_crackle()
                                                self.hsm.save(self.score)
                                        else:
                                            # just hit
                                            self.particles.emit(boss.x+30,boss.y,10,AMBER,(10,20),(3,6))
                                # Ignite braziers (guardian check)
                                for i, b in enumerate(self.braziers):
                                    if b.active and not b.lit and self.player.attack_hitbox.colliderect(pygame.Rect(b.x-20,b.y,40,40)):
                                        guardian_alive = False
                                        for boss in self.bosses:
                                            if boss.linked_brazier == i and boss.active:
                                                guardian_alive = True; break
                                        if not guardian_alive:
                                            b.ignite(); self.sounds.start_crackle()
                        elif event.key==pygame.K_p: self.state="PAUSED"
                elif self.state=="PAUSED":
                    if event.type==pygame.KEYDOWN:
                        if event.key==pygame.K_p: self.state="PLAYING"
                        elif event.key==pygame.K_q: self.state="TITLE"; self.sounds.stop_ambient(); self.sounds.stop_heartbeat(); self.sounds.stop_crackle()
                for s in self.sliders: s.handle_event(event)

            # ── Update ──
            if self.state=="PLAYING":
                # Atmospheric events
                if not self.flicker_active:
                    self.next_flicker-=1
                    if self.next_flicker<=0:
                        self.flicker_active=True; self.flicker_timer=80; self.next_flicker=random.randint(1200,3000)
                else:
                    self.flicker_timer-=1; self.lighting.flicker=0.5+0.5*abs(math.sin(pygame.time.get_ticks()*0.1))
                    if self.flicker_timer<=0: self.flicker_active=False; self.lighting.flicker=1.0
                if not self.surge_active:
                    self.next_surge-=1
                    if self.next_surge<=0: self.surge_active=True; self.surge_timer=150; self.next_surge=random.randint(1800,4000)
                else:
                    self.surge_timer-=1
                    if self.surge_timer<=0: self.surge_active=False

                # Final chase activation (still used for shadow, but boss appears later)
                if self.player.x > 7700 and not self.final_chase:
                    self.final_chase=True
                    self.giant_shadow = {"x": self.player.x+500, "size": 80, "speed": 1.5}
                    for em in self.embers: em.active=False
                    self.sounds.start_heartbeat()

                # Spawn final boss when player nears its position
                if not self.final_boss_spawned and self.player.x > FINAL_BOSS_SPAWN_X - 300:
                    for boss in self.bosses:
                        if boss.x == FINAL_BOSS_SPAWN_X and boss.active:
                            self.final_boss = boss
                            self.final_boss_spawned = True
                            self.hud.show_tutorial("A dark champion blocks your path!", "final_boss")

                self.player.update(keys, self.shadows, self.platforms, self.walls)
                self.camera.update(self.player.x)
                heavy_ash = self.flicker_active or self.surge_active
                self.particles.update(self.camera.x, heavy_ash)
                for cr in self.crawlers: cr.update()
                light_radius = int(LIGHT_RADIUS_MIN + (LIGHT_RADIUS_MAX - LIGHT_RADIUS_MIN) * (self.player.flame/FLAME_MAX))
                light_center = (self.player.x + self.player.width/2, self.player.y + self.player.height/2)
                for sh in self.shadows: sh.update(self.player, light_radius, light_center)
                for watcher in self.watchers: watcher.update(self.player)
                for boss in self.bosses: boss.update(self.player)
                for ghost in self.ghost_knights: ghost.update(self.player)
                self.companion.update(self.player, self.shadows + self.bosses)

                # Giant shadow behavior and void death (only if not already dying)
                if self.final_chase and self.giant_shadow and not self.death_triggered:
                    gs = self.giant_shadow
                    dx = self.player.x - gs["x"]
                    gs["x"] += math.copysign(gs["speed"], dx)
                    if abs(dx) < 60:
                        self.player.take_damage(40); self.sounds.play_hit()
                        self.particles.emit(self.player.x, self.player.y, 30, RED, (20,40), (3,6))
                        if self.player.flame <= 10:
                            self.death_triggered = True
                            self.state="DYING"; self.hud.start_death("void")
                            self.sounds.stop_ambient(); self.sounds.stop_heartbeat(); self.sounds.stop_crackle()
                            continue

                # Tutorial prompts
                # Wall-slide tutorial
                if any(self.player.rect.colliderect(w.rect) for w in self.walls):
                    self.hud.show_tutorial("Hold towards wall + Jump to wall-jump", "wall")
                # Memory fragment tutorial
                for mem in self.memories:
                    if mem.active and math.hypot(self.player.x - mem.x, self.player.y - mem.y) < 60:
                        self.hud.show_tutorial("Collect to uncover lore", "memory")
                        break
                # Brazier tutorial
                for b in self.braziers:
                    if not b.lit and math.hypot(self.player.x - b.x, self.player.y - b.y) < 80:
                        self.hud.show_tutorial("Defeat the guardian, then light with X", "brazier")
                        break

                # Memory collection
                for mem in self.memories:
                    if mem.active and self.player.rect.colliderect(mem.rect):
                        mem.active = False
                        self.hud.show_narrative(mem.lore)
                        self.lore_fragments += 1
                # Boss contact
                for boss in self.bosses:
                    if boss.active and self.player.rect.colliderect(boss.rect):
                        self.player.take_damage(10)
                # Ember collection
                for em in self.embers:
                    if em.active and self.player.rect.colliderect(em.rect):
                        if em.special:
                            for boss in self.bosses:
                                if boss.linked_brazier is not None and boss.linked_brazier < len(self.braziers):
                                    self.braziers[boss.linked_brazier].ignite()
                                    self.sounds.start_crackle()
                            em.active = False
                            continue
                        em.active=False
                        if em.cursed:
                            self.player.collect_ember(CURSED_EMBER_RESTORE)
                            if self.hud.first_cursed:
                                self.hud.show_narrative("A Keeper's corrupted flame... it still hungers.")
                                self.hud.first_cursed = False
                            nx = self.player.x + random.choice([-200,200])
                            self.shadows.append(ShadowCreature(nx, GROUND_Y-40))
                        else:
                            self.player.collect_ember()
                        self.sounds.play_pickup()
                        self.particles.emit(em.x,em.y,12,AMBER,(20,40),(2,5))
                        self.embers_collected += 1

                # Spike/crawler/shadow collisions
                for sp in self.spikes:
                    if sp.active and self.player.rect.colliderect(sp.rect): self.player.take_damage(20); self.sounds.play_hit()
                for cr in self.crawlers:
                    if cr.active and self.player.rect.colliderect(cr.rect): self.player.take_damage(20); self.sounds.play_hit()
                for sh in self.shadows:
                    if sh.awake and sh.stun_timer==0 and self.player.rect.colliderect(sh.rect): self.player.take_damage(30); self.sounds.play_hit()

                # Brazier safety & buff
                self.player.near_brazier = False
                buff_active = False
                for b in self.braziers:
                    if b.active and b.lit and math.hypot(self.player.x+self.player.width/2-b.x, self.player.y+self.player.height/2-b.y) < b.radius:
                        self.player.near_brazier = True
                        buff_active = True
                        break
                self.player.apply_brazier_buff(buff_active)
                if buff_active:
                    self.player.flame = min(FLAME_MAX, self.player.flame + 0.03)
                    self.player.attack_cooldown_timer = max(0, self.player.attack_cooldown_timer * 0.5)
                else:
                    self.player.attack_cooldown_timer = self.player.attack_cooldown_timer

                self.score = self.player.x/10
                self.hud.update_narrative()
                # Normal death (flame out)
                if self.player.flame<=0 and self.state != "DYING" and not self.death_triggered:
                    self.death_triggered = True
                    self.state="DYING"; self.hud.start_death("fade")
                    self.sounds.stop_ambient(); self.sounds.stop_heartbeat(); self.sounds.stop_crackle()
                # Win condition already handled in boss defeat

                # Audio states
                if self.player.near_brazier:
                    self.sounds.stop_heartbeat(); self.sounds.set_ambient_low(True); self.sounds.start_crackle()
                else:
                    self.sounds.stop_crackle(); self.sounds.set_ambient_low(False)
                    if self.player.flame<30 or self.final_chase: self.sounds.start_heartbeat()
                    else: self.sounds.stop_heartbeat()

            elif self.state=="DYING":
                self.hud.death_timer-=1
                if self.hud.death_timer<=0:
                    self.state="DEAD"; self.hsm.save(self.score)
                self.particles.update(self.camera.x)
            elif self.state=="OPTIONS":
                self.sounds.set_master(self.sliders[0].value); self.sounds.set_sfx(self.sliders[1].value); self.sounds.set_ambient(self.sliders[2].value)

            # ── Draw ──
            self.screen.fill(BG_COLOR)
            if self.state=="TITLE": self.hud.draw_title(self.screen,self.hsm.hs)
            elif self.state in["PLAYING","DYING","WIN"]:
                cam=self.camera.x
                for i in range(0,WORLD_WIDTH,250):
                    bx=(i-cam*0.4)%(SCREEN_WIDTH+200)-100
                    pygame.draw.rect(self.screen,(20,20,25),(bx,GROUND_Y-160,50,160))
                pygame.draw.rect(self.screen,(20,20,20),(0,GROUND_Y,SCREEN_WIDTH,SCREEN_HEIGHT-GROUND_Y))
                for w in self.walls: w.draw(self.screen,cam)
                for p in self.platforms: p.draw(self.screen,cam)
                gsx=self.goal_x-cam
                if -100<gsx<SCREEN_WIDTH+100:
                    pygame.draw.polygon(self.screen,GRAY_MED,[(gsx,GROUND_Y),(gsx+20,GROUND_Y-40),(gsx+40,GROUND_Y)])
                    pygame.draw.circle(self.screen,ORANGE,(int(gsx+20),int(GROUND_Y-45)),15+random.randint(-3,3))
                for b in self.braziers: b.draw(self.screen,cam)
                for mem in self.memories: mem.draw(self.screen,cam)
                for em in self.embers: em.draw(self.screen,cam)
                for sp in self.spikes: sp.draw(self.screen,cam)
                for cr in self.crawlers: cr.draw(self.screen,cam)
                for sh in self.shadows: sh.draw(self.screen,cam)
                for watcher in self.watchers: watcher.draw(self.screen,cam)
                for boss in self.bosses:
                    if boss.active: boss.draw(self.screen,cam)
                for ghost in self.ghost_knights: ghost.draw(self.screen,cam)
                self.companion.draw(self.screen,cam)
                self.player.draw(self.screen,cam)
                lr=int(LIGHT_RADIUS_MIN+(LIGHT_RADIUS_MAX-LIGHT_RADIUS_MIN)*(self.player.flame/FLAME_MAX))
                lc=(self.player.x-cam+self.player.width//2,self.player.y-10)
                self.particles.draw(self.screen,cam,lc,lr)
                self.lighting.draw(self.screen,self.player,cam,255 if self.surge_active else None)
                self.hud.draw_flame_bar(self.screen,self.player.flame,self.player.brazier_buff)
                self.hud.draw_score(self.screen,self.score)
                self.hud.draw_narrative(self.screen)
                if self.state=="DYING":
                    if self.hud.death_type == "void":
                        self.hud.draw_gameover(self.screen,self.score,self.hsm.hs,1.0,"void")
                    else:
                        prog=1-(self.hud.death_timer/self.hud.death_dur)
                        self.hud.draw_gameover(self.screen,self.score,self.hsm.hs,prog,"fade")
            elif self.state=="DEAD":
                stats = {
                    "Embers collected": self.embers_collected,
                    "Enemies defeated": self.enemies_defeated,
                    "Lore fragments": self.lore_fragments
                }
                if self.hud.death_type == "void":
                    self.hud.draw_gameover(self.screen,self.score,self.hsm.hs,1.0,"void",stats)
                else:
                    self.hud.draw_gameover(self.screen,self.score,self.hsm.hs,1.0,"fade",stats)
            elif self.state=="WIN":
                stats = {
                    "Embers collected": self.embers_collected,
                    "Enemies defeated": self.enemies_defeated,
                    "Lore fragments": self.lore_fragments
                }
                self.hud.draw_win(self.screen, self.score, self.hsm.hs, stats)
            elif self.state=="PAUSED": self.hud.draw_pause(self.screen)
            elif self.state=="OPTIONS": self.hud.draw_options(self.screen,self.sliders)
            pygame.display.flip(); self.clock.tick(FPS)
        pygame.quit(); sys.exit()