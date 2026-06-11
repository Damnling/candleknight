# audio.py
import math
import struct
import random
import pygame
from constants import *

# ──────────────── Sound Generation Utilities ────────────────

def generate_sine_sound(freq, dur_ms, vol=0.5):
    num = int(44100 * dur_ms / 1000)
    samples = [int(32767 * vol * math.sin(2 * math.pi * freq * i / 44100)) for i in range(num)]
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_noise_sound(dur_ms, vol=0.3):
    num = int(44100 * dur_ms / 1000)
    samples = [int(32767 * vol * (random.random()*2 - 1)) for _ in range(num)]
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_heartbeat_sound():
    dur = 0.2; freq = 60
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        env = max(0, 1 - t * 10)
        samples.append(int(32767 * 0.7 * env * math.sin(2 * math.pi * freq * t)))
    silence = [0] * int(44100 * 0.2)
    samples.extend(silence)
    total = samples + [0]*int(44100*0.1) + samples
    return pygame.mixer.Sound(buffer=struct.pack(f'<{len(total)}h', *total))

def generate_ambient_loop():
    dur = 2.0
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        low = math.sin(2 * math.pi * 40 * t + math.sin(2 * math.pi * 5 * t) * 0.5)
        noise = (random.random() * 0.2 - 0.1)
        samples.append(int(32767 * 0.15 * (low + noise)))
    sound = pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))
    sound.set_volume(0.3)
    return sound

def generate_blast_sound():
    dur = 0.15; f1, f2 = 800, 200
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        freq = f1 + (f2 - f1) * (t / dur)
        env = 1 - t / dur
        samples.append(int(32767 * 0.6 * env * math.sin(2 * math.pi * freq * t)))
    for i in range(num//2):
        samples.append(int(32767 * 0.3 * (1 - i/(num//2)) * (random.random()*2-1)))
    return pygame.mixer.Sound(buffer=struct.pack(f'<{len(samples)}h', *samples))

def generate_crackle_loop():
    dur = 1.0; num = int(44100 * dur)
    samples = [0] * num
    for i in range(num):
        noise = (random.random() * 0.15 - 0.075)
        if i > 0:
            noise = 0.8 * noise + 0.2 * (samples[i-1] / 32767)
        samples[i] = int(32767 * noise * 0.3)
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_dash_sound():
    return generate_sine_sound(1200, 80, 0.4)

def generate_whisper_sound():
    dur = 1.5
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        noise = random.random() * 0.3 - 0.15
        freq = 200 + 100 * math.sin(2 * math.pi * 0.7 * t)
        sample = noise * 0.5 * math.sin(2 * math.pi * freq * t)
        env = 0.3 + 0.2 * math.sin(2 * math.pi * 0.2 * t)
        samples.append(int(32767 * 0.25 * env * sample))
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_wind_gust_sound():
    dur = 1.2
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        noise = random.random() * 0.4 - 0.2
        freq = 80 + 40 * math.sin(2 * math.pi * 1.5 * t)
        sample = noise * math.sin(2 * math.pi * freq * t)
        env = math.exp(-3 * t) * (1 - math.exp(-10 * t))
        samples.append(int(32767 * 0.35 * env * sample))
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_boss_rumble_sound():
    dur = 2.0
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        low = math.sin(2 * math.pi * 35 * t) * 0.6
        pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 2.5 * t)
        sample = low * pulse
        env = min(1.0, t * 2) * max(0, 1 - t/1.8)
        samples.append(int(32767 * 0.4 * env * sample))
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_bonfire_sound():
    dur = 1.0
    num = int(44100 * dur)
    samples = []
    for i in range(num):
        t = i / 44100
        freq = 300 + 600 * t
        env = math.sin(math.pi * t) ** 0.5
        sample = env * math.sin(2 * math.pi * freq * t) * 0.5
        samples.append(int(32767 * sample))
    return pygame.mixer.Sound(buffer=struct.pack(f'<{num}h', *samples))

def generate_background_music():
    duration = 30.0
    sample_rate = 44100
    num_samples = int(sample_rate * duration)
    samples = []

    for i in range(num_samples):
        t = i / sample_rate
        freq = 40 + 8 * math.sin(2 * math.pi * 0.05 * t) + 3 * math.sin(2 * math.pi * 0.12 * t)
        bass = math.sin(2 * math.pi * freq * t) * 0.3

        mid_freq = 200 + 10 * math.sin(2 * math.pi * 0.03 * t)
        pad = math.sin(2 * math.pi * mid_freq * t) * 0.1
        pad += math.sin(2 * math.pi * (mid_freq + 2) * t) * 0.1

        chime = 0.0
        if random.random() < 0.001:
            chime_freq = random.choice([800, 1000, 1200])
            chime = math.sin(2 * math.pi * chime_freq * t) * 0.15 * max(0, math.sin(2 * math.pi * 2 * t))

        noise = random.random() * 0.05 - 0.025

        sample = bass + pad + chime + noise
        samples.append(int(32767 * 0.7 * sample))

    sound = pygame.mixer.Sound(buffer=struct.pack(f'<{num_samples}h', *samples))
    sound.set_volume(0.5)
    return sound

# ──────────────── Sound Manager ────────────────

class SoundManager:
    def __init__(self):
        self.master_vol = 0.8
        self.sfx_vol = 0.7
        self.amb_vol = 0.6
        self.hb_vol = 0.8
        self.crackle_vol = 0.4
        self.music_vol = 1

        self.jump = generate_sine_sound(440, 100, 0.5)
        self.pickup = generate_sine_sound(880, 80, 0.5)
        self.hit = generate_noise_sound(150, 0.6)
        self.heartbeat = generate_heartbeat_sound()
        self.blast = generate_blast_sound()
        self.dash = generate_dash_sound()
        self.whisper = generate_whisper_sound()
        self.wind_gust = generate_wind_gust_sound()
        self.boss_rumble = generate_boss_rumble_sound()
        self.bonfire_sound = generate_bonfire_sound()

        self.ambient = generate_ambient_loop()
        self.crackle = generate_crackle_loop()
        self.background_music = generate_background_music()

        self.hb_chan = None
        self.amb_chan = None
        self.crackle_chan = None
        self.music_chan = None

        self._apply_vol()

    def _apply_vol(self):
        if self.amb_chan: self.amb_chan.set_volume(self.amb_vol * self.master_vol)
        if self.hb_chan: self.hb_chan.set_volume(self.hb_vol * self.master_vol)
        if self.crackle_chan: self.crackle_chan.set_volume(self.crackle_vol * self.master_vol)
        if self.music_chan: self.music_chan.set_volume(self.music_vol * self.master_vol)

    def set_master(self, v):
        self.master_vol = v
        self._apply_vol()
    def set_sfx(self, v): self.sfx_vol = v
    def set_ambient(self, v):
        self.amb_vol = v
        self._apply_vol()
    def set_heartbeat(self, v):
        self.hb_vol = v
        self._apply_vol()
    def set_music_vol(self, v):
        self.music_vol = v
        self._apply_vol()

    def start_ambient(self):
        self.amb_chan = self.ambient.play(-1)
        self._apply_vol()
    def stop_ambient(self):
        if self.amb_chan:
            self.amb_chan.stop()
            self.amb_chan = None

    def start_heartbeat(self):
        if not self.hb_chan or not self.hb_chan.get_busy():
            self.hb_chan = self.heartbeat.play(-1)
            self._apply_vol()
    def stop_heartbeat(self):
        if self.hb_chan:
            self.hb_chan.stop()
            self.hb_chan = None

    def start_crackle(self):
        if not self.crackle_chan or not self.crackle_chan.get_busy():
            self.crackle_chan = self.crackle.play(-1)
            self._apply_vol()
    def stop_crackle(self):
        if self.crackle_chan:
            self.crackle_chan.stop()
            self.crackle_chan = None

    def start_music(self):
        if not self.music_chan or not self.music_chan.get_busy():
            self.music_chan = self.background_music.play(-1)
            self._apply_vol()
    def stop_music(self):
        if self.music_chan:
            self.music_chan.stop()
            self.music_chan = None

    def play_jump(self):
        self.jump.set_volume(self.sfx_vol * self.master_vol)
        self.jump.play()
    def play_pickup(self):
        self.pickup.set_volume(self.sfx_vol * self.master_vol)
        self.pickup.play()
    def play_hit(self):
        self.hit.set_volume(self.sfx_vol * self.master_vol)
        self.hit.play()
    def play_blast(self):
        self.blast.set_volume(self.sfx_vol * self.master_vol)
        self.blast.play()
    def play_dash(self):
        self.dash.set_volume(self.sfx_vol * self.master_vol)
        self.dash.play()
    def play_whisper(self):
        self.whisper.set_volume(self.sfx_vol * self.master_vol)
        self.whisper.play()
    def play_wind_gust(self):
        self.wind_gust.set_volume(self.sfx_vol * self.master_vol)
        self.wind_gust.play()
    def play_boss_rumble(self):
        self.boss_rumble.set_volume(self.sfx_vol * self.master_vol)
        self.boss_rumble.play()
    def play_bonfire(self):
        self.bonfire_sound.set_volume(self.sfx_vol * self.master_vol)
        self.bonfire_sound.play()

    def set_ambient_low(self, low):
        vol = (0.2 if low else self.amb_vol) * self.master_vol
        if self.amb_chan: self.amb_chan.set_volume(vol)