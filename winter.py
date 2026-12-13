import pygame
import random
import math
import time

# ==========================================
# WINTER TO SPRING - COMPLETE ANIMATION
# ==========================================

pygame.init()

WIDTH = 1000
HEIGHT = 800
FPS = 60
TOTAL_TIME = 10

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Winter to Spring | Python Generative Art")

clock = pygame.time.Clock()

# Fonts
title_font = pygame.font.SysFont("arial", 35, bold=True)
subtitle_font = pygame.font.SysFont("arial", 15)
info_font = pygame.font.SysFont("arial", 17, bold=True)

# Colors
BG = (17, 10, 30)
WINTER = (220, 225, 245)
PINK = (255, 160, 205)
WHITE = (255, 255, 255)

random.seed(42)

# ==========================================
# BACKGROUND STARS
# ==========================================

stars = []

for i in range(140):
    stars.append((
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 3),
        random.random() * 6.28
    ))


def draw_background(elapsed):

    screen.fill(BG)

    # Stars
    for x, y, radius, phase in stars:

        brightness = int(
            160 + 80 * math.sin(elapsed * 2 + phase)
        )

        color = (
            brightness,
            brightness - 15,
            min(255, brightness + 15)
        )

        pygame.draw.circle(
            screen,
            color,
            (x, y),
            radius
        )

    # Moon
    pygame.draw.circle(
        screen,
        (75, 55, 100),
        (820, 145),
        55
    )

    pygame.draw.circle(
        screen,
        (235, 220, 245),
        (820, 145),
        38
    )


# ==========================================
# GENERATE FRACTAL TREE
# ==========================================

branches = []
flowers = []


def generate_tree(x, y, angle, length, level, spring_only=False):

    if level > 7:
        return

    radians = math.radians(angle)

    end_x = x + math.sin(radians) * length
    end_y = y - math.cos(radians) * length

    branches.append({
        "start": (x, y),
        "end": (end_x, end_y),
        "level": level,
        "spring": spring_only
    })

    if level == 7:
        flowers.append((end_x, end_y))
        return

    new_length = length * 0.70

    # Left branch
    generate_tree(
        end_x, end_y,
        angle - 28,
        new_length,
        level + 1,
        spring_only
    )

    # Right branch
    generate_tree(
        end_x, end_y,
        angle + 28,
        new_length,
        level + 1,
        spring_only
    )

    # Extra middle branch appears in spring
    generate_tree(
        end_x, end_y,
        angle,
        new_length,
        level + 1,
        True
    )


generate_tree(
    WIDTH // 2,
    HEIGHT - 65,
    0,
    145,
    0
)

winter_branches = [
    b for b in branches if not b["spring"]
]

spring_branches = branches

# ==========================================
# COLOR TRANSFORMATION
# ==========================================

def blend_color(a, b, amount):

    amount = max(0, min(1, amount))

    return tuple(
        int(a[i] + (b[i] - a[i]) * amount)
        for i in range(3)
    )


# ==========================================
# DRAW TREE
# ==========================================

def draw_tree(branch_list, growth, spring_amount):

    total = len(branch_list)

    for branch in branch_list:

        level = branch["level"]

        # Reveal tree gradually, level by level
        visible = growth * 8 - level

        if visible <= 0:
            continue

        progress = min(1, visible)

        sx, sy = branch["start"]
        ex, ey = branch["end"]

        end_x = sx + (ex - sx) * progress
        end_y = sy + (ey - sy) * progress

        # Branch color
        color = blend_color(
            WINTER,
            PINK,
            spring_amount
        )

        # Extra spring branches appear gradually
        if branch["spring"]:
            color = blend_color(
                (100, 70, 110),
                color,
                spring_amount
            )

        width = max(1, 9 - level)

        # Branch glow
        if spring_amount > 0.35:

            glow = blend_color(
                (40, 30, 55),
                (255, 105, 180),
                spring_amount
            )

            pygame.draw.line(
                screen,
                glow,
                (int(sx), int(sy)),
                (int(end_x), int(end_y)),
                width + 4
            )

        pygame.draw.line(
            screen,
            color,
            (int(sx), int(sy)),
            (int(end_x), int(end_y)),
            width
        )


# ==========================================
# CHERRY BLOSSOMS
# ==========================================

def draw_blossom(x, y, size, alpha=255):

    surface = pygame.Surface(
        (size * 5, size * 5),
        pygame.SRCALPHA
    )

    center = size * 2.5

    colors = [
        (255, 160, 205, alpha),
        (255, 190, 220, alpha),
        (255, 215, 235, alpha)
    ]

    for i in range(5):

        angle = i * math.pi * 2 / 5

        px = center + math.cos(angle) * size
        py = center + math.sin(angle) * size

        pygame.draw.circle(
            surface,
            colors[i % len(colors)],
            (int(px), int(py)),
            size
        )

    pygame.draw.circle(
        surface,
        (255, 235, 155, alpha),
        (int(center), int(center)),
        max(1, size // 2)
    )

    screen.blit(
        surface,
        (int(x - center), int(y - center))
    )


def draw_flowers(amount):

    if amount <= 0:
        return

    for i, (x, y) in enumerate(flowers):

        # Blossoms appear progressively
        if (i / len(flowers)) > amount:
            continue

        random.seed(i)

        size = random.randint(3, 6)

        draw_blossom(
            x, y, size,
            int(255 * amount)
        )

    random.seed()


# ==========================================
# FALLING PETALS
# ==========================================

petals = []

for i in range(75):

    petals.append({
        "x": random.randint(0, WIDTH),
        "y": random.randint(-HEIGHT, HEIGHT),
        "speed": random.uniform(35, 90),
        "size": random.randint(3, 6),
        "phase": random.random() * 6.28
    })


def update_petals(dt, spring_amount):

    for p in petals:

        p["y"] += (
            p["speed"] * dt * spring_amount
        )

        p["x"] += (
            math.sin(time.monotonic() * 2 + p["phase"])
            * 0.7 * spring_amount
        )

        if p["y"] > HEIGHT + 10:

            p["y"] = random.randint(-100, -10)
            p["x"] = random.randint(0, WIDTH)


def draw_petals(amount):

    for p in petals:

        color = blend_color(
            (170, 180, 210),
            (255, 160, 205),
            amount
        )

        pygame.draw.circle(
            screen,
            color,
            (int(p["x"]), int(p["y"])),
            p["size"]
        )


# ==========================================
# TEXT AND PROGRESS
# ==========================================

def draw_interface(elapsed, spring_amount):

    title = title_font.render(
        "WINTER TO SPRING",
        True,
        WHITE
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 48)
        )
    )

    subtitle = subtitle_font.render(
        "A PYTHON GENERATIVE ART EXPERIENCE",
        True,
        (240, 170, 210)
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(
            center=(WIDTH // 2, 88)
        )
    )

    # Progress bar
    bar_width = 400

    pygame.draw.rect(
        screen,
        (65, 50, 80),
        (WIDTH // 2 - 200, 120, bar_width, 5),
        border_radius=5
    )

    pygame.draw.rect(
        screen,
        PINK,
        (
            WIDTH // 2 - 200,
            120,
            int(bar_width * elapsed / TOTAL_TIME),
            5
        ),
        border_radius=5
    )

    if spring_amount < 0.5:
        label = "WINTER"
        color = WINTER
    else:
        label = "SPRING"
        color = PINK

    mode_text = info_font.render(
        label,
        True,
        color
    )

    screen.blit(mode_text, (35, HEIGHT - 50))

    timer_text = info_font.render(
        f"{elapsed:.1f} / 10.0 SEC",
        True,
        WHITE
    )

    screen.blit(
        timer_text,
        (WIDTH - 190, HEIGHT - 50)
    )


# ==========================================
# MAIN ANIMATION LOOP
# ==========================================

start_time = time.monotonic()
running = True
finished = False

while running:

    dt = min(clock.tick(FPS) / 1000, 0.05)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_r:
                start_time = time.monotonic()
                finished = False

    elapsed = min(
        TOTAL_TIME,
        time.monotonic() - start_time
    )

    # WINTER: 0 to 4 seconds
    winter_growth = min(1, elapsed / 4)

    # SPRING: 4 to 10 seconds
    spring_amount = max(
        0,
        min(1, (elapsed - 4) / 6)
    )

    # Tree growth
    if elapsed < 4:
        growth = winter_growth
        tree_to_draw = winter_branches
    else:
        growth = 1
        tree_to_draw = spring_branches

    # Render everything
    draw_background(elapsed)

    draw_tree(
        tree_to_draw,
        growth,
        spring_amount
    )

    update_petals(dt, spring_amount)

    draw_flowers(spring_amount)

    draw_petals(spring_amount)

    draw_interface(
        elapsed,
        spring_amount
    )

    # Final scene
    if elapsed >= TOTAL_TIME:

        finished = True

    if finished:

        final_title = title_font.render(
            "SPRING HAS ARRIVED!",
            True,
            PINK
        )

        screen.blit(
            final_title,
            final_title.get_rect(
                center=(WIDTH // 2, HEIGHT - 105)
            )
        )

    pygame.display.flip()


pygame.quit()