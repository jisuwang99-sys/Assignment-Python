"""Panda Snack: cut the ropes, feed the panda bamboo.  pip install pygame"""
import json
import math
import random
import pygame
from array import array

W, H, G = 480, 720, 0.35
SAVE = "panda_save.json"
INK = (70, 55, 70)
WHITE = (255, 255, 255)
PINK = (255, 150, 180)

# start position, rope anchors, solution events, frame the panda gets fed.
# Events: ("c", frame, rope) cut, ("b", frame) bubble here, ("p", frame) pop.
# The panda, stars and spikes are placed from this solution, so levels are beatable.
L = [
    ((240, 250), [(240, 110)], [('c', 1, 0)], 40),
    ((150, 260), [(240, 120)], [('c', 38, 0)], 68),
    ((330, 260), [(240, 120)], [('c', 38, 0)], 70),
    ((240, 300), [(120, 170), (360, 170)], [('c', 1, 0), ('c', 2, 1)], 36),
    ((240, 300), [(120, 170), (360, 170)], [('c', 1, 1), ('c', 35, 0)], 53),
    ((240, 300), [(120, 170), (360, 170)], [('c', 1, 0), ('c', 35, 1)], 53),
    ((130, 250), [(230, 110)], [('c', 75, 0)], 100),
    ((240, 420), [(240, 300)], [('c', 1, 0), ('b', 18), ('p', 90)], 121),
    ((150, 260), [(240, 140)], [('c', 38, 0), ('b', 58), ('p', 120)], 148),
    ((240, 260), [(130, 130), (350, 130), (240, 100)], [('c', 1, 2), ('c', 2, 1), ('c', 42, 0)], 57),
    ((240, 320), [(100, 200), (380, 200), (240, 130)], [('c', 1, 0), ('c', 2, 2), ('c', 32, 1)], 50),
    ((110, 270), [(220, 140), (100, 130)], [('c', 1, 1), ('c', 45, 0)], 76),
    ((370, 270), [(260, 140), (380, 130)], [('c', 1, 1), ('c', 45, 0)], 76),
    ((240, 320), [(120, 200), (360, 200)], [('c', 1, 0), ('c', 153, 1)], 192),
    ((330, 250), [(230, 120)], [('c', 40, 0), ('b', 62), ('p', 110)], 138),
    ((240, 420), [(130, 330), (350, 330)], [('c', 1, 0), ('c', 2, 1), ('b', 20), ('p', 95)], 125),
    ((120, 240), [(240, 130)], [('c', 110, 0)], 138),
    ((240, 300), [(130, 180), (350, 180)], [('c', 1, 1), ('c', 90, 0)], 118),
    ((150, 280), [(240, 160), (100, 140)], [('c', 1, 1), ('c', 40, 0), ('b', 60), ('p', 115)], 140),
    ((240, 300), [(110, 180), (370, 180), (240, 120)], [('c', 1, 2), ('c', 2, 0), ('c', 27, 1), ('b', 45), ('p', 101)], 119),
]


HATS = [(45, "crown"), (25, "flower"), (10, "bow")]  # stars needed
sounds = {}


def beep(name, *notes):
    """Play a tiny tune; stays silent if the computer has no audio."""
    try:
        if name not in sounds:
            rate, size, channels = pygame.mixer.get_init()
            if size != -16:
                return
            data = array("h")
            for freq in notes:
                n = rate // 12
                for i in range(n):
                    v = int(5000 * (1 - i / n) * math.sin(2 * math.pi * freq * i / rate))
                    data.extend([v] * channels)
            sounds[name] = pygame.mixer.Sound(buffer=data.tobytes())
        sounds[name].play()
    except (pygame.error, TypeError):
        pass


def draw_hat(s, x, y, hat, k=1.0):
    def pt(dx, dy):
        return (int(x + dx * k), int(y + dy * k))
    if hat == "bow":
        pygame.draw.polygon(s, PINK, [pt(0, -36), pt(-20, -48), pt(-20, -26)])
        pygame.draw.polygon(s, PINK, [pt(0, -36), pt(20, -48), pt(20, -26)])
        pygame.draw.circle(s, (230, 90, 140), pt(0, -36), int(6 * k))
    elif hat == "flower":
        for i in range(5):
            a = i * math.tau / 5
            pygame.draw.circle(s, PINK, pt(18 + math.cos(a) * 9, -34 + math.sin(a) * 9), int(7 * k))
        pygame.draw.circle(s, (255, 220, 90), pt(18, -34), int(6 * k))
    elif hat == "crown":
        pygame.draw.polygon(s, (255, 205, 60), [pt(-20, -32), pt(-22, -58), pt(-10, -45), pt(0, -62),
                                                pt(10, -45), pt(22, -58), pt(20, -32)])


LOOK = "panda_look.json"
# name: sky top, sky bottom, back hill, front hill, falling bits
THEMES = {
    "Sakura": ((190, 225, 255), (255, 235, 235), (185, 228, 170), (160, 215, 150), (255, 185, 210)),
    "Sunset": ((255, 170, 150), (255, 228, 180), (215, 170, 190), (190, 145, 175), (255, 140, 120)),
    "Twilight": ((150, 140, 215), (225, 200, 240), (135, 150, 200), (115, 130, 180), (255, 245, 150)),
    "Snow": ((180, 210, 240), (235, 245, 255), (240, 246, 255), (220, 232, 248), (255, 255, 255)),
}
GLASSES = [None, "round", "shades", "hearts"]
SCARVES = [None, "red", "blue", "mint"]


def draw_extras(s, x, y, glasses, scarf, k=1.0):
    def pt(dx, dy):
        return (int(x + dx * k), int(y + dy * k))
    if scarf:
        col = {"red": (230, 80, 100), "blue": (90, 150, 235), "mint": (100, 200, 170)}[scarf]
        pygame.draw.rect(s, col, (*pt(-30, 28), int(60 * k), int(12 * k)), border_radius=int(6 * k))
        pygame.draw.rect(s, col, (*pt(10, 34), int(13 * k), int(24 * k)), border_radius=int(5 * k))
    if glasses:
        col = {"round": INK, "shades": (40, 40, 60), "hearts": (240, 70, 120)}[glasses]
        width = 0 if glasses == "shades" else max(2, int(3 * k))
        for dx in (-15, 15):
            if glasses == "hearts":
                pygame.draw.lines(s, col, True, [pt(dx, 4), pt(dx - 13, -10), pt(dx - 7, -18), pt(dx, -12),
                                                pt(dx + 7, -18), pt(dx + 13, -10)], width)
            else:
                pygame.draw.circle(s, col, pt(dx, -8), int(13 * k), width)
        pygame.draw.line(s, col, pt(-3, -9), pt(3, -9), max(2, int(3 * k)))


class Candy:
    def __init__(self, start, anchors):
        self.x, self.y = self.px, self.py = start
        self.ropes = [[a, math.dist(a, start), True] for a in anchors]
        self.bubble = False

    def cut(self, i):
        self.ropes[i][2] = False

    def step(self):
        vx, vy = (self.x - self.px) * 0.998, (self.y - self.py) * 0.998
        if self.bubble:
            vx, vy = vx * 0.93, vy * 0.9 - 0.2
        else:
            vy += G
        self.px, self.py = self.x, self.y
        self.x += vx
        self.y += vy
        for _ in range(4):
            for (ax, ay), length, alive in self.ropes:
                d = math.hypot(self.x - ax, self.y - ay)
                if alive and d > length:
                    self.x = ax + (self.x - ax) * length / d
                    self.y = ay + (self.y - ay) * length / d


def build(n):
    start, anchors, events, end = L[n]
    c, path, bubbles = Candy(start, anchors), [], []
    for f in range(1, end + 1):
        for e in events:
            if e[1] == f:
                if e[0] == "c":
                    c.cut(e[2])
                elif e[0] == "b":
                    c.bubble = True
                    bubbles.append((c.x, c.y))
                else:
                    c.bubble = False
        c.step()
        path.append((c.x, c.y))
    stars = [path[int(end * k)] for k in (0.45, 0.65, 0.83)]
    rng, spikes = random.Random(n), []
    for _ in range(3000):
        if len(spikes) >= max(0, (n - 3) // 3):
            break
        p = (rng.randint(40, W - 40), rng.randint(180, H - 60))
        near = min(math.dist(p, q) for q in path + [start])
        if 70 < near < 140 and all(math.dist(p, s) > 80 for s in spikes):
            spikes.append(p)
    return path[-1], stars, bubbles, spikes


def crosses(a, b, c, d):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def draw_panda(s, x, y, happy=False, size=1.0):
    def circ(col, dx, dy, r):
        pygame.draw.circle(s, col, (int(x + dx * size), int(y + dy * size)), int(r * size))
    for dx in (-27, 27):
        circ(INK, dx, -27, 14)
    circ(WHITE, 0, 0, 38)
    for dx in (-15, 15):
        circ(INK, dx, -8, 11)
        circ(WHITE, dx + 2, -10, 4)
        circ(PINK, dx * 1.7, 9, 6)
    circ(INK, 0, 5, 5)
    circ((200, 70, 100), 0, 18, 10 if happy else 6)


def draw_bamboo(s, x, y):
    for dx, top in ((-8, -18), (8, -24)):
        pygame.draw.rect(s, (110, 190, 90), (x + dx - 6, y + top, 12, 40), border_radius=5)
        pygame.draw.line(s, (60, 130, 60), (x + dx - 6, y - 2), (x + dx + 5, y - 2), 2)
        pygame.draw.ellipse(s, (150, 215, 110), (x + dx - 2, y + top - 7, 20, 9))


def draw_star(s, x, y, r, col=(255, 210, 70)):
    pts = [(x + math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * 0.5),
            y - math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * 0.5)) for i in range(10)]
    pygame.draw.polygon(s, col, pts)


def background(s, t, theme):
    top, low, hill1, hill2, bits = THEMES.get(theme, THEMES["Sakura"])
    for y in range(0, H, 8):
        k = y / H
        pygame.draw.rect(s, [int(a + (b - a) * k) for a, b in zip(top, low)], (0, y, W, 8))
    for i, y in enumerate((90, 200, 330)):
        x = (t * (0.2 + i * 0.1) + i * 190) % (W + 160) - 80
        for dx, r in ((-28, 18), (0, 28), (28, 20)):
            pygame.draw.circle(s, WHITE, (int(x + dx), y), r)
    pygame.draw.ellipse(s, hill1, (-160, 580, 520, 300))
    pygame.draw.ellipse(s, hill2, (160, 610, 520, 300))
    for x in (12, 38, 448, 470):
        for y in range(260 + x % 90, H, 62):
            pygame.draw.rect(s, (135, 200, 115), (x - 6, y, 13, 58), border_radius=5)
    for i in range(18):
        x = (i * 83 + t * 0.5 + math.sin(t / 40 + i) * 20) % W
        pygame.draw.ellipse(s, bits, (x, (i * 131 + t * 0.8) % H, 9, 6))


def node(i):
    """Map position of level i: a winding path from bottom to top."""
    row, col = i // 4, i % 4
    if row % 2:
        col = 3 - col
    return 90 + col * 100, 610 - row * 115 + (18 if col % 2 else 0)


class Game:
    def __init__(self):
        try:
            with open(SAVE) as f:
                self.best = json.load(f)
        except (OSError, ValueError):
            self.best = {}
        try:
            with open(LOOK) as f:
                self.look = json.load(f)
        except (OSError, ValueError):
            self.look = {"hat": None, "glasses": None, "scarf": None, "bg": "Sakura"}
        self.screen = "home"
        self.t = self.n = 0
        self.last = None
        self.trail, self.confetti, self.cheer = [], [], ""

    def hats(self):
        total = sum(self.best.values())
        return [None] + [h for need, h in reversed(HATS) if total >= need]

    def change(self, key):
        options = {"hat": self.hats(), "glasses": GLASSES, "scarf": SCARVES, "bg": list(THEMES)}[key]
        now = self.look[key]
        self.look[key] = options[(options.index(now) + 1) % len(options) if now in options else 0]
        try:
            with open(LOOK, "w") as f:
                json.dump(self.look, f)
        except OSError:
            pass

    def dress(self, s, x, y, k=1.0):
        draw_extras(s, x, y, self.look["glasses"], self.look["scarf"], k)
        draw_hat(s, x, y, self.look["hat"], k)

    def start(self, n):
        self.n, self.screen = n, "play"
        self.candy = Candy(L[n][0], L[n][1])
        self.panda, self.stars, self.bubbles, self.spikes = build(n)
        self.stars = list(self.stars)
        self.bubbles = list(self.bubbles)
        self.got = self.frame = 0
        self.confetti, self.cheer = [], ""

    def panda_x(self):
        sway = max(0, self.n - 11) * 6  # panda starts walking at level 13
        return self.panda[0] + math.sin((self.frame - L[self.n][3]) / 35) * sway

    def down(self, pos):
        self.last = pos
        if self.screen == "home":
            self.screen = "wardrobe" if pygame.Rect(150, 590, 180, 52).collidepoint(pos) else "map"
        elif self.screen == "wardrobe":
            for i, key in enumerate(("hat", "glasses", "scarf", "bg")):
                if pygame.Rect(90, 390 + i * 65, 300, 52).collidepoint(pos):
                    self.change(key)
            if pos[1] < 50 and pos[0] < 110:
                self.screen = "home"
        elif self.screen == "map":
            for i in range(len(L)):
                if math.dist(pos, node(i)) < 30 and (i == 0 or str(i - 1) in self.best):
                    self.start(i)
            if pos[1] < 50 and pos[0] < 110:
                self.screen = "home"
        elif self.screen == "play":
            c = self.candy
            if math.dist(pos, (440, 30)) < 26:
                self.start(self.n)
            elif pos[1] < 50 and pos[0] < 110:
                self.screen = "map"
            elif c.bubble and math.dist(pos, (c.x, c.y)) < 45:
                c.bubble = False
                beep("pop", 900)
        elif self.screen == "win" and self.n + 1 < len(L):
            self.start(self.n + 1)
        elif self.screen == "lose":
            self.start(self.n)
        else:
            self.screen = "map"

    def drag(self, pos):
        if self.screen == "play" and self.last:
            c = self.candy
            for i, (anchor, _, alive) in enumerate(c.ropes):
                if alive and crosses(self.last, pos, anchor, (c.x, c.y)):
                    c.cut(i)
                    beep("cut", 500, 300)
        self.last = pos

    def update(self):
        self.t += 1
        if self.screen != "play":
            return
        self.frame += 1
        c = self.candy
        c.step()
        p = (c.x, c.y)
        for s in self.stars[:]:
            if math.dist(p, s) < 30:
                self.stars.remove(s)
                self.got += 1
                beep("star", 660 + self.got * 110, 990 + self.got * 110)
        for b in self.bubbles[:]:
            if math.dist(p, b) < 34:
                self.bubbles.remove(b)
                c.bubble = True
        if math.dist(p, (self.panda_x(), self.panda[1])) < 50 - self.n * 0.8:
            self.screen = "win"
            beep("win", 523, 659, 784, 1047)
            self.cheer = ("Tasty!", "Great!", "Super!", "PERFECT!")[self.got]
            self.confetti = [[c.x, c.y, random.uniform(-6, 6), random.uniform(-11, -2),
                              random.choice([PINK, (255, 210, 70), (130, 200, 255), (150, 220, 130)])]
                             for _ in range(90)]
            self.best[str(self.n)] = max(self.got, self.best.get(str(self.n), 0))
            try:
                with open(SAVE, "w") as f:
                    json.dump(self.best, f)
            except OSError:
                pass
        elif not (-40 < c.x < W + 40 and -40 < c.y < H + 40) or any(
                math.dist(p, s) < 30 for s in self.spikes):
            self.screen = "lose"
            beep("lose", 300, 200)


def main():
    pygame.mixer.pre_init(44100, -16, 1)
    pygame.init()
    s = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Panda Snack ♡")
    clock = pygame.time.Clock()
    big = pygame.font.SysFont("comicsansms", 48, bold=True)
    font = pygame.font.SysFont("comicsansms", 22, bold=True)
    g = Game()

    def text(msg, x, y, f=font, col=INK):
        img = f.render(msg, True, col)
        s.blit(img, img.get_rect(center=(x, y)))

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                g.down(e.pos)
            elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
                g.drag(e.pos)
        g.update()
        background(s, g.t, g.look["bg"])
        if g.screen == "home":
            text("Panda Snack", 240, 160, big)
            text("yummy bamboo time!", 240, 215)
            draw_panda(s, 240, 360 + math.sin(g.t / 20) * 8, True, 2.0)
            g.dress(s, 240, 360 + math.sin(g.t / 20) * 8, 2.0)
            draw_bamboo(s, 350, 440)
            pygame.draw.rect(s, WHITE, (150, 590, 180, 52), border_radius=26)
            text("DRESS UP", 240, 616)
            text(f"Stars {sum(g.best.values())}", 240, 670)
            pygame.draw.rect(s, PINK, (150, 500, 180, 70), border_radius=35)
            text("PLAY ♡", 240, 535, font, WHITE)
        elif g.screen == "wardrobe":
            text("< home", 55, 25)
            text("Wardrobe", 240, 80, big)
            draw_panda(s, 240, 240, True, 2.0)
            g.dress(s, 240, 240, 2.0)
            for i, (key, label) in enumerate((("hat", "Hat"), ("glasses", "Glasses"),
                                               ("scarf", "Scarf"), ("bg", "Background"))):
                pygame.draw.rect(s, WHITE, (90, 390 + i * 65, 300, 52), border_radius=26)
                text(f"{label}: {g.look[key] or 'none'}  >", 240, 416 + i * 65)
            text("hats unlock at 10, 25, 45 stars", 240, 670)
        elif g.screen == "map":
            text("< home", 55, 25)
            text("Bamboo Forest", 260, 75, big)
            pygame.draw.lines(s, (240, 215, 170), False, [node(i) for i in range(len(L))], 14)
            for i in range(len(L)):
                x, y = node(i)
                open_ = i == 0 or str(i - 1) in g.best
                pygame.draw.circle(s, WHITE, (x, y), 29)
                pygame.draw.circle(s, PINK if open_ else (190, 185, 195), (x, y), 25)
                text(str(i + 1), x, y, font, WHITE)
                for k in range(g.best.get(str(i), 0)):
                    draw_star(s, x - 18 + k * 18, y + 34, 9)
        else:
            c = g.candy
            text("< map", 55, 25)
            text(f"Level {g.n + 1}", 240, 25)
            pygame.draw.circle(s, WHITE, (440, 30), 24)
            text("R", 440, 30)
            for k in range(3):
                draw_star(s, 210 + k * 30, 58, 12, (255, 210, 70) if k < g.got else (205, 205, 215))
            for x, y in g.spikes:
                draw_star(s, x, y, 24, (120, 100, 130))
            for x, y in g.stars:
                draw_star(s, x, y, 15 + math.sin(g.t / 10))
            for b in g.bubbles:
                pygame.draw.circle(s, WHITE, b, 34, 3)
            draw_panda(s, g.panda_x(), g.panda[1],
                       g.screen == "win" or math.dist((c.x, c.y), (g.panda_x(), g.panda[1])) < 130)
            g.dress(s, g.panda_x(), g.panda[1])
            for (ax, ay), length, alive in c.ropes:
                if alive:
                    sag = max(0, length - math.dist((ax, ay), (c.x, c.y)))
                    mid = ((ax + c.x) / 2, (ay + c.y) / 2 + sag / 2)
                    pygame.draw.lines(s, (170, 120, 80), False, [(ax, ay), mid, (c.x, c.y)], 5)
                pygame.draw.circle(s, (150, 100, 70), (ax, ay), 9)
            if g.screen != "win":
                draw_bamboo(s, c.x, c.y)
            if c.bubble:
                pygame.draw.circle(s, WHITE, (c.x, c.y), 34, 3)
            if g.n == 0 and g.screen == "play":
                text("drag across the rope to cut", 240, 660)
            elif g.n == 7 and g.screen == "play":
                text("click the bubble to pop it", 240, 660)
            if g.screen in ("win", "lose"):
                pygame.draw.rect(s, WHITE, (50, 290, 380, 160), border_radius=30)
                won = g.screen == "win"
                text(g.cheer if won else "Oh no!", 240, 345, big)
                last = won and g.n == len(L) - 1
                text("All done! Click for map" if last else
                     "Click for next level" if won else "Click to try again", 240, 415)
        # sparkly swipe trail and win confetti
        g.trail = (g.trail + [pygame.mouse.get_pos()])[-10:] if pygame.mouse.get_pressed()[0] else []
        if g.screen == "play" and len(g.trail) > 1:
            pygame.draw.lines(s, WHITE, False, g.trail, 5)
            draw_star(s, *g.trail[-1], 9)
        for p in g.confetti:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.3
            pygame.draw.rect(s, p[4], (p[0], p[1], 7, 10))
        g.confetti = [p for p in g.confetti if p[1] < H]
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()