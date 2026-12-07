import array
import math
import random

import pygame

N, CELL, SIZES = 8, 50, [4, 3, 3, 2]      # 8x8 board, four ships per side
LX, RX, TY = 40, 520, 130                  # left board x, right board x, top y
LETTERS = "ABCDEFGH"
TEXT, WATER, SHIP = (235, 240, 250), (25, 80, 140), (150, 160, 170)
HIT, MISS, GOLD = (230, 60, 50), (235, 240, 250), (255, 210, 80)
MESSAGES = {"miss": "Miss. CPU's turn.", "hit": "Hit! Fire again!",
            "sunk": "You sank a ship! Fire again!"}


def place_ships():
    """Randomly place all ships without overlapping. Each ship is a list of (row, col)."""
    ships, taken = [], set()
    for size in SIZES:
        while True:
            r, c = random.randrange(N), random.randrange(N)
            across = random.choice([True, False])
            cells = [(r, c + i) if across else (r + i, c) for i in range(size)]
            if all(a < N and b < N and (a, b) not in taken for a, b in cells):
                ships.append(cells)
                taken.update(cells)
                break
    return ships


def fire(ships, shots, cell):
    """Fire at a square. Returns 'miss', 'hit' or 'sunk'."""
    shots[cell] = any(cell in s for s in ships)      # True = hit, False = miss
    if not shots[cell]:
        return "miss"
    sunk = any(cell in s and all(shots.get(x) for x in s) for s in ships)
    return "sunk" if sunk else "hit"


def all_sunk(ships, shots):
    return all(shots.get(x) for s in ships for x in s)


def make_sound(freq, secs, noise=0.0):
    """Build a short beep (or splash if noise=1) in code. Returns None if no audio."""
    try:
        rate, _, channels = pygame.mixer.get_init()
        total = int(rate * secs)
        data = array.array("h")
        for i in range(total):
            wave = (math.sin(2 * math.pi * freq * i / rate) * (1 - noise)
                    + random.uniform(-1, 1) * noise)
            data.extend([int(wave * (1 - i / total) ** 2 * 16000)] * channels)
        return pygame.mixer.Sound(buffer=data.tobytes())
    except Exception:
        return None


def write(screen, font, text, x, y, color=TEXT, center=False):
    img = font.render(text, True, color)
    screen.blit(img, (x - img.get_width() // 2 if center else x, y))


def draw_board(screen, font, ships, shots, x, show_ships):
    for r in range(N):
        for c in range(N):
            rect = pygame.Rect(x + c * CELL, TY + r * CELL, CELL, CELL)
            pygame.draw.rect(screen, WATER, rect)
            pygame.draw.rect(screen, (15, 50, 95), rect, 1)
            if show_ships and any((r, c) in s for s in ships):
                pygame.draw.rect(screen, SHIP, rect.inflate(-8, -8), border_radius=8)
            if (r, c) in shots:
                hit = shots[(r, c)]
                pygame.draw.circle(screen, HIT if hit else MISS, rect.center, 16 if hit else 6)
    for i in range(N):
        write(screen, font, str(i + 1), x + i * CELL + 18, TY - 26)
        write(screen, font, LETTERS[i], x - 22, TY + i * CELL + 13)


def main():
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()
    screen = pygame.display.set_mode((960, 600))
    pygame.display.set_caption("Battleship: Fleet Command")
    big = pygame.font.SysFont("arial", 56, bold=True)
    font = pygame.font.SysFont("arial", 22)
    sounds = {"miss": make_sound(0, 0.25, 1.0), "hit": make_sound(110, 0.3, 0.3),
              "sunk": make_sound(70, 0.6, 0.4), "win": make_sound(784, 0.8),
              "lose": make_sound(196, 0.8)}

    def play(name):
        if sounds[name]:
            sounds[name].play()

    state, msg, won, cpu_time = "title", "", False, 0
    mine, theirs, on_me, on_cpu = place_ships(), place_ships(), {}, {}
    clock = pygame.time.Clock()

    while True:
        now = pygame.time.get_ticks()
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if state in ("title", "over"):      # start or restart
                    mine, theirs, on_me, on_cpu = place_ships(), place_ships(), {}, {}
                    state, msg = "player", "Click a square on the ENEMY board to fire!"
                elif state == "player":             # player fires
                    cell = ((e.pos[1] - TY) // CELL, (e.pos[0] - RX) // CELL)
                    if 0 <= cell[0] < N and 0 <= cell[1] < N and cell not in on_cpu:
                        result = fire(theirs, on_cpu, cell)
                        play(result)
                        msg = f"{LETTERS[cell[0]]}{cell[1] + 1}: {MESSAGES[result]}"
                        if all_sunk(theirs, on_cpu):
                            state, won = "over", True
                            play("win")
                        elif result == "miss":
                            state, cpu_time = "cpu", now + 900

        if state == "cpu" and now >= cpu_time:      # CPU fires (easy mode)
            options = [(r, c) for r in range(N) for c in range(N) if (r, c) not in on_me]
            if random.random() < 0.6:               # usually aims at open water
                options = [o for o in options if not any(o in s for s in mine)] or options
            cell = random.choice(options)
            result = fire(mine, on_me, cell)
            play(result)
            msg = f"CPU fired {LETTERS[cell[0]]}{cell[1] + 1}: {result.upper()}"
            if all_sunk(mine, on_me):
                state, won = "over", False
                play("lose")
            else:
                state = "player"

        screen.fill((10, 25, 45))
        if state == "title":
            write(screen, big, "BATTLESHIP", 480, 170, center=True)
            write(screen, font, "Click the enemy board to fire. A hit lets you fire again!",
                  480, 270, center=True)
            write(screen, font, "Click anywhere to start", 480, 340, GOLD, True)
        else:
            write(screen, font, "YOUR FLEET", LX, 90)
            write(screen, font, "ENEMY WATERS", RX, 90)
            draw_board(screen, font, mine, on_me, LX, True)
            draw_board(screen, font, theirs, on_cpu, RX, False)
            write(screen, font, msg, LX, 555)
            write(screen, font, "YOUR TURN" if state == "player" else "CPU's turn...",
                  480, 20, GOLD, True)
            if state == "over":
                shade = pygame.Surface((960, 600))
                shade.set_alpha(190)
                screen.blit(shade, (0, 0))
                write(screen, big, "YOU WIN!" if won else "YOU LOSE", 480, 200,
                      GOLD if won else HIT, True)
                write(screen, font, "Click to play again", 480, 290, TEXT, True)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()