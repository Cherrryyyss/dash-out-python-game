import os, sys, random, math
import pygame
import numpy as np


pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
except Exception:
    pass


def generate_sound(wave_type="sine", freq_start=440, freq_end=440, duration=0.15, vol=0.25):
    try:
        sr = 44100
        n = int(sr * duration)
        if n <= 0:
            return None
        t = np.linspace(0, duration, n, False)
        freq = np.linspace(freq_start, freq_end, n)
        phase = 2 * np.pi * np.cumsum(freq) / sr

        if wave_type == "sine":
            w = np.sin(phase)
        elif wave_type == "square":
            w = np.sign(np.sin(phase))
        elif wave_type == "saw":
            w = 2 * (t * freq - np.floor(0.5 + t * freq))
        elif wave_type == "noise":
            w = np.random.uniform(-1.0, 1.0, n)
        else:
            w = np.sin(phase)

        att = min(int(0.01 * sr), n // 4)
        env = np.ones(n)
        if att > 0:
            env[:att] = np.linspace(0, 1, att)
        env[att:] = np.linspace(1, 0, n - att) ** 1.5

        audio = (w * env * vol * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(np.column_stack((audio, audio)))
    except Exception:
        return None


SFX = {
    "jump": generate_sound("square", 280, 680, 0.12, 0.15),
    "flip": generate_sound("saw", 520, 240, 0.10, 0.18),
    "warp": generate_sound("sine", 340, 880, 0.22, 0.22),
    "explode": generate_sound("noise", 180, 40, 0.35, 0.35),
    "win": generate_sound("sine", 440, 880, 0.40, 0.25),
    "click": generate_sound("sine", 600, 800, 0.05, 0.15),
    "flap": generate_sound("square", 360, 580, 0.08, 0.18),
}


def play_sfx(name):
    snd = SFX.get(name)
    if snd and pygame.mixer.get_init():
        try:
            snd.play()
        except Exception:
            pass


WIN_W, WIN_H = 960, 540
W, H = 1280, 720
CEILING, FLOOR = 124, H - 124
GAP, TILE, PX = FLOOR - CEILING, 512, 230


window = pygame.display.set_mode((WIN_W, WIN_H), pygame.RESIZABLE)
canvas = pygame.Surface((W, H))
alpha_surf = pygame.Surface((W, H), pygame.SRCALPHA)
pygame.display.set_caption("Dash Out!")
clock = pygame.time.Clock()


FONT_FAMILY = "segoeui,trebuchetms,helvetica,arial"
font_title = pygame.font.SysFont(FONT_FAMILY, 46, bold=True)
font_sub = pygame.font.SysFont(FONT_FAMILY, 21, bold=True)
font_card = pygame.font.SysFont(FONT_FAMILY, 24, bold=True)
font_hud = pygame.font.SysFont("segoeui,impact,arial", 30, bold=True)
font_small = pygame.font.SysFont(FONT_FAMILY, 16, bold=True)
font_big = pygame.font.SysFont(FONT_FAMILY, 62, bold=True)
font_menu_btn = pygame.font.SysFont(FONT_FAMILY, 21, bold=True)
font_desc = pygame.font.SysFont(FONT_FAMILY, 18)
font_tiny = pygame.font.SysFont(FONT_FAMILY, 14, bold=True)
font_map = pygame.font.SysFont(FONT_FAMILY, 12, bold=True)


# PIXEL / BLOCKY LETTER RENDERER (GAME OVER & LEVEL COMPLETE)

_GO_GLYPHS = {
    'G': [
        [0,1,1,1,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,1,1,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [0,1,1,1,1],
    ],
    'A': [
        [0,1,1,1,0],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,1,1,1,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
    ],
    'M': [
        [1,0,0,0,1],
        [1,1,0,1,1],
        [1,0,1,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
    ],
    'E': [
        [1,1,1,1,1],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,1,1,1,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,1,1,1,1],
    ],
    ' ': None,
    'O': [
        [0,1,1,1,0],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [0,1,1,1,0],
    ],
    'V': [
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [0,1,0,1,0],
        [0,0,1,0,0],
    ],
    'R': [
        [1,1,1,1,0],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,1,1,1,0],
        [1,0,1,0,0],
        [1,0,0,1,0],
        [1,0,0,0,1],
    ],
    'C': [
        [0,1,1,1,0],
        [1,0,0,0,1],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,1],
        [0,1,1,1,0],
    ],
    'L': [
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,1,1,1,1],
    ],
    'P': [
        [1,1,1,1,0],
        [1,0,0,0,1],
        [1,0,0,0,1],
        [1,1,1,1,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
        [1,0,0,0,0],
    ],
    'T': [
        [1,1,1,1,1],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
    ],
    'I': [
        [1,1,1,1,1],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [1,1,1,1,1],
    ],
    'Y': [
        [1,0,0,0,1],
        [1,0,0,0,1],
        [0,1,0,1,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
        [0,0,1,0,0],
    ],
}


def _render_pixel_text(surface, text, cell, gap, color, cx, cy, glow_color=None, glow_layers=3):
    cols = 5
    rows = 7
    char_w = cols * cell + (cols - 1) * gap
    space_w = cell * 3

    total_w = 0
    for ch in text:
        if ch == ' ':
            total_w += space_w
        else:
            total_w += char_w
        total_w += gap * 2
    total_w -= gap * 2
    total_h = rows * cell + (rows - 1) * gap

    start_x = cx - total_w // 2
    start_y = cy - total_h // 2

    if glow_color:
        for gl in range(glow_layers, 0, -1):
            gl_alpha = max(20, 80 - gl * 18)
            gl_size = gl * (cell // 2 + 2)
            glow_s = pygame.Surface((total_w + gl_size * 2, total_h + gl_size * 2), pygame.SRCALPHA)
            x_cursor = gl_size
            for ch in text:
                if ch == ' ':
                    x_cursor += space_w + gap * 2
                    continue
                g = _GO_GLYPHS.get(ch)
                if g is None:
                    x_cursor += space_w + gap * 2
                    continue
                for row_i, row in enumerate(g):
                    for col_i, bit in enumerate(row):
                        if bit:
                            rx = x_cursor + col_i * (cell + gap)
                            ry = gl_size + row_i * (cell + gap)
                            pygame.draw.rect(glow_s, (*glow_color, gl_alpha),
                                             (rx - gl, ry - gl, cell + gl * 2, cell + gl * 2),
                                             border_radius=max(1, gl))
                x_cursor += char_w + gap * 2
            surface.blit(glow_s, (start_x - gl_size, start_y - gl_size))

    x_cursor = start_x
    for ch in text:
        if ch == ' ':
            x_cursor += space_w + gap * 2
            continue
        g = _GO_GLYPHS.get(ch)
        if g is None:
            x_cursor += space_w + gap * 2
            continue
        for row_i, row in enumerate(g):
            for col_i, bit in enumerate(row):
                if bit:
                    rx = x_cursor + col_i * (cell + gap)
                    ry = start_y + row_i * (cell + gap)
                    pygame.draw.rect(surface, (20, 5, 30),
                                     (rx + 3, ry + 3, cell, cell), border_radius=2)
                    pygame.draw.rect(surface, color,
                                     (rx, ry, cell, cell), border_radius=2)
                    hi_col = tuple(min(255, c + 70) for c in color)
                    pygame.draw.rect(surface, hi_col,
                                     (rx, ry, cell, max(2, cell // 4)), border_radius=1)
        x_cursor += char_w + gap * 2


def draw_game_over_screen(surface, frame, go_particles):
    W_s, H_s = surface.get_size()
    surface.fill((12, 4, 22))

    grid_col = (35, 12, 55, 80)
    grid_surf = pygame.Surface((W_s, H_s), pygame.SRCALPHA)
    grid_spacing = 56
    for gx in range(0, W_s, grid_spacing):
        pygame.draw.line(grid_surf, grid_col, (gx, 0), (gx, H_s))
    for gy in range(0, H_s, grid_spacing):
        pygame.draw.line(grid_surf, grid_col, (0, gy), (W_s, gy))
    surface.blit(grid_surf, (0, 0))

    glow_rad = int(260 + 18 * math.sin(frame * 0.04))
    glow_surf = pygame.Surface((glow_rad * 2, glow_rad * 2), pygame.SRCALPHA)
    for r_step in range(glow_rad, 0, -18):
        alpha = max(0, int(55 * (1 - r_step / glow_rad)))
        pygame.draw.circle(glow_surf, (180, 40, 255, alpha), (glow_rad, glow_rad), r_step)
    surface.blit(glow_surf, (W_s // 2 - glow_rad, H_s // 2 - glow_rad))

    for p in go_particles:
        p['y'] -= p['speed']
        p['x'] += p['dx']
        if p['y'] < 0:
            p['y'] = H_s
            p['x'] = random.randint(0, W_s)
        pygame.draw.circle(surface, p['color'], (int(p['x']), int(p['y'])), p['rad'])

    if random.random() < 0.08:
        sx = random.randint(W_s // 4, 3 * W_s // 4)
        sy = random.randint(H_s // 4, 3 * H_s // 4)
        for _ in range(random.randint(2, 5)):
            ex = sx + random.randint(-40, 40)
            ey = sy + random.randint(-20, 20)
            spark_col = random.choice([(255, 120, 255), (200, 80, 255), (255, 200, 255)])
            pygame.draw.line(surface, spark_col, (sx, sy), (ex, ey), 1)

    flicker = random.random() < 0.06
    pulse = 0.82 + 0.18 * math.sin(frame * 0.07)

    cx = W_s // 2
    cy = H_s // 2 - 35

    cell = max(10, min(28, W_s // 62))
    gap = max(2, cell // 7)

    text = "GAME OVER"

    _render_pixel_text(surface, text, cell, gap,
                       (255, 60, 200),
                       cx, cy,
                       glow_color=(255, 60, 200),
                       glow_layers=5)

    base_r = int(255 * pulse) if not flicker else int(200 * pulse)
    base_g = int(80 * pulse)  if not flicker else int(60 * pulse)
    base_b = int(220 * pulse) if not flicker else int(180 * pulse)
    main_col = (min(255, base_r), min(255, base_g), min(255, base_b))

    _render_pixel_text(surface, text, cell, gap, main_col, cx, cy,
                       glow_color=(255, 100, 230), glow_layers=2)


def draw_level_complete_screen(surface, frame, lc_particles, level_name, is_final):
    """Draw celebratory LEVEL COMPLETE screen in cyber emerald & cyan."""
    W_s, H_s = surface.get_size()
    surface.fill((8, 16, 26))

    # Grid lines
    grid_col = (20, 45, 45, 90)
    grid_surf = pygame.Surface((W_s, H_s), pygame.SRCALPHA)
    for gx in range(0, W_s, 56):
        pygame.draw.line(grid_surf, grid_col, (gx, 0), (gx, H_s))
    for gy in range(0, H_s, 56):
        pygame.draw.line(grid_surf, grid_col, (0, gy), (W_s, gy))
    surface.blit(grid_surf, (0, 0))

    # Emerald radial glow
    glow_rad = int(280 + 20 * math.sin(frame * 0.05))
    glow_surf = pygame.Surface((glow_rad * 2, glow_rad * 2), pygame.SRCALPHA)
    for r_step in range(glow_rad, 0, -20):
        alpha = max(0, int(60 * (1 - r_step / glow_rad)))
        glow_col = (80, 255, 180) if not is_final else (255, 215, 80)
        pygame.draw.circle(glow_surf, (*glow_col, alpha), (glow_rad, glow_rad), r_step)
    surface.blit(glow_surf, (W_s // 2 - glow_rad, H_s // 2 - glow_rad))

    # Rising celebratory confetti particles
    for p in lc_particles:
        p['y'] -= p['speed']
        p['x'] += p['dx']
        if p['y'] < 0:
            p['y'] = H_s
            p['x'] = random.randint(0, W_s)
        pygame.draw.circle(surface, p['color'], (int(p['x']), int(p['y'])), p['rad'])

    cx = W_s // 2
    cy = H_s // 2 - 105   # Lifted higher up to create breathing room

    text = "VICTORY" if is_final else "COMPLETE"
    cell = max(10, min(26, W_s // 66))
    gap = max(2, cell // 7)

    outer_col = (80, 255, 140) if not is_final else (255, 210, 70)
    main_col = (220, 255, 235) if not is_final else (255, 250, 210)

    _render_pixel_text(surface, text, cell, gap,
                       outer_col, cx, cy,
                       glow_color=outer_col, glow_layers=5)

    _render_pixel_text(surface, text, cell, gap,
                       main_col, cx, cy,
                       glow_color=outer_col, glow_layers=2)

    # Subtitle info positioned cleanly below the title
    sub_str = "ALL SECTORS CONQUERED - CONGRATULATIONS!" if is_final else f"{level_name.upper()} SECTOR SECURED"
    sub_surf = font_card.render(sub_str, True, (160, 255, 205) if not is_final else (255, 230, 130))
    surface.blit(sub_surf, sub_surf.get_rect(center=(cx, cy + 115)))

# Actions and configuration for Level Complete screen
LC_BUTTONS = {
    "next":   ("NEXT LEVEL", "[ N ]", (60, 220, 130)),
    "replay": ("REPLAY",     "[ R ]", (50, 180, 255)),
    "menu":   ("MENU",       "[ M ]", (255, 95, 135)),
    "exit":   ("EXIT",       "[ Q ]", (255, 70, 70)),
}


def lc_actions(level_idx):
    if level_idx + 1 < len(LEVELS):
        return ["next", "replay", "menu"]
    else:
        return ["replay", "menu", "exit"]


LEVELS = [
    dict(name="Forest Outpost", sub="Level 1", difficulty="NORMAL", diff_color=(60, 220, 130),
         image="level1_forest.png", theme="forest", speed=8.0,
         route=[("cube", 500), ("rocket", 600), ("cube", 500)]),
    dict(name="Cyber Vault", sub="Level 2", difficulty="MEDIUM", diff_color=(50, 180, 255),
         image="level2_vault.png", theme="vault", speed=9.2,
         route=[("cube", 480), ("rocket", 580), ("cube", 460), ("ball", 620), ("cube", 500)]),
    dict(name="Central HQ", sub="Level 3", difficulty="HARD", diff_color=(255, 65, 120),
         image="level3_hq.png", theme="hq", speed=10.5,
         route=[("cube", 460), ("ball", 580), ("cube", 440), ("wave", 620), ("cube", 460), ("rocket", 620)]),
]


THEMES = {
    "forest": dict(body=(122, 88, 56), dark=(58, 36, 22), light=(160, 120, 80), cap=(96, 184, 108), stripe=(120, 200, 110)),
    "vault":  dict(body=(70, 96, 128), dark=(18, 28, 44), light=(120, 150, 182), cap=(130, 160, 190), stripe=(110, 240, 230)),
    "hq":     dict(body=(60, 26, 54), dark=(12, 4, 18), light=(110, 56, 100), cap=(140, 70, 120), stripe=(255, 70, 100)),
}
best_progress = [0] * len(LEVELS)
BASE = os.path.dirname(os.path.abspath(__file__))


def A(name):
    for folder in (BASE, os.path.join(BASE, "python project"), os.getcwd()):
        p = os.path.join(folder, name)
        if os.path.exists(p):
            return p
    return None


def load_img(name, height=None, width=None):
    path = A(name)
    if not path or not os.path.exists(path):
        s = pygame.Surface((width or 64, height or 64), pygame.SRCALPHA)
        s.fill((255, 0, 220, 180))
        return s
    img = pygame.image.load(path).convert_alpha()
    if height and width:
        return pygame.transform.smoothscale(img, (width, height))
    if height:
        return pygame.transform.smoothscale(img, (int(img.get_width() * height / img.get_height()), height))
    if width:
        return pygame.transform.smoothscale(img, (width, int(img.get_height() * width / img.get_width())))
    return img


def make_pillar(theme, h, w=85):
    c = THEMES[theme]
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(surf, c["dark"], (0, 0, w, h), border_radius=4)
    pygame.draw.rect(surf, c["body"], (5, 0, w - 10, h))
    pygame.draw.rect(surf, c["light"], (14, 0, 12, h))
    for y in range(44, h - 20, 44):
        pygame.draw.rect(surf, c["dark"], (5, y, w - 10, 4))
    pygame.draw.rect(surf, c["stripe"], (w // 2 + 6, 12, 6, max(0, h - 24)))
    for y in (0, max(0, h - 18)):
        pygame.draw.rect(surf, c["dark"], (0, y, w, 18), border_radius=3)
        pygame.draw.rect(surf, c["cap"], (3, y + 3, w - 6, 12), border_radius=2)
    return surf


for lv in LEVELS:
    path = A(lv["image"])
    full = pygame.image.load(path).convert() if path else pygame.Surface((W, H))
    lv["layers"] = dict(
        bg=full.subsurface((0, CEILING, min(W, full.get_width()), GAP)).copy(),
        ceiling=full.subsurface((0, 0, min(TILE, full.get_width()), CEILING)).copy(),
        floor=full.subsurface((0, FLOOR, min(TILE, full.get_width()), H - FLOOR)).copy(),
    )
    lv["pillars_tall"] = [make_pillar(lv["theme"], h) for h in (180, 220, 260)]


player_imgs = {
    "cube": load_img("cube.png", height=88),
    "rocket": load_img("rocket.png", width=140),
    "wave": load_img("wave.png", width=110),
    "ball": load_img("ball.png", height=88),
}
portal_imgs = {m: load_img(f"portal_{m}.png", height=250) for m in player_imgs}


bomb_img = load_img("bomb.png", height=105)
spikes_a_img = load_img("spikes_a.png", height=90)
spikes_b_img = load_img("spikes_b.png", height=90)
orb_img = load_img("spark_orb.png", height=100)
block_img = load_img("block.png", height=85, width=85)
gate_img = load_img("electric_gate.png", height=140)
laser_raw = load_img("laser.png")
vlasers = [pygame.transform.rotate(pygame.transform.smoothscale(laser_raw, (length, 120)), 90)
           for length in (210, 250, 290)]


saw_raw = load_img("saw.png", height=130)


def split_saw(img):
    w, h = img.get_size()
    min_x, max_x, min_y, max_y = w, 0, h, 0
    found = False
    for y in range(h):
        for x in range(w):
            if img.get_at((x, y))[3] > 30:
                found = True
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)
    if not found:
        return img, pygame.Surface((w, h), pygame.SRCALPHA), (w // 2, h // 2)

    radius = (max_x - min_x + 1) // 2
    cx, cy = min_x + radius, min_y + radius
    blade_dim = radius * 2 + 12
    blade_surf = pygame.Surface((blade_dim, blade_dim), pygame.SRCALPHA)
    bcx, bcy = blade_dim // 2, blade_dim // 2
    stand_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    stand_pixels = 0

    for y in range(h):
        for x in range(w):
            col = img.get_at((x, y))
            if col[3] <= 30:
                continue
            dist = math.hypot(x - cx, y - cy)
            if dist <= radius:
                bx, by = x - cx + bcx, y - cy + bcy
                if 0 <= bx < blade_dim and 0 <= by < blade_dim:
                    blade_surf.set_at((bx, by), col)
            if y > cy + radius * 0.35 or dist > radius:
                stand_surf.set_at((x, y), col)
                stand_pixels += 1

    if stand_pixels < 80:
        stand_surf = pygame.Surface((w, h + 10), pygame.SRCALPHA)
        bracket_rect = pygame.Rect(cx - 14, cy, 28, (h - cy) + 6)
        base_rect = pygame.Rect(cx - 36, h - 14, 72, 18)
        pygame.draw.rect(stand_surf, (35, 40, 52), bracket_rect, border_radius=3)
        pygame.draw.rect(stand_surf, (70, 80, 98), bracket_rect, width=2, border_radius=3)
        pygame.draw.rect(stand_surf, (25, 28, 38), base_rect, border_radius=4)
        pygame.draw.rect(stand_surf, (90, 105, 130), base_rect, width=2, border_radius=4)

    return blade_surf, stand_surf, (cx, cy)


saw_blade_img, saw_stand_img, (saw_cx, saw_cy) = split_saw(saw_raw)


particles = []
wave_trail = []
shake_timer, shake_mag = 0, 0


def add_shake(amount):
    global shake_mag, shake_timer
    shake_mag, shake_timer = amount, 15


def spawn_particles(x, y, count=10, ptype="dust", color=None):
    for _ in range(count):
        if ptype == "dust":
            particles.append({"x": x + random.uniform(-8, 8), "y": y + random.uniform(-3, 3),
                             "vx": random.uniform(-4.5, -1), "vy": random.uniform(-1.5, 0.5),
                             "rad": random.uniform(3, 6), "color": (210, 215, 225), "life": 20, "max_life": 20})
        elif ptype == "thrust":
            particles.append({"x": x, "y": y + random.uniform(-5, 5), "vx": random.uniform(-11, -7),
                             "vy": random.uniform(-2, 2), "rad": random.uniform(4, 8),
                             "color": random.choice([(255, 90, 180), (255, 140, 220), (255, 230, 255)]),
                             "life": 14, "max_life": 14})
        elif ptype == "explosion":
            ang, spd = random.uniform(0, math.pi * 2), random.uniform(3, 14)
            particles.append({"x": x, "y": y, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                             "rad": random.uniform(5, 12),
                             "color": color or random.choice([(255, 60, 170), (255, 120, 220), (255, 200, 240), (255, 255, 255)]),
                             "life": 35, "max_life": 35})
        elif ptype == "warp":
            ang, spd = random.uniform(0, math.pi * 2), random.uniform(2, 7)
            particles.append({"x": x, "y": y, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                             "rad": random.uniform(4, 7), "color": (255, 130, 230), "life": 22, "max_life": 22})


def update_draw_particles(surface):
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        p["rad"] = max(0.5, p["rad"] * 0.94)
        if p["life"] <= 0:
            particles.remove(p)
            continue
        alpha = int(255 * (p["life"] / p["max_life"]))
        s = pygame.Surface((int(p["rad"] * 2), int(p["rad"] * 2)), pygame.SRCALPHA)
        pygame.draw.circle(s, (*p["color"], alpha), (int(p["rad"]), int(p["rad"])), int(p["rad"]))
        surface.blit(s, (p["x"] - p["rad"], p["y"] - p["rad"]))


class Obstacle(pygame.sprite.Sprite):
    def __init__(self, img, anchor, speed, flip=False):
        super().__init__()
        self.flip, self.speed = flip, speed
        self.image = pygame.transform.flip(img, False, True) if flip else img
        self.rect = self.image.get_rect()
        self.rect.left = W + 40
        if anchor == "floor":
            self.rect.bottom = FLOOR + 3
        elif anchor == "ceiling":
            self.rect.top = CEILING - 3
        else:
            self.rect.top = random.randint(CEILING + 40, FLOOR - 40 - img.get_height())
        self.mask = pygame.mask.from_surface(self.image, 50)

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < -120:
            self.kill()


class SparkOrb(Obstacle):
    def __init__(self, speed, mode):
        super().__init__(orb_img, "floating", speed)
        self.mode = mode
        self.timer = random.uniform(0, math.pi * 2)
        if mode == "cube":
            self.center_y, self.amplitude, self.freq = FLOOR - 140, 25, 0.05
        else:
            self.center_y = (CEILING + FLOOR) / 2.0
            self.amplitude = random.randint(80, 125)
            self.freq = random.uniform(0.045, 0.065)
        self.rect.centery = int(self.center_y)

    def update(self):
        self.rect.x -= self.speed
        self.timer += self.freq
        self.rect.centery = int(self.center_y + math.sin(self.timer) * self.amplitude)
        if random.random() < 0.2:
            spawn_particles(self.rect.centerx, self.rect.centery, count=1, ptype="warp")
        if self.rect.right < -120:
            self.kill()


class SawObstacle(pygame.sprite.Sprite):
    def __init__(self, anchor, speed, flip=False):
        super().__init__()
        self.anchor, self.speed, self.flip = anchor, speed, flip
        self.blade_rot = random.randint(0, 360)
        self.pad = 32
        self.stand_img = pygame.transform.flip(saw_stand_img, False, True) if flip else saw_stand_img
        sw, sh = self.stand_img.get_size()
        self.surf_w, self.surf_h = sw + self.pad * 2, sh + self.pad * 2
        self.rect = pygame.Rect(W + 40, 0, self.surf_w, self.surf_h)
        if anchor == "floor":
            self.rect.bottom = FLOOR + 3 + self.pad
        else:
            self.rect.top = CEILING - 3 - self.pad
        self.axle_offset_x = saw_cx + self.pad
        self.axle_offset_y = (sh - saw_cy + self.pad) if flip else (saw_cy + self.pad)
        self.image = pygame.Surface((self.surf_w, self.surf_h), pygame.SRCALPHA)
        self.mask = pygame.mask.from_surface(self.image)
        self.render_composite()

    def render_composite(self):
        self.image.fill((0, 0, 0, 0))
        self.image.blit(self.stand_img, (self.pad, self.pad))
        rotated_blade = pygame.transform.rotate(saw_blade_img, self.blade_rot)
        b_rect = rotated_blade.get_rect(center=(self.axle_offset_x, self.axle_offset_y))
        self.image.blit(rotated_blade, b_rect.topleft)
        axle_pos = (self.axle_offset_x, self.axle_offset_y)
        pygame.draw.circle(self.image, (40, 45, 55), axle_pos, 8)
        pygame.draw.circle(self.image, (180, 195, 215), axle_pos, 5)
        self.mask = pygame.mask.from_surface(self.image, 50)

    def update(self):
        self.rect.x -= self.speed
        self.blade_rot = (self.blade_rot + 14) % 360
        self.render_composite()
        if self.rect.right < -120:
            self.kill()


class Bomb(Obstacle):
    def __init__(self, speed):
        super().__init__(bomb_img, "ceiling", speed)
        self.rect.top = CEILING - 12
        self.vy = 0.0
        self.landed = False

    def update(self):
        super().update()
        if not self.landed and self.rect.centerx < PX + 660:
            self.vy = min(self.vy + 0.85, 17)
            self.rect.y += int(self.vy)
            if self.rect.bottom >= FLOOR + 4:
                self.rect.bottom = FLOOR + 4
                self.landed = True
                add_shake(7)
                spawn_particles(self.rect.centerx, FLOOR - 8, count=18, ptype="dust")


class Portal(pygame.sprite.Sprite):
    def __init__(self, mode, speed, from_cube):
        super().__init__()
        self.mode = mode
        self.image = portal_imgs[mode]
        self.rect = self.image.get_rect(center=(W + 120, (CEILING + FLOOR) // 2))
        if from_cube:
            self.rect.bottom = FLOOR
        self.hit = pygame.Rect(0, CEILING, 40, GAP)
        self.speed = speed

    def update(self):
        self.rect.x -= self.speed
        self.hit.centerx = self.rect.centerx
        if random.random() < 0.35:
            spawn_particles(self.rect.centerx, self.rect.centery + random.randint(-75, 75), count=2, ptype="warp")
        if self.rect.right < -120:
            self.kill()


obstacles = pygame.sprite.Group()
portals = pygame.sprite.Group()


def spawn_obstacle(g):
    lv, sp, mode = LEVELS[g["level"]], LEVELS[g["level"]]["speed"], g["mode"]
    if mode == "cube":
        kind = random.choice(["block", "bomb", "saw", "orb", "spikes", "spikes"])
        if kind == "block":
            obstacles.add(Obstacle(block_img, "floor", sp))
        elif kind == "bomb":
            obstacles.add(Bomb(sp))
        elif kind == "saw":
            obstacles.add(SawObstacle("floor", sp))
        elif kind == "orb":
            obstacles.add(SparkOrb(sp, mode="cube"))
        elif kind == "spikes":
            obstacles.add(Obstacle(random.choice([spikes_a_img, spikes_b_img]), "floor", sp))
        g["spawn_cd"] = random.randint(72, 98)
    else:
        side = "ceiling" if g["last_side"] == "floor" else "floor"
        g["last_side"] = side
        flip = (side == "ceiling")
        pool = ["pillar", "laser", "gate"] if mode in ("rocket", "wave") else ["block", "bomb", "saw", "orb", "spikes", "pillar", "laser", "gate"]
        kind = random.choice(pool)
        if kind == "pillar":
            obstacles.add(Obstacle(random.choice(lv["pillars_tall"]), side, sp, flip))
        elif kind == "laser":
            obstacles.add(Obstacle(random.choice(vlasers), side, sp, flip))
        elif kind == "gate":
            obstacles.add(Obstacle(gate_img, side, sp, flip))
        elif kind == "block":
            obstacles.add(Obstacle(block_img, side, sp, flip))
        elif kind == "bomb":
            obstacles.add(Bomb(sp))
        elif kind == "saw":
            obstacles.add(SawObstacle(side, sp, flip))
        elif kind == "orb":
            obstacles.add(SparkOrb(sp, mode="ball"))
        elif kind == "spikes":
            obstacles.add(Obstacle(random.choice([spikes_a_img, spikes_b_img]), side, sp, flip))
        g["spawn_cd"] = random.randint(68, 88)


attempts = 1


def begin_game(level_index):
    obstacles.empty()
    portals.empty()
    particles.clear()
    wave_trail.clear()
    return dict(level=level_index, mode=LEVELS[level_index]["route"][0][0], seg=0, seg_t=0,
                y=FLOOR - 44.0, vel=0.0, angle=0.0, grav=1, on_surface=True, input_buffer=0,
                wave_dir=-1,
                spawn_cd=80, last_side="floor", waiting=False, finishing=False, end_t=0, frames=0,
                bg_x=0.0, strip_x=0.0)


def set_mode(g, mode):
    g["mode"], g["grav"], g["angle"], g["on_surface"], g["input_buffer"] = mode, 1, 0.0, False, 0
    wave_trail.clear()
    spawn_particles(PX, g["y"], count=30, ptype="warp")
    play_sfx("warp")

    if mode == "rocket":
        g["vel"] = -6.0
    elif mode == "wave":
        g["wave_dir"] = -1


def draw_world(lv, bg_x, strip_x):
    layers = lv["layers"]
    bx = -int(bg_x % W)
    canvas.blit(layers["bg"], (bx, CEILING))
    canvas.blit(layers["bg"], (bx + W, CEILING))
    sx = -int(strip_x % TILE)
    for x in range(sx, W + TILE, TILE):
        canvas.blit(layers["ceiling"], (x, 0))
        canvas.blit(layers["floor"], (x, FLOOR))


def create_vertical_gradient(width, height, stops):
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    n_stops = len(stops)
    for y in range(height):
        pos = y / max(1, height - 1)
        segment = pos * (n_stops - 1)
        idx = min(int(segment), n_stops - 2)
        local_t = segment - idx

        c1, c2 = stops[idx], stops[idx + 1]
        r = int(c1[0] + (c2[0] - c1[0]) * local_t)
        g = int(c1[1] + (c2[1] - c1[1]) * local_t)
        b = int(c1[2] + (c2[2] - c1[2]) * local_t)
        a = int(c1[3] + (c2[3] - c1[3]) * local_t)
        pygame.draw.line(surf, (r, g, b, a), (0, y), (width, y))
    return surf


pink_purple_overlay = create_vertical_gradient(
    W, H,
    [
        (58, 12, 68, 225),
        (92, 18, 98, 195),
        (158, 28, 128, 175),
        (210, 48, 155, 185),
        (50, 10, 62, 235),
    ]
)


def draw_badge(surf, cx, cy, pulse_val):
    r_outer = int(28 + pulse_val * 3)
    b_pts = [(cx + math.cos(math.radians(a)) * r_outer, cy + math.sin(math.radians(a)) * r_outer) for a in range(30, 390, 60)]
    pygame.draw.polygon(surf, (45, 12, 54), b_pts)
    pygame.draw.polygon(surf, (255, 95, 195), b_pts, width=2)
    bolt_pts = [(cx - 4, cy - 16), (cx + 8, cy - 3), (cx + 1, cy - 1), (cx + 7, cy + 16), (cx - 8, cy + 2), (cx - 1, cy)]
    pygame.draw.polygon(surf, (255, 235, 140), bolt_pts)


def draw_btn(surf, rect, text, subtext, hovered, active, theme_color, pulse_val, icon_tag=""):
    bx, by, bw, bh = rect.x, rect.y, rect.w, rect.h
    on = hovered or active
    if on:
        bg_col = tuple(min(255, int(18 + c * 0.42)) for c in theme_color)
        border_col = theme_color
    else:
        bg_col = (42, 12, 48)
        border_col = tuple(int(c * 0.55) for c in theme_color)
    border_w = 3 if on else 2

    pygame.draw.rect(surf, bg_col, rect, border_radius=12)
    pygame.draw.rect(surf, border_col, rect, width=border_w, border_radius=12)

    accent_col = (255, 255, 255) if on else theme_color
    pygame.draw.line(surf, accent_col, (bx, by + 10), (bx, by + 22), width=3)
    pygame.draw.line(surf, accent_col, (bx + bw - 1, by + bh - 22), (bx + bw - 1, by + bh - 10), width=3)

    if hovered or active:
        arrow = font_menu_btn.render(">", True, (255, 255, 255))
        surf.blit(arrow, (bx + 18, by + bh // 2 - arrow.get_height() // 2))

    lbl_x = bx + (48 if (hovered or active) else 32)
    lbl_y = by + (11 if subtext else (bh // 2 - 13))

    lbl = font_menu_btn.render(text, True, (255, 255, 255) if (hovered or active) else (255, 230, 245))
    surf.blit(lbl, (lbl_x, lbl_y))

    if subtext:
        sub_y = lbl_y + lbl.get_height() + 2
        sub_lbl = font_tiny.render(subtext, True, (255, 255, 255) if on else (215, 150, 200))
        surf.blit(sub_lbl, (lbl_x, sub_y))

    if icon_tag:
        tag_lbl = font_tiny.render(icon_tag, True, (255, 200, 240))
        tag_pos = (bx + bw - tag_lbl.get_width() - 20, by + bh // 2 - tag_lbl.get_height() // 2)
        surf.blit(tag_lbl, tag_pos)


def draw_road_arrow(surf, p_from, p_to, line_color=(135, 42, 115), arrow_color=(255, 215, 80)):
    """Draws a 3px road track with a centered vector arrowhead pointing in the travel direction."""
    pygame.draw.line(surf, line_color, p_from, p_to, 3)

    dx = p_to[0] - p_from[0]
    dy = p_to[1] - p_from[1]
    ang = math.atan2(dy, dx)
    mx = (p_from[0] + p_to[0]) // 2
    my = (p_from[1] + p_to[1]) // 2

    size = 6
    tip = (mx + int(math.cos(ang) * size), my + int(math.sin(ang) * size))
    p1 = (mx + int(math.cos(ang + 2.45) * size), my + int(math.sin(ang + 2.45) * size))
    p2 = (mx + int(math.cos(ang - 2.45) * size), my + int(math.sin(ang - 2.45) * size))
    pygame.draw.polygon(surf, arrow_color, [tip, p1, p2])


def draw_node_capsule(surf, rect, num, name, is_first=False, is_last=False, custom_col=None):
    """Draws an individual milestone node along the road map."""
    border_col = custom_col or ((60, 220, 130) if is_last else ((255, 215, 80) if is_first else (175, 55, 140)))
    bg_col = (48, 14, 58) if is_first else ((22, 42, 32) if is_last else (38, 10, 48))

    pygame.draw.rect(surf, bg_col, rect, border_radius=14)
    pygame.draw.rect(surf, border_col, rect, width=2, border_radius=14)

    txt = font_map.render(f"{num}. {name.upper()}", True, (255, 255, 255))
    surf.blit(txt, txt.get_rect(center=rect.center))


def draw_roadmap(surf, rx, ry, rw, route, theme_color):
    """Renders an unbroken S-curve progression roadmap with clean aligned vector connections."""
    modes = [m for m, _ in route]
    n = len(modes)

    node_w, node_h = 78, 30
    gap = (rw - 3 * node_w) // 2
    cols = [rx + i * (node_w + gap) for i in range(3)]

    if n <= 3:
        row_y = ry + 25
        for i, m in enumerate(modes):
            r = pygame.Rect(cols[i], row_y, node_w, node_h)
            draw_node_capsule(surf, r, i + 1, m, is_first=(i == 0), is_last=(i == n - 1), custom_col=theme_color if i == 0 else None)
            if i < n - 1:
                p_start = (cols[i] + node_w + 2, row_y + node_h // 2)
                p_end = (cols[i + 1] - 2, row_y + node_h // 2)
                draw_road_arrow(surf, p_start, p_end)

    else:
        row1_y = ry + 12
        row2_y = ry + 72

        for i in range(3):
            r = pygame.Rect(cols[i], row1_y, node_w, node_h)
            draw_node_capsule(surf, r, i + 1, modes[i], is_first=(i == 0), custom_col=theme_color if i == 0 else None)
            if i < 2:
                p_start = (cols[i] + node_w + 2, row1_y + node_h // 2)
                p_end = (cols[i + 1] - 2, row1_y + node_h // 2)
                draw_road_arrow(surf, p_start, p_end)

        p_down_start = (cols[2] + node_w // 2, row1_y + node_h + 2)
        p_down_end = (cols[2] + node_w // 2, row2_y - 2)
        draw_road_arrow(surf, p_down_start, p_down_end)

        if n == 5:
            r3 = pygame.Rect(cols[2], row2_y, node_w, node_h)
            draw_node_capsule(surf, r3, 4, modes[3])

            r4 = pygame.Rect(cols[1], row2_y, node_w, node_h)
            draw_node_capsule(surf, r4, 5, modes[4], is_last=True)

            p_l1_start = (cols[2] - 2, row2_y + node_h // 2)
            p_l1_end = (cols[1] + node_w + 2, row2_y + node_h // 2)
            draw_road_arrow(surf, p_l1_start, p_l1_end)

        elif n == 6:
            r3 = pygame.Rect(cols[2], row2_y, node_w, node_h)
            draw_node_capsule(surf, r3, 4, modes[3])

            r4 = pygame.Rect(cols[1], row2_y, node_w, node_h)
            draw_node_capsule(surf, r4, 5, modes[4])

            r5 = pygame.Rect(cols[0], row2_y, node_w, node_h)
            draw_node_capsule(surf, r5, 6, modes[5], is_last=True)

            p_l1_start = (cols[2] - 2, row2_y + node_h // 2)
            p_l1_end = (cols[1] + node_w + 2, row2_y + node_h // 2)
            draw_road_arrow(surf, p_l1_start, p_l1_end)

            p_l2_start = (cols[1] - 2, row2_y + node_h // 2)
            p_l2_end = (cols[0] + node_w + 2, row2_y + node_h // 2)
            draw_road_arrow(surf, p_l2_start, p_l2_end)


def main():
    global attempts, shake_timer, shake_mag, wave_trail

    stars = [
        {"x": random.randint(0, W), "y": random.randint(0, H), "speed": random.uniform(0.4, 1.5),
         "rad": random.uniform(1.2, 2.8), "phase": random.uniform(0, math.pi * 2),
         "color": random.choice([(255, 140, 215), (230, 110, 255), (255, 200, 245), (255, 255, 255)])}
        for _ in range(50)
    ]
    menu_particles = [
        {"x": random.randint(0, W), "y": random.randint(0, H), "speed": random.uniform(0.6, 2.0),
         "rad": random.uniform(1.8, 3.8),
         "color": random.choice([(255, 90, 190), (195, 80, 255), (255, 170, 235), (255, 230, 130)])}
        for _ in range(40)
    ]

    menu_cube_rot, menu_wave_t = 0.0, 0.0
    scene, g, menu_scroll, menu_time, running, paused = "main_menu", None, 0.0, 0, True, False

    go_frame = 0
    go_fade_alpha = 0
    go_particles = [
        {
            "x": random.randint(0, W), "y": random.randint(0, H),
            "speed": random.uniform(0.4, 1.4),
            "dx": random.uniform(-0.3, 0.3),
            "rad": random.randint(1, 3),
            "color": random.choice([
                (255, 80, 200), (195, 60, 255), (255, 160, 235), (255, 240, 130)
            ])
        }
        for _ in range(55)
    ]

    # Rising celebration confetti particles for level complete
    lc_particles = [
        {
            "x": random.randint(0, W), "y": random.randint(0, H),
            "speed": random.uniform(0.7, 2.2),
            "dx": random.uniform(-0.5, 0.5),
            "rad": random.randint(2, 4),
            "color": random.choice([
                (80, 255, 160), (60, 220, 255), (255, 225, 90), (255, 255, 255)
            ])
        }
        for _ in range(60)
    ]

    btn_w, btn_h, btn_gap = 450, 64, 11
    menu_dy = 100
    btn_start_y = 216 + menu_dy
    menu_btn_rects = [pygame.Rect(W // 2 - btn_w // 2, btn_start_y + i * (btn_h + btn_gap), btn_w, btn_h) for i in range(3)]
    menu_btn_data = [
        ("START ADVENTURE", "CHOOSE FROM 3 CHALLENGE TIERS", (60, 220, 130), "[ 1 ]"),
        ("HOW TO PLAY", "TACTICAL MECHANICS & CONTROLS", (50, 180, 255), "[ 2 ]"),
        ("EXIT", "QUIT DASH OUT", (255, 70, 70), "[ ESC ]"),
    ]
    selected_menu_btn = 0

    card_w, card_h, card_spacing = 360, 420, 35
    card_rects = [pygame.Rect(75 + i * (card_w + card_spacing), 160, card_w, card_h) for i in range(3)]
    level_back_btn_rect = pygame.Rect(75, 40, 190, 42)
    sub_back_btn_rect = pygame.Rect(W // 2 - 110, 640, 220, 46)

    go_btn_data = [
        ("RESTART", "[ R ]", (60, 220, 130)),
        ("MENU",    "[ M ]", (50, 180, 255)),
        ("EXIT",    "[ Q ]", (255, 95, 135)),
    ]
    go_btn_rects = [pygame.Rect(W // 2 - 395 + i * 270, 490, 250, 54) for i in range(3)]

    center_shield = pygame.Surface((630, 460), pygame.SRCALPHA)
    pygame.draw.rect(center_shield, (35, 10, 45, 230), (0, 0, 630, 460), border_radius=24)
    pygame.draw.rect(center_shield, (235, 75, 175, 180), (0, 0, 630, 460), width=2, border_radius=24)

    while running:
        pressed_now = False
        action_triggered = False
        menu_time += 1
        pulse_val = (math.sin(menu_time * 0.08) + 1.0) * 0.5

        cur_win_w, cur_win_h = window.get_size()
        scale_x = W / max(1, cur_win_w)
        scale_y = H / max(1, cur_win_h)
        mx = pygame.mouse.get_pos()[0] * scale_x
        my = pygame.mouse.get_pos()[1] * scale_y

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                k = event.key
                if scene == "main_menu":
                    if k == pygame.K_ESCAPE: running = False
                    elif k in (pygame.K_UP, pygame.K_w):
                        selected_menu_btn = (selected_menu_btn - 1) % len(menu_btn_rects)
                        play_sfx("click")
                    elif k in (pygame.K_DOWN, pygame.K_s):
                        selected_menu_btn = (selected_menu_btn + 1) % len(menu_btn_rects)
                        play_sfx("click")
                    elif k in (pygame.K_RETURN, pygame.K_SPACE):
                        play_sfx("click")
                        if selected_menu_btn == 0: scene = "level_select"
                        elif selected_menu_btn == 1: scene = "how_to_play"
                        elif selected_menu_btn == 2: running = False
                    elif k == pygame.K_1: play_sfx("click"); scene = "level_select"
                    elif k == pygame.K_2: play_sfx("click"); scene = "how_to_play"
                    elif k in (pygame.K_3, pygame.K_q): running = False
                elif scene == "level_select":
                    if k in (pygame.K_ESCAPE, pygame.K_m, pygame.K_BACKSPACE):
                        play_sfx("click"); scene = "main_menu"
                    elif k in (pygame.K_1, pygame.K_2, pygame.K_3):
                        play_sfx("click")
                        g = begin_game({pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}[k])
                        scene = "play"
                elif scene in ("how_to_play", "credits"):
                    if k in (pygame.K_ESCAPE, pygame.K_m, pygame.K_BACKSPACE, pygame.K_SPACE, pygame.K_RETURN):
                        play_sfx("click"); scene = "main_menu"
                elif scene == "play":
                    if k == pygame.K_p: paused = not paused
                    elif k in (pygame.K_ESCAPE, pygame.K_m): scene = "level_select"
                    elif k == pygame.K_r:
                        attempts += 1
                        g = begin_game(g["level"])
                        paused = False
                    elif k in (pygame.K_SPACE, pygame.K_UP, pygame.K_w) and not paused:
                        pressed_now = True
                        action_triggered = True
                elif scene == "game_over":
                    if go_fade_alpha >= 255:
                        if k in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                            play_sfx("click")
                            attempts += 1
                            g = begin_game(g["level"])
                            scene = "play"
                        elif k in (pygame.K_ESCAPE, pygame.K_m):
                            play_sfx("click"); scene = "level_select"
                        elif k == pygame.K_q:
                            running = False
                elif scene == "level_complete":
                    if go_fade_alpha >= 255:
                        actions = lc_actions(g["level"])
                        if k in (pygame.K_n, pygame.K_SPACE, pygame.K_RETURN) and "next" in actions:
                            play_sfx("click")
                            attempts = 1
                            g = begin_game(g["level"] + 1)
                            scene = "play"
                        elif k == pygame.K_r:
                            play_sfx("click")
                            attempts = 1
                            g = begin_game(g["level"])
                            scene = "play"
                        elif k in (pygame.K_m, pygame.K_ESCAPE):
                            play_sfx("click"); scene = "level_select"
                        elif k == pygame.K_q and "exit" in actions:
                            running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if scene == "main_menu":
                    for i, r in enumerate(menu_btn_rects):
                        if r.collidepoint(mx, my):
                            play_sfx("click")
                            if i == 0: scene = "level_select"
                            elif i == 1: scene = "how_to_play"
                            elif i == 2: running = False
                elif scene == "level_select":
                    if level_back_btn_rect.collidepoint(mx, my):
                        play_sfx("click"); scene = "main_menu"
                    else:
                        for i, r in enumerate(card_rects):
                            if r.collidepoint(mx, my):
                                play_sfx("click"); g = begin_game(i); scene = "play"
                elif scene in ("how_to_play", "credits"):
                    if sub_back_btn_rect.collidepoint(mx, my):
                        play_sfx("click"); scene = "main_menu"
                elif scene == "play" and not paused:
                    pressed_now = True
                    action_triggered = True
                elif scene == "game_over":
                    if go_fade_alpha >= 255:
                        for i, r in enumerate(go_btn_rects):
                            if r.collidepoint(mx, my):
                                play_sfx("click")
                                if i == 0:
                                    attempts += 1
                                    g = begin_game(g["level"])
                                    scene = "play"
                                elif i == 1:
                                    scene = "level_select"
                                elif i == 2:
                                    running = False
                elif scene == "level_complete":
                    if go_fade_alpha >= 255:
                        actions = lc_actions(g["level"])
                        for i, act in enumerate(actions):
                            if go_btn_rects[i].collidepoint(mx, my):
                                play_sfx("click")
                                if act == "next":
                                    attempts = 1
                                    g = begin_game(g["level"] + 1)
                                    scene = "play"
                                elif act == "replay":
                                    attempts = 1
                                    g = begin_game(g["level"])
                                    scene = "play"
                                elif act == "menu":
                                    scene = "level_select"
                                elif act == "exit":
                                    running = False

        if scene == "play" and not paused:
            lv, route, speed, mode = LEVELS[g["level"]], LEVELS[g["level"]]["route"], LEVELS[g["level"]]["speed"], g["mode"]
            half_h = player_imgs[mode].get_height() / 2

            g["input_buffer"] = 8 if action_triggered else max(0, g["input_buffer"] - 1)

            # 1. CUBE: Jump Runner (floor jump)
            if mode == "cube":
                keys = pygame.key.get_pressed()
                held = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w] or pygame.mouse.get_pressed()[0]
                if g["on_surface"] and (held or g["input_buffer"] > 0):
                    g["vel"], g["on_surface"], g["input_buffer"] = -23.0, False, 0
                    spawn_particles(PX, FLOOR - 4, count=6, ptype="dust")
                    play_sfx("jump")
                g["vel"] += 1.05
                g["y"] += g["vel"]
                if g["y"] + half_h >= FLOOR:
                    g["y"], g["vel"], g["on_surface"] = FLOOR - half_h, 0.0, True
                    g["angle"] = round(g["angle"] / 90) * 90
                    if random.random() < 0.3:
                        spawn_particles(PX - 15, FLOOR - 4, count=2, ptype="dust")
                else:
                    g["on_surface"], g["angle"] = False, g["angle"] - 7.5
                if g["y"] - half_h < CEILING:
                    g["y"], g["vel"] = CEILING + half_h, max(g["vel"], 0)

            # 2. ROCKET: Flappy Bird Style
            elif mode == "rocket":
                if pressed_now or (action_triggered and g["input_buffer"] > 0):
                    g["vel"] = -10.5
                    g["input_buffer"] = 0
                    spawn_particles(PX - 55, g["y"], count=5, ptype="thrust")
                    play_sfx("flap")

                g["vel"] = min(11.0, g["vel"] + 0.72)
                g["y"] += g["vel"]
                g["y"] = max(CEILING + half_h, min(FLOOR - half_h, g["y"]))
                g["angle"] = max(-35, min(35, -g["vel"] * 3.5))

                if random.random() < 0.25:
                    spawn_particles(PX - 50, g["y"], count=1, ptype="thrust")

            # 3. WAVE: Direction-Toggle Style
            elif mode == "wave":
                if pressed_now or (action_triggered and g["input_buffer"] > 0):
                    g["wave_dir"] *= -1
                    g["input_buffer"] = 0
                    play_sfx("click")

                wave_spd = 9.0
                g["y"] += g["wave_dir"] * wave_spd
                g["y"] = max(CEILING + half_h, min(FLOOR - half_h, g["y"]))
                g["angle"] = 40 if g["wave_dir"] < 0 else -40

                wave_trail.append((PX, g["y"]))
                if len(wave_trail) > 28:
                    wave_trail.pop(0)

            # 4. BALL: Invert Gravity
            elif mode == "ball":
                if g["on_surface"] and (pressed_now or g["input_buffer"] > 0):
                    g["grav"] *= -1
                    g["on_surface"], g["input_buffer"] = False, 0
                    spawn_particles(PX, g["y"], count=8, ptype="dust")
                    play_sfx("flip")
                g["vel"] = max(-16, min(16, g["vel"] + 1.0 * g["grav"]))
                g["y"] += g["vel"]
                if g["y"] + half_h >= FLOOR:
                    g["y"], g["vel"], g["on_surface"] = FLOOR - half_h, 0.0, (g["grav"] == 1)
                elif g["y"] - half_h <= CEILING:
                    g["y"], g["vel"], g["on_surface"] = CEILING + half_h, 0.0, (g["grav"] == -1)
                else:
                    g["on_surface"] = False
                g["angle"] -= 9 * g["grav"]

            g["frames"] += 1
            if not g["waiting"] and not g["finishing"]:
                g["seg_t"] += 1
                g["spawn_cd"] -= 1
                if g["seg_t"] >= route[g["seg"]][1]:
                    if g["spawn_cd"] <= 0:
                        if g["seg"] + 1 < len(route):
                            portals.add(Portal(route[g["seg"] + 1][0], speed, g["mode"] == "cube"))
                            g["waiting"] = True
                        else:
                            g["finishing"] = True
                elif g["spawn_cd"] <= 0:
                    spawn_obstacle(g)

            obstacles.update()
            portals.update()
            g["bg_x"] += speed * 0.35
            g["strip_x"] += speed
            wave_trail = [(x - speed, y) for x, y in wave_trail if x - speed > 0]

            base_img = player_imgs[g["mode"]]
            p_surf = pygame.transform.rotate(base_img, g["angle"]) if g["mode"] in ("cube", "ball", "rocket", "wave") else base_img
            p_rect = p_surf.get_rect(center=(PX, int(g["y"])))
            p_mask = pygame.mask.from_surface(p_surf, 40)

            for ob in obstacles:
                if p_mask.overlap(ob.mask, (ob.rect.x - p_rect.x, ob.rect.y - p_rect.y)):
                    scene = "game_over"
                    go_frame = 0
                    go_fade_alpha = 0
                    play_sfx("explode")
                    add_shake(18)
                    spawn_particles(PX, g["y"], count=50, ptype="explosion")
                    total = sum(n for _, n in lv["route"])
                    done = sum(n for _, n in lv["route"][:g["seg"]]) + g["seg_t"]
                    best_progress[g["level"]] = max(best_progress[g["level"]], min(100, int((done / total) * 100)))
                    break

            for p in portals:
                if p_rect.colliderect(p.hit):
                    set_mode(g, p.mode)
                    p.kill()
                    g["seg"] += 1
                    g["seg_t"] = 0
                    g["waiting"] = False
                    g["spawn_cd"] = 110

            if g["finishing"] and len(obstacles) == 0:
                g["end_t"] += 1
                if g["end_t"] > 45:
                    scene = "level_complete"
                    go_frame = 0
                    go_fade_alpha = 0
                    play_sfx("win")
                    best_progress[g["level"]] = 100

        elif scene in ("main_menu", "level_select", "how_to_play", "credits"):
            menu_scroll += 2.8
            menu_cube_rot = (menu_cube_rot + 3.0) % 360
            menu_wave_t += 0.06

        canvas.fill((25, 6, 32))

        for st in stars:
            st["x"] -= st["speed"]
            if st["x"] < 0:
                st["x"], st["y"] = W, random.randint(0, H)
            twinkle = 0.65 + 0.35 * math.sin(menu_time * 0.05 + st["phase"])
            col = tuple(min(255, int(c * twinkle)) for c in st["color"])
            pygame.draw.circle(canvas, col, (int(st["x"]), int(st["y"])), max(1, int(st["rad"])))

        if scene == "main_menu":
            draw_world(LEVELS[0], menu_scroll * 0.4, menu_scroll * 1.0)
            canvas.blit(pink_purple_overlay, (0, 0))

            for mp in menu_particles:
                mp["y"] -= mp["speed"]
                if mp["y"] < 0:
                    mp["y"], mp["x"] = H, random.randint(0, W)
                pygame.draw.circle(canvas, mp["color"], (int(mp["x"]), int(mp["y"])), int(mp["rad"]))

            # Live preview animated runners
            live_cube_y = FLOOR - 44 - abs(int(math.sin(menu_time * 0.08) * 90))
            dec_cube = pygame.transform.rotate(player_imgs["cube"], -menu_time * 5.0)
            canvas.blit(dec_cube, dec_cube.get_rect(center=(180, live_cube_y)))

            live_rocket_y = CEILING + 100 + int(math.sin(menu_time * 0.05) * 45)
            dec_rocket = pygame.transform.rotate(player_imgs["rocket"], -int(math.cos(menu_time * 0.05) * 14))
            canvas.blit(dec_rocket, dec_rocket.get_rect(center=(W - 190, live_rocket_y)))

            if random.random() < 0.35:
                spawn_particles(W - 240, live_rocket_y, count=1, ptype="thrust")

            canvas.blit(portal_imgs["cube"], portal_imgs["cube"].get_rect(center=(40, (CEILING + FLOOR) // 2)))
            canvas.blit(portal_imgs["wave"], portal_imgs["wave"].get_rect(center=(W - 40, (CEILING + FLOOR) // 2)))

            update_draw_particles(canvas)

            # Center Card Container
            canvas.blit(center_shield, (W // 2 - 315, 30 + menu_dy))
            draw_badge(canvas, W // 2, 45 + menu_dy, pulse_val)

            t_surf = font_title.render("DASH OUT!", True, (255, 245, 255))
            canvas.blit(t_surf, t_surf.get_rect(center=(W // 2, 88 + menu_dy)))

            sub_surf = font_sub.render("THINK  |  REACT  |  SURVIVE", True, (255, 225, 130))
            sub_rect = sub_surf.get_rect(center=(W // 2, 134 + menu_dy))
            canvas.blit(sub_surf, sub_rect)

            pygame.draw.line(canvas, (255, 110, 200), (sub_rect.left - 85, 134 + menu_dy), (sub_rect.left - 15, 134 + menu_dy), 2)
            pygame.draw.line(canvas, (255, 110, 200), (sub_rect.right + 15, 134 + menu_dy), (sub_rect.right + 85, 134 + menu_dy), 2)

            desc_surf = font_desc.render("Dash through the sectors. Time your moves.", True, (255, 225, 245))
            canvas.blit(desc_surf, desc_surf.get_rect(center=(W // 2, 168 + menu_dy)))

            # Menu Buttons
            for i, r in enumerate(menu_btn_rects):
                hovered = r.collidepoint(mx, my)
                if hovered and selected_menu_btn != i:
                    selected_menu_btn = i
                    play_sfx("click")
                name, sub, th_col, key_tag = menu_btn_data[i]
                draw_btn(canvas, r, name, sub, hovered, (selected_menu_btn == i), th_col, pulse_val, key_tag)

            # Bottom Hint Bar
            pygame.draw.rect(canvas, (40, 12, 52), (W // 2 - 420, 646, 840, 42), border_radius=21)
            pygame.draw.rect(canvas, (200, 75, 160), (W // 2 - 420, 646, 840, 42), width=2, border_radius=21)
            hint_txt = font_small.render("SPACE / UP / CLICK = ACTION   |   1 - 2 = SELECT   |   ESC = QUIT", True, (255, 235, 250))
            canvas.blit(hint_txt, hint_txt.get_rect(center=(W // 2, 667)))

        elif scene == "level_select":
            draw_world(LEVELS[0], menu_scroll * 0.35, menu_scroll)
            canvas.blit(pink_purple_overlay, (0, 0))

            for mp in menu_particles:
                mp["y"] -= mp["speed"]
                if mp["y"] < 0: mp["y"], mp["x"] = H, random.randint(0, W)
                pygame.draw.circle(canvas, mp["color"], (int(mp["x"]), int(mp["y"])), int(mp["rad"]))

            back_hov = level_back_btn_rect.collidepoint(mx, my)
            pygame.draw.rect(canvas, (75, 22, 85) if back_hov else (42, 12, 50), level_back_btn_rect, border_radius=10)
            pygame.draw.rect(canvas, (255, 110, 210) if back_hov else (145, 40, 120), level_back_btn_rect, width=2, border_radius=10)
            back_lbl = font_small.render("< MAIN MENU [ESC]", True, (255, 255, 255) if back_hov else (255, 205, 240))
            canvas.blit(back_lbl, back_lbl.get_rect(center=level_back_btn_rect.center))

            title_clean = font_title.render("SELECT MISSION", True, (255, 220, 130))
            canvas.blit(title_clean, title_clean.get_rect(center=(W // 2, 54)))

            sub_title = font_sub.render("CHOOSE YOUR CHALLENGE TIER", True, (255, 195, 240))
            canvas.blit(sub_title, sub_title.get_rect(center=(W // 2, 100)))

            for i, r in enumerate(card_rects):
                hovered = r.collidepoint(mx, my)
                cy = r.y + (-6 if hovered else 0)
                card_r = pygame.Rect(r.x, cy, r.w, r.h)

                pygame.draw.rect(canvas, (55, 16, 68) if hovered else (38, 10, 48), card_r, border_radius=18)
                pygame.draw.rect(canvas, LEVELS[i]["diff_color"] if hovered else (125, 40, 110), card_r, width=3 if hovered else 2, border_radius=18)

                diff_r = pygame.Rect(r.x + 20, cy + 20, 96, 26)
                pygame.draw.rect(canvas, LEVELS[i]["diff_color"], diff_r, width=2, border_radius=13)
                diff_txt = font_small.render(LEVELS[i]["difficulty"], True, LEVELS[i]["diff_color"])
                canvas.blit(diff_txt, diff_txt.get_rect(center=diff_r.center))

                bp = best_progress[i]
                bp_str = f"CLEAR {bp}%" if bp == 100 else (f"BEST {bp}%" if bp > 0 else f"SPEED {LEVELS[i]['speed']:.1f}x")
                spd_txt = font_small.render(bp_str, True, (255, 225, 130) if bp > 0 else (255, 195, 235))
                canvas.blit(spd_txt, (r.right - spd_txt.get_width() - 20, cy + 24))

                canvas.blit(font_card.render(LEVELS[i]["name"].upper(), True, (255, 255, 255)), (r.x + 20, cy + 62))
                canvas.blit(font_small.render(LEVELS[i]["sub"].upper(), True, (255, 190, 235)), (r.x + 20, cy + 94))

                map_hdr = font_tiny.render("MISSION ROADMAP:", True, (255, 215, 245))
                canvas.blit(map_hdr, (r.x + 20, cy + 130))

                draw_roadmap(canvas, r.x + 20, cy + 155, r.w - 40, LEVELS[i]["route"], LEVELS[i]["diff_color"])

                btn_rect = pygame.Rect(r.x + 20, cy + r.h - 62, r.w - 40, 48)
                pygame.draw.rect(canvas, LEVELS[i]["diff_color"] if hovered else (70, 20, 78), btn_rect, border_radius=12)
                btn_lbl = font_card.render(f"LAUNCH [ {i + 1} ]", True, (15, 3, 20) if hovered else (255, 240, 250))
                canvas.blit(btn_lbl, btn_lbl.get_rect(center=btn_rect.center))

            pygame.draw.rect(canvas, (40, 12, 52), (W // 2 - 370, 646, 740, 44), border_radius=22)
            pygame.draw.rect(canvas, (200, 75, 160), (W // 2 - 370, 646, 740, 44), width=2, border_radius=22)
            hint_txt = font_small.render("SPACE / UP / CLICK = ACTION   |   1, 2, 3 = SELECT LEVEL   |   ESC = BACK", True, (255, 230, 245))
            canvas.blit(hint_txt, hint_txt.get_rect(center=(W // 2, 668)))

        elif scene == "how_to_play":
            draw_world(LEVELS[0], menu_scroll * 0.35, menu_scroll)
            canvas.blit(pink_purple_overlay, (0, 0))

            panel_w, panel_h, px, py = 1060, 580, W // 2 - 530, 35
            pygame.draw.rect(canvas, (38, 10, 48), (px, py, panel_w, panel_h), border_radius=20)
            pygame.draw.rect(canvas, (255, 110, 210), (px, py, panel_w, panel_h), width=2, border_radius=20)

            draw_badge(canvas, px + 50, py + 42, pulse_val)
            canvas.blit(font_card.render("HOW TO PLAY - CHALLENGES", True, (255, 255, 255)), (px + 95, py + 26))
            canvas.blit(font_tiny.render("MASTER MULTI-VECTOR COGNITIVE REACTION & TIMING ACROSS ALL 3 TIERS", True, (255, 185, 235)), (px + 95, py + 58))

            tier_data = [
                ("LEVEL 1 - FOREST OUTPOST", (60, 220, 130), "Dino Run (Cube) + Flappy Thruster (Rocket)",
                 ["- Jump spikes & falling bombs. Tap action in rocket mode like Flappy Bird to maintain altitude.", "- Focus on steady rhythmic tapping and rapid hazard anticipation."]),
                ("LEVEL 2 - CYBER VAULT", (50, 180, 255), "Dino Run + Flappy Thruster + Gravity Flip (Ball)",
                 ["- Tap action when grounded to instantly INVERT GRAVITY to the ceiling.", "- Master ceiling-to-floor inverted navigation while dodging vertical spark orbs."]),
                ("LEVEL 3 - CENTRAL HQ", (255, 65, 120), "Dino Run + Flappy Thruster + Gravity Flip + Vector Wave",
                 ["- Tap action in Wave mode to instantly FLIP diagonal direction (upward <-> downward).", "- Extreme velocity, razor saw corridors, and rapid portal vector shifts!"]),
            ]
            card_y = py + 98
            for t_title, t_col, t_modes, lines in tier_data:
                c_rect = pygame.Rect(px + 30, card_y, panel_w - 60, 106)
                pygame.draw.rect(canvas, (52, 15, 62), c_rect, border_radius=12)
                pygame.draw.rect(canvas, t_col, c_rect, width=2, border_radius=12)
                canvas.blit(font_card.render(t_title, True, t_col), (px + 48, card_y + 10))
                canvas.blit(font_small.render(t_modes, True, (255, 225, 130)), (px + 48, card_y + 38))
                for li, line in enumerate(lines):
                    canvas.blit(font_tiny.render(line, True, (255, 230, 245)), (px + 48, card_y + 64 + li * 18))
                card_y += 118

            ctrl_r = pygame.Rect(px + 30, card_y, panel_w - 60, 72)
            pygame.draw.rect(canvas, (55, 18, 68), ctrl_r, border_radius=12)
            pygame.draw.rect(canvas, (180, 55, 150), ctrl_r, width=1, border_radius=12)
            canvas.blit(font_small.render("SPACE -> Action / Tap Flap / Wave Flip   |   CLICK -> Action / Select   |   ESC -> Back", True, (255, 255, 255)), (px + 48, card_y + 12))
            canvas.blit(font_small.render("P = Tactical Pause   |   R = Quick Restart Failure   |   M = Level Select", True, (255, 185, 235)), (px + 48, card_y + 40))

            back_hov = sub_back_btn_rect.collidepoint(mx, my)
            pygame.draw.rect(canvas, (75, 22, 85) if back_hov else (45, 14, 52), sub_back_btn_rect, border_radius=12)
            pygame.draw.rect(canvas, (255, 110, 210) if back_hov else (145, 45, 125), sub_back_btn_rect, width=2, border_radius=12)
            b_lbl = font_card.render("< BACK [ESC]", True, (255, 255, 255) if back_hov else (255, 210, 240))
            canvas.blit(b_lbl, b_lbl.get_rect(center=sub_back_btn_rect.center))

        elif scene == "credits":
            draw_world(LEVELS[0], menu_scroll * 0.35, menu_scroll)
            canvas.blit(pink_purple_overlay, (0, 0))

            panel_w, panel_h, px, py = 920, 560, W // 2 - 460, 45
            pygame.draw.rect(canvas, (38, 10, 48), (px, py, panel_w, panel_h), border_radius=20)
            pygame.draw.rect(canvas, (255, 100, 200), (px, py, panel_w, panel_h), width=2, border_radius=20)

            draw_badge(canvas, px + 50, py + 48, pulse_val)
            canvas.blit(font_card.render("DASH OUT!", True, (255, 255, 255)), (px + 95, py + 28))
            canvas.blit(font_tiny.render("A PYGAME SPEED RUNNER - DEVELOPED BY TEAM ROCKET", True, (255, 175, 235)), (px + 95, py + 62))

            credits_list = [
                ("TITLE", "DASH OUT!"), ("DEVELOPED BY", "TEAM ROCKET"),
                ("TECHNOLOGIES", "PYTHON 3 & PYGAME FRAMEWORK"), ("AUDIO ENGINE", "PROCEDURAL REAL-TIME SYNTHESIZER (NUMPY)"),
                ("VISUAL SUITE", "PINK & PURPLE GRADIENT DESIGN & ROADMAP PIPELINES"),
                ("GAMEPLAY MODES", "DINO RUNNER - ROCKET FLIGHT - GRAVITY BALL - SPACE WAVE"),
                ("STATUS", "SYSTEM OPERATIONAL - READY TO DASH"),
            ]
            entry_y = py + 112
            for label, val in credits_list:
                row_r = pygame.Rect(px + 30, entry_y, panel_w - 60, 46)
                pygame.draw.rect(canvas, (52, 16, 64), row_r, border_radius=8)
                pygame.draw.rect(canvas, (140, 42, 120), row_r, width=1, border_radius=8)
                canvas.blit(font_small.render(label, True, (255, 165, 230)), (px + 50, entry_y + 13))
                canvas.blit(font_small.render(val, True, (255, 245, 255)), (px + 270, entry_y + 13))
                entry_y += 54

            back_hov = sub_back_btn_rect.collidepoint(mx, my)
            pygame.draw.rect(canvas, (75, 22, 85) if back_hov else (45, 14, 52), sub_back_btn_rect, border_radius=12)
            pygame.draw.rect(canvas, (255, 100, 200) if back_hov else (145, 45, 125), sub_back_btn_rect, width=2, border_radius=12)
            b_lbl = font_card.render("< BACK [ESC]", True, (255, 255, 255) if back_hov else (255, 210, 240))
            canvas.blit(b_lbl, b_lbl.get_rect(center=sub_back_btn_rect.center))

        else:
            lv = LEVELS[g["level"]]
            draw_world(lv, g["bg_x"], g["strip_x"])

            if g["mode"] == "wave" and len(wave_trail) > 1:
                for idx in range(len(wave_trail) - 1):
                    prog = idx / len(wave_trail)
                    trail_color = (int(70 + 185 * prog), int(220 + 35 * prog), 255)
                    pygame.draw.line(canvas, trail_color, wave_trail[idx], wave_trail[idx + 1], int(2 + prog * 6))

            portals.draw(canvas)
            obstacles.draw(canvas)
            update_draw_particles(canvas)

            if scene != "dead":
                base_img = player_imgs[g["mode"]]
                p_surf = pygame.transform.rotate(base_img, g["angle"]) if g["mode"] in ("cube", "ball", "rocket", "wave") else base_img
                canvas.blit(p_surf, p_surf.get_rect(center=(PX, int(g["y"]))))

            total = sum(n for _, n in lv["route"])
            done = sum(n for _, n in lv["route"][:g["seg"]]) + g["seg_t"]
            pct = min(100, int((done / total) * 100))

            bx, by = W // 2 - 220, 28
            pygame.draw.rect(canvas, (10, 12, 18), (bx - 2, by - 2, 444, 20), border_radius=8)
            pygame.draw.rect(canvas, (40, 50, 68), (bx, by, 440, 16), border_radius=6)
            fill_w = int(440 * (pct / 100))
            if fill_w > 0:
                pygame.draw.rect(canvas, (60, 220, 110), (bx, by, fill_w, 16), border_radius=6)
                pygame.draw.rect(canvas, (160, 255, 180), (bx, by, fill_w, 4), border_radius=6)

            canvas.blit(font_hud.render(f"{pct}%", True, (255, 255, 255)), (bx + 454, by - 8))
            canvas.blit(font_card.render(f"{lv['name']}", True, (255, 255, 255)), (30, 20))
            canvas.blit(font_small.render(f"ATTEMPT {attempts}   |   MODE: {g['mode'].upper()}", True, (255, 215, 70)), (30, 60))

            if paused:
                alpha_surf.fill((0, 0, 0, 175))
                canvas.blit(alpha_surf, (0, 0))
                t1 = font_big.render("PAUSED", True, (255, 215, 70))
                canvas.blit(t1, t1.get_rect(center=(W // 2, H // 2 - 35)))
                t2 = font_card.render("Press P to Resume   |   M / ESC for Level Select", True, (255, 255, 255))
                canvas.blit(t2, t2.get_rect(center=(W // 2, H // 2 + 35)))

        
        # GAME OVER scene
        if scene == "game_over":
            go_frame += 1
            go_fade_alpha = min(255, go_fade_alpha + 7)

            go_surf = pygame.Surface((W, H))
            draw_game_over_screen(go_surf, go_frame, go_particles)

            if go_frame < 12:
                shift = random.randint(-6, 6)
                glitch_strip_h = random.randint(18, 60)
                glitch_y = random.randint(0, H - glitch_strip_h)
                strip = go_surf.subsurface((0, glitch_y, W, glitch_strip_h)).copy()
                go_surf.blit(strip, (shift, glitch_y))

            go_surf.set_alpha(go_fade_alpha)
            canvas.blit(go_surf, (0, 0))

            if go_fade_alpha >= 255:
                for i, r in enumerate(go_btn_rects):
                    label, tag, col = go_btn_data[i]
                    draw_btn(canvas, r, label, "", r.collidepoint(mx, my), False, col, pulse_val, tag)

        
        # LEVEL COMPLETE scene
        
        if scene == "level_complete":
            go_frame += 1
            go_fade_alpha = min(255, go_fade_alpha + 7)

            lc_surf = pygame.Surface((W, H))
            is_final = (g["level"] + 1 >= len(LEVELS))
            draw_level_complete_screen(lc_surf, go_frame, lc_particles, LEVELS[g["level"]]["name"], is_final)
            lc_surf.set_alpha(go_fade_alpha)
            canvas.blit(lc_surf, (0, 0))

            if go_fade_alpha >= 255:
                for i, act in enumerate(lc_actions(g["level"])):
                    label, tag, col = LC_BUTTONS[act]
                    r = go_btn_rects[i]
                    draw_btn(canvas, r, label, "", r.collidepoint(mx, my), False, col, pulse_val, tag)

        shake_offset_x = random.randint(-shake_mag, shake_mag) if shake_timer > 0 else 0
        shake_offset_y = random.randint(-shake_mag, shake_mag) if shake_timer > 0 else 0
        if shake_timer > 0:
            shake_timer -= 1
            shake_mag = int(shake_mag * 0.88)

        cur_win_w, cur_win_h = window.get_size()
        scaled_view = pygame.transform.smoothscale(canvas, (cur_win_w, cur_win_h))
        window.blit(scaled_view, (shake_offset_x, shake_offset_y))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()