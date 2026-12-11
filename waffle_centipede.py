"""GERALD AND THE LAST WAFFLE - WASD/arrows move, guns auto-fire."""
import math
import random
from functools import lru_cache

import pygame

W, H = 1000, 700
V = pygame.math.Vector2
WHITE, GOLD, CYAN = (245, 245, 255), (255, 205, 70), (70, 225, 255)
PINK, GREEN, VIOLET = (255, 80, 160), (90, 235, 130), (170, 110, 255)
# gun: colour, cooldown, bullets, spread, speed, damage, pierce
GUNS = {"pea": (GREEN, 0.45, 1, 0, 620, 1.0, 1),
        "shotgun": (GOLD, 0.9, 5, 12, 520, 0.8, 1),
        "sniper": (CYAN, 1.3, 1, 0, 1200, 5.0, 4)}
SHOP = [("Pea leg", 15, "pea"), ("Shotgun leg", 30, "shotgun"),
        ("Sniper leg", 40, "sniper"), ("Soup (+2 HP)", 12, "heal")]
UPGRADES = {"damage": "Spicy bullets: +30% damage", "rate": "Espresso: shoot 20% faster",
            "speed": "Tiny sneakers: move faster", "hp": "Extra crunchy: +2 max HP",
            "greed": "Sofa coins: +1 coin per kill"}
NAMES = {"pix": ("Sir Pixel (retro)", GREEN), "yuki": ("Yuki-senpai (anime)", PINK),
         "bob": ("B0B (3D)", CYAN), "fluff": ("Fluffernaut (furry)", GOLD)}
STORY = [
    [("pix", "GERALD! THE LAST WAFFLE HAS BEEN STOLEN. I saw it with all 4 of my pixels."),
     ("pix", "The Toaster King took it. Here, tape some guns to your legs. It is legal. Probably.")],
    [("yuki", "G-Gerald-kun... it's not like I wanted to help you or anything!"),
     ("yuki", "*dramatic wind* *there are no windows in here*")],
    [("bob", "Hello. I was rendered for 900 hours and they forgot my legs."),
     ("bob", "You have 100. Can I have one? ...No? Okay. Cool. Very cool.")],
    [("fluff", "AWOOO! I smell syrup! Also I have not blinked since Tuesday."),
     ("fluff", "I joined your party. You did not get a vote. *aggressive tail wag*")],
    [("yuki", "The castle is close. If we survive, I will tell you something..."),
     ("pix", "NEVER SAY THAT. THAT IS HOW SIDE CHARACTERS GET DELETED.")],
    [("bob", "That is him. The Toaster King. His polygon count is enormous."),
     ("fluff", "I will bite the toaster. This is a good plan with no problems.")],
    [("pix", "The King is toast! We got the waffle back!"),
     ("bob", "Analysis: it is still frozen. We needed the toaster."),
     ("fluff", "...awoo."), ("yuki", "B-baka. THE END.")],
]


@lru_cache(maxsize=128)
def glow(radius, color):
    surf = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -2):
        k = (1 - r / radius) ** 1.5
        pygame.draw.circle(surf, tuple(int(c * k) for c in color), (radius, radius), r)
    return surf


def ball(s, pos, r, color):
    s.blit(glow(r * 2, color), (pos[0] - r * 2, pos[1] - r * 2), special_flags=pygame.BLEND_RGB_ADD)
    for i in range(4):
        k = 0.45 + i * 0.18
        shade = tuple(min(255, int(c * k)) for c in color)
        pygame.draw.circle(s, shade, (pos[0] - i * r / 10, pos[1] - i * r / 10), r * (1 - i * 0.2))


def portrait(s, who, x, y):
    color = NAMES[who][1]
    if who == "pix":
        art = ["..XXXX..", ".XXXXXX.", "XX.XX.XX", "XXXXXXXX", "X......X", "XXXXXXXX", ".X.XX.X.", "XX....XX"]
        for row, line in enumerate(art):
            for col, c in enumerate(line):
                if c == "X":
                    pygame.draw.rect(s, color, (x - 64 + col * 16, y - 64 + row * 16, 16, 16))
    elif who == "yuki":
        pygame.draw.polygon(s, color, [(x - 85, y + 40), (x - 70, y - 60), (x - 30, y - 40), (x, y - 95),
                                       (x + 30, y - 40), (x + 75, y - 65), (x + 85, y + 40)])
        pygame.draw.circle(s, (255, 220, 200), (x, y + 5), 55)
        for dx in (-22, 22):
            pygame.draw.ellipse(s, (40, 30, 90), (x + dx - 14, y - 22, 28, 40))
            pygame.draw.circle(s, WHITE, (x + dx - 4, y - 12), 7)
            pygame.draw.ellipse(s, PINK, (x + dx * 1.5 - 12, y + 22, 24, 9))
        pygame.draw.arc(s, (150, 50, 80), (x - 10, y + 20, 20, 16), math.pi, math.tau, 3)
    elif who == "bob":
        ball(s, (x, y), 65, color)
        for dx in (-22, 22):
            ball(s, (x + dx, y - 10), 14, WHITE)
            pygame.draw.circle(s, (0, 0, 0), (x + dx, y - 10), 6)
    else:
        for dx in (-45, 45):
            pygame.draw.polygon(s, color, [(x + dx - 28, y - 20), (x + dx * 1.4, y - 100), (x + dx + 25, y - 30)])
        for a in range(0, 360, 24):
            pygame.draw.circle(s, color, V(x, y) + V(48, 0).rotate(a), 20)
        pygame.draw.circle(s, color, (x, y), 55)
        for dx, r in ((-22, 17), (22, 11)):
            pygame.draw.circle(s, WHITE, (x + dx, y - 12), r)
            pygame.draw.circle(s, (0, 0, 0), (x + dx, y - 12), 5)
        pygame.draw.ellipse(s, (60, 30, 30), (x - 12, y + 8, 24, 16))
        pygame.draw.ellipse(s, PINK, (x - 9, y + 30, 18, 30))


def text(s, msg, pos, font, color=WHITE, width=900):
    x, y = pos
    line = ""
    for word in msg.split():
        if font.size(line + word)[0] > width:
            s.blit(font.render(line, True, color), (x, y))
            line, y = "", y + font.get_linesize()
        line += word + " "
    s.blit(font.render(line, True, color), (x, y))


class Game:
    def __init__(self):
        self.pos = V(W / 2, H / 2)
        self.trail = [V(self.pos)] * 400
        self.legs = [["pea", 0.0], ["pea", 0.2]]
        self.hp = self.max_hp = 8
        self.coins = self.xp = self.safe = 0
        self.level, self.wave, self.greed = 1, 0, 0
        self.damage = self.rate = 1.0
        self.speed = 270
        self.enemies, self.shots, self.sparks, self.choices = [], [], [], []
        self.to_spawn, self.spawn_cd = 0, 0.0
        self.state, self.line = "talk", 0

    def leg_pos(self, i):
        return self.trail[min((i + 1) * 6, len(self.trail) - 1)]

    def enemy(self, boss=False):
        pos = V(random.choice((-40, W + 40)), random.uniform(0, H))
        if boss:
            hp, r, speed, color = 250, 60, 60, (230, 230, 240)
        else:
            hp, r, speed, color = random.choice([(2, 15, 85, PINK), (1, 11, 140, VIOLET),
                                                 (6, 23, 55, (255, 120, 60))][:min(3, self.wave + 1)])
            hp *= 1 + self.wave * 0.25
        self.enemies.append({"pos": pos, "hp": hp, "r": r, "speed": speed, "color": color, "boss": boss})

    def start_wave(self):
        self.state, self.to_spawn, self.spawn_cd = "fight", 12 + self.wave * 7, 0.5
        self.enemies, self.shots = [], []
        if self.wave == 5:
            self.enemy(boss=True)

    def burst(self, pos, color, n):
        for _ in range(n):
            self.sparks.append([V(pos), V(random.uniform(40, 300), 0).rotate(random.uniform(0, 360)),
                                random.uniform(0.2, 0.7), color])

    def key(self, k):
        number = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3}.get(k)
        if self.state == "talk" and k == pygame.K_SPACE:
            self.line += 1
            if self.line >= len(STORY[self.wave]):
                if self.wave == 6:
                    self.state = "win"
                else:
                    self.start_wave()
        elif self.state == "level" and number is not None and number < len(self.choices):
            pick = self.choices[number]
            if pick == "damage":
                self.damage *= 1.3
            elif pick == "rate":
                self.rate *= 1.2
            elif pick == "speed":
                self.speed += 40
            elif pick == "hp":
                self.max_hp += 2
                self.hp += 2
            else:
                self.greed += 1
            self.state = "fight"
        elif self.state == "shop":
            if number is not None:
                name, price, item = SHOP[number]
                full = self.hp >= self.max_hp if item == "heal" else len(self.legs) >= 14
                if self.coins >= price and not full:
                    self.coins -= price
                    if item == "heal":
                        self.hp = min(self.max_hp, self.hp + 2)
                    else:
                        self.legs.append([item, 0.0])
            elif k == pygame.K_SPACE:
                self.state, self.line = "talk", 0

    def update(self, dt, keys):
        if self.state != "fight":
            return
        move = V((keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
                 (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]))
        if move:
            self.pos += move.normalize() * self.speed * dt
            self.pos.x = max(15, min(W - 15, self.pos.x))
            self.pos.y = max(15, min(H - 15, self.pos.y))
            if self.pos.distance_to(self.trail[0]) >= 4:
                self.trail = [V(self.pos)] + self.trail[:-1]
        self.safe -= dt
        self.spawn_cd -= dt
        if self.to_spawn and self.spawn_cd <= 0:
            self.enemy()
            self.to_spawn -= 1
            self.spawn_cd = max(0.25, 0.8 - self.wave * 0.1)
        for i, leg in enumerate(self.legs):
            leg[1] -= dt * self.rate
            color, cooldown, count, spread, speed, damage, pierce = GUNS[leg[0]]
            if leg[1] <= 0 and self.enemies:
                start = self.leg_pos(i)
                target = min(self.enemies, key=lambda e: e["pos"].distance_squared_to(start))
                aim = target["pos"] - start
                if aim:
                    for n in range(count):
                        vel = aim.normalize().rotate((n - count // 2) * spread) * speed
                        self.shots.append({"pos": V(start), "vel": vel, "color": color,
                                           "dmg": damage * self.damage, "pierce": pierce, "hit": []})
                    leg[1] = cooldown
        for shot in self.shots[:]:
            shot["pos"] += shot["vel"] * dt
            for e in self.enemies[:]:
                if e not in shot["hit"] and shot["pos"].distance_to(e["pos"]) < e["r"] + 5:
                    shot["hit"].append(e)
                    shot["pierce"] -= 1
                    e["hp"] -= shot["dmg"]
                    self.burst(shot["pos"], shot["color"], 3)
                    if e["hp"] <= 0:
                        self.enemies.remove(e)
                        self.burst(e["pos"], e["color"], 60 if e["boss"] else 18)
                        self.coins += 2 + self.greed
                        self.xp += 1
                    if shot["pierce"] <= 0:
                        break
            x, y = shot["pos"]
            if shot["pierce"] <= 0 or not (0 <= x <= W and 0 <= y <= H):
                self.shots.remove(shot)
        body = [self.pos] + [self.leg_pos(i) for i in range(len(self.legs))]
        for e in self.enemies[:]:
            aim = self.pos - e["pos"]
            if aim:
                e["pos"] += aim.normalize() * e["speed"] * dt
            if self.safe <= 0 and any(p.distance_to(e["pos"]) < e["r"] + 10 for p in body):
                self.hp -= 1
                self.safe = 1.0
                self.burst(e["pos"], WHITE, 20)
                if not e["boss"]:
                    self.enemies.remove(e)
        if self.hp <= 0:
            self.state = "over"
        elif self.xp >= 5 + self.level * 4:
            self.xp, self.level = 0, self.level + 1
            self.choices = random.sample(list(UPGRADES), 3)
            self.state = "level"
        elif not self.to_spawn and not self.enemies:
            self.wave += 1
            self.coins += 10
            self.sparks = []
            if self.wave == 6:
                self.state, self.line = "talk", 0
            else:
                self.state = "shop"

    def draw(self, s, font, big, dt):
        s.fill((14, 10, 30))
        for x in range(0, W, 50):
            pygame.draw.line(s, (32, 24, 60), (x, 0), (x, H))
        for y in range(0, H, 50):
            pygame.draw.line(s, (32, 24, 60), (0, y), (W, y))
        for p in self.sparks:
            p[0] += p[1] * dt
            p[2] -= dt
            pygame.draw.line(s, p[3], p[0], p[0] - p[1] * 0.04, 3)
        self.sparks = [p for p in self.sparks if p[2] > 0]
        for i in range(len(self.legs) - 1, -1, -1):
            p = self.leg_pos(i)
            for side in (-18, 18):
                pygame.draw.line(s, (200, 150, 100), p, p + V(side, math.sin(pygame.time.get_ticks() / 90 + i) * 9), 4)
            ball(s, p, 13, GUNS[self.legs[i][0]][0])
        ball(s, self.pos, 18, WHITE if self.safe > 0 else (255, 150, 90))
        for dx in (-7, 7):
            pygame.draw.circle(s, (0, 0, 0), self.pos + V(dx, -4), 4)
        for shot in self.shots:
            pygame.draw.line(s, shot["color"], shot["pos"], shot["pos"] - shot["vel"] * 0.02, 4)
        for e in self.enemies:
            ball(s, e["pos"], e["r"], e["color"])
            for dx in (-0.35, 0.35):
                eye = e["pos"] + V(dx * e["r"], -3)
                pygame.draw.circle(s, (20, 0, 0), eye, max(2, e["r"] // 6))
            if e["boss"]:
                pygame.draw.rect(s, PINK, (250, 670, max(0, e["hp"]) * 2, 14))
                text(s, "THE TOASTER KING", (400, 640), font)
        text(s, f"HP {self.hp}/{self.max_hp}   Coins {self.coins}   Level {self.level}   Wave {min(self.wave + 1, 6)}/6",
             (20, 15), font, GOLD)
        if self.state == "talk":
            who, line = STORY[self.wave][self.line]
            portrait(s, who, 160, 360)
            pygame.draw.rect(s, (25, 20, 50), (40, 470, 920, 190), border_radius=16)
            pygame.draw.rect(s, NAMES[who][1], (40, 470, 920, 190), 3, border_radius=16)
            text(s, NAMES[who][0], (70, 490), font, NAMES[who][1])
            text(s, line, (70, 535), font, width=860)
            text(s, "SPACE to continue", (740, 625), font, GOLD)
        elif self.state in ("level", "shop"):
            pygame.draw.rect(s, (25, 20, 50), (200, 170, 600, 370), border_radius=16)
            if self.state == "level":
                title, rows = "LEVEL UP!", [UPGRADES[c] for c in self.choices]
            else:
                title = "LEG SHOP"
                rows = [f"{name} - {price} coins" for name, price, _ in SHOP] + ["SPACE = next wave"]
            text(s, title, (240, 195), big, GOLD)
            for i, row in enumerate(rows):
                label = row if row.startswith("SPACE") else f"[{i + 1}]  {row}"
                text(s, label, (240, 280 + i * 48), font)
        elif self.state in ("over", "win"):
            text(s, "GERALD GOT TOASTED" if self.state == "over" else "WAFFLE SAVED!", (220, 290), big, PINK)
            text(s, "Press R to play again", (370, 380), font)


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Gerald and the Last Waffle")
    font, big = pygame.font.Font(None, 34), pygame.font.Font(None, 72)
    clock, game, running = pygame.time.Clock(), Game(), True
    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and game.state in ("over", "win"):
                    game = Game()
                else:
                    game.key(event.key)
        game.update(dt, pygame.key.get_pressed())
        game.draw(screen, font, big, dt)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
