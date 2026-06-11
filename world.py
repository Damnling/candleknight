# world.py
import random
from entities import *
from constants import *

def generate_world():
    shadows, embers, spikes, crawlers = [], [], [], []
    platforms = []
    braziers = []
    walls = []
    memories = []
    watchers = []
    bosses = []
    ghost_knights = []

    platforms.append(LightPlatform(500, 280, 100, 15, min_flame=20))
    platforms.append(LightPlatform(700, 240, 120, 15, min_flame=30))
    platforms.append(LightPlatform(2500, 260, 80, 15, min_flame=40))
    platforms.append(LightPlatform(2600, 200, 100, 15, min_flame=50))
    for x in range(5000, 6500, 300):
        if random.random() < 0.6:
            y = random.randint(180, 280)
            platforms.append(LightPlatform(x, y, 60, 15, min_flame=random.randint(30, 70)))

    walls.append(Wall(1500, GROUND_Y-120, 20, 120))
    walls.append(Wall(3200, GROUND_Y-100, 20, 100))
    walls.append(Wall(4500, GROUND_Y-140, 20, 140))
    walls.append(Wall(5800, GROUND_Y-110, 20, 110))

    brazier_positions = [1200, 3000, 4800, 6600, 7200]
    for i, pos in enumerate(brazier_positions):
        b = Brazier(pos)
        if pos == 3000 or pos == 6600:
            boss = BossShadow(pos, linked_brazier_index=len(braziers))
            bosses.append(boss)
        braziers.append(b)

    # Final boss at 7500
    final_boss = BossShadow(FINAL_BOSS_SPAWN_X, linked_brazier_index=-1)  # not linked to a brazier
    final_boss.health = FINAL_BOSS_HEALTH
    bosses.append(final_boss)

    memories.append(MemoryFragment(400, GROUND_Y-80, "I am the last Flame Keeper..."))
    memories.append(MemoryFragment(1800, GROUND_Y-100, "The Pale Void consumed them all."))
    memories.append(MemoryFragment(3500, GROUND_Y-70, "The sacred fire must never die."))
    memories.append(MemoryFragment(5500, GROUND_Y-90, "We were once many..."))
    memories.append(MemoryFragment(7000, GROUND_Y-80, "Hope waits at the Great Bonfire."))

    for x in [1000, 2200, 4000, 5700]:
        watchers.append(Watcher(x, GROUND_Y-100))

    ghost_knights.append(GhostKnight(2000, GROUND_Y-60))
    ghost_knights.append(GhostKnight(5000, GROUND_Y-70))
    ghost_knights.append(GhostKnight(6800, GROUND_Y-55))

    # Embers: increase early density, place strategic embers on platforms
    for i in range(10):  # more early embers
        embers.append(Ember(600 + i*60, GROUND_Y - 80))
    embers.append(Ember(2580, 190, cursed=False))  # on platform
    embers.append(Ember(2600, 190, cursed=True))
    embers.append(Ember(6200, GROUND_Y - 100, cursed=True))
    # Add embers on some mid/late platforms
    for x in range(5000, 6500, 300):
        if random.random() < 0.3:
            embers.append(Ember(x, GROUND_Y - random.randint(100, 130)))
    # Scattered embers (slightly increased frequency)
    for x in range(800, WORLD_WIDTH-500, 80):
        if random.random() < 0.18:   # slightly more frequent
            embers.append(Ember(x, GROUND_Y - random.randint(40, 120)))

    # Enemies: reduce early shadow density, increase later
    for x in range(1000, 3000, 500):
        if random.random() < 0.4: shadows.append(ShadowCreature(x, GROUND_Y-40))
    for x in range(3000, 6000, 400):
        if random.random() < 0.6: shadows.append(ShadowCreature(x, GROUND_Y-40))
    for x in range(6000, WORLD_WIDTH-800, 300):
        if random.random() < 0.7: shadows.append(ShadowCreature(x, GROUND_Y-40))
    for x in range(500, WORLD_WIDTH-600, 200):
        if random.random() < 0.3: spikes.append(GroundSpike(x))
        elif random.random() < 0.2: crawlers.append(Crawler(x))

    return shadows, embers, spikes, crawlers, platforms, braziers, memories, watchers, bosses, walls, ghost_knights