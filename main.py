import pygame
import random
import math
import sys

# ── GA Parameters ──────────────────────────────────────────────────────────────
POPULATION_SIZE    = 25
GENERATIONS        = 100
MUTATION_RATE      = 0.10    # probability a channel mutates each generation
MUTATION_INTENSITY = 0.001   # scaled internally: × 25 000 → ±25 colour units

_MUT_AMP = max(1, int(MUTATION_INTENSITY * 25_000))   # = 25 units max delta

# ── Layout ─────────────────────────────────────────────────────────────────────
GRID_COLS, GRID_ROWS = 5, 5   # 5 × 5 = 25 individuals
CELL_W,    CELL_H    = 120, 120
CIRCLE_R             = 46

CANVAS_W = GRID_COLS * CELL_W        # 600
CANVAS_H = GRID_ROWS * CELL_H        # 600
PANEL_W  = 320
SCREEN_W = CANVAS_W + PANEL_W        # 920
SCREEN_H = CANVAS_H                  # 600

FPS = 8

TARGET_COLOR = (34, 139, 34)   # forest green — press R to randomise

# ── Colours (UI) ───────────────────────────────────────────────────────────────
PANEL_BG = (25, 25, 35)
TEXT_CLR  = (215, 215, 215)
ACCENT    = (80, 200, 120)
BAR_BG    = (60, 60, 70)


# ── Fitness ────────────────────────────────────────────────────────────────────
_MAX_DIST = math.sqrt(3 * 255 ** 2)   # ≈ 441.67

def fitness(color: tuple, target: tuple) -> float:
    dist = math.sqrt(sum((color[i] - target[i]) ** 2 for i in range(3)))
    return 1.0 - dist / _MAX_DIST      # 0 = opposite corner, 1 = exact match


# ── Genetic operators ──────────────────────────────────────────────────────────
def random_color() -> tuple:
    return (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))


def init_population() -> list:
    return [random_color() for _ in range(POPULATION_SIZE)]


def tournament_select(population: list, target: tuple, k: int = 3) -> tuple:
    contestants = random.sample(population, k)
    return max(contestants, key=lambda c: fitness(c, target))


def crossover(p1: tuple, p2: tuple) -> tuple:
    return tuple(p1[i] if random.random() < 0.5 else p2[i] for i in range(3))


def mutate(color: tuple) -> tuple:
    result = list(color)
    for i in range(3):
        if random.random() < MUTATION_RATE:
            result[i] = max(0, min(255, result[i] + random.randint(-_MUT_AMP, _MUT_AMP)))
    return tuple(result)


def next_generation(population: list, target: tuple) -> list:
    # Elitism: carry the best individual unchanged
    elite = max(population, key=lambda c: fitness(c, target))
    new_pop = [elite]
    while len(new_pop) < POPULATION_SIZE:
        p1    = tournament_select(population, target)
        p2    = tournament_select(population, target)
        child = mutate(crossover(p1, p2))
        new_pop.append(child)
    return new_pop


# ── Drawing ────────────────────────────────────────────────────────────────────
def draw_canvas(surface: pygame.Surface, population: list, target: tuple) -> None:
    surface.fill(target)
    for idx, color in enumerate(population):
        col = idx % GRID_COLS
        row = idx // GRID_COLS
        cx  = col * CELL_W + CELL_W // 2
        cy  = row * CELL_H + CELL_H // 2
        pygame.draw.circle(surface, color, (cx, cy), CIRCLE_R)
        pygame.draw.circle(surface, (0, 0, 0), (cx, cy), CIRCLE_R, 1)  # thin outline


def draw_panel(
    surface: pygame.Surface,
    generation: int,
    population: list,
    target: tuple,
    font_lg: pygame.font.Font,
    font_sm: pygame.font.Font,
    history: list,
    paused: bool,
) -> None:
    surface.fill(PANEL_BG)
    x, y = 18, 16

    fits  = [fitness(c, target) for c in population]
    best  = max(fits)
    avg   = sum(fits) / len(fits)
    worst = min(fits)
    best_color = max(population, key=lambda c: fitness(c, target))

    # Title
    lbl = font_lg.render("Camouflage  GA", True, ACCENT)
    surface.blit(lbl, (x, y)); y += lbl.get_height() + 14

    # Target swatch
    surface.blit(font_sm.render("Target colour:", True, TEXT_CLR), (x, y))
    y += font_sm.get_height() + 3
    pygame.draw.rect(surface, target,   (x, y, 72, 28))
    pygame.draw.rect(surface, TEXT_CLR, (x, y, 72, 28), 1)
    surface.blit(font_sm.render(f"RGB {target}", True, TEXT_CLR), (x + 80, y + 6))
    y += 38

    # Generation counter
    state_label = "  [PAUSED]" if paused else (
        "  [DONE]" if generation >= GENERATIONS else ""
    )
    surface.blit(
        font_lg.render(f"Gen  {generation:>3}/{GENERATIONS}{state_label}", True, TEXT_CLR),
        (x, y),
    )
    y += font_lg.get_height() + 14

    # Fitness bars
    bar_max_w = PANEL_W - 40
    for label, val, clr in [
        ("Best ", best,  (80, 200, 120)),
        ("Avg  ", avg,   (200, 180, 60)),
        ("Worst", worst, (200, 80,  80)),
    ]:
        surface.blit(
            font_sm.render(f"{label}  {val:.4f}", True, TEXT_CLR), (x, y)
        )
        y += font_sm.get_height() + 2
        pygame.draw.rect(surface, BAR_BG, (x, y, bar_max_w, 10))
        pygame.draw.rect(surface, clr,    (x, y, int(val * bar_max_w), 10))
        y += 16

    y += 10

    # Best-individual swatch
    surface.blit(font_sm.render("Best individual:", True, TEXT_CLR), (x, y))
    y += font_sm.get_height() + 3
    pygame.draw.rect(surface, best_color,  (x, y, 72, 28))
    pygame.draw.rect(surface, TEXT_CLR,    (x, y, 72, 28), 1)
    surface.blit(font_sm.render(f"RGB {best_color}", True, TEXT_CLR), (x + 80, y + 6))
    y += 42

    # Fitness history graph
    if len(history) > 1:
        surface.blit(font_sm.render("Best-fitness history:", True, TEXT_CLR), (x, y))
        y += font_sm.get_height() + 4

        gw, gh = PANEL_W - 40, 90
        pygame.draw.rect(surface, BAR_BG, (x, y, gw, gh))

        n = len(history)
        for i in range(1, n):
            x1 = x + int((i - 1) / max(n - 1, 1) * gw)
            x2 = x + int(i       / max(n - 1, 1) * gw)
            y1 = y + gh - int(history[i - 1] * gh)
            y2 = y + gh - int(history[i]     * gh)
            pygame.draw.line(surface, ACCENT, (x1, y1), (x2, y2), 2)

        y += gh + 10

    # Controls
    hint_y = SCREEN_H - 76
    for hint in ["SPACE  pause / resume", "R      new random target", "ESC    quit"]:
        surface.blit(font_sm.render(hint, True, (130, 130, 140)), (x, hint_y))
        hint_y += 18


# ── Main ───────────────────────────────────────────────────────────────────────
def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("Camouflage — Genetic Algorithm")
    clock = pygame.time.Clock()

    try:
        font_lg = pygame.font.SysFont("consolas", 19, bold=True)
        font_sm = pygame.font.SysFont("consolas", 13)
    except Exception:
        font_lg = pygame.font.SysFont(None, 22, bold=True)
        font_sm = pygame.font.SysFont(None, 16)

    canvas = pygame.Surface((CANVAS_W, CANVAS_H))
    panel  = pygame.Surface((PANEL_W,  SCREEN_H))

    target     = TARGET_COLOR
    population = init_population()
    generation = 0
    paused     = False
    history: list[float] = []

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    paused = not paused
                if event.key == pygame.K_r:
                    target     = random_color()
                    population = init_population()
                    generation = 0
                    history    = []

        # Evolution step
        if not paused and generation < GENERATIONS:
            fits = [fitness(c, target) for c in population]
            history.append(max(fits))
            population = next_generation(population, target)
            generation += 1

        draw_canvas(canvas, population, target)
        draw_panel(panel, generation, population, target, font_lg, font_sm, history, paused)

        screen.blit(canvas, (0, 0))
        screen.blit(panel,  (CANVAS_W, 0))
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
