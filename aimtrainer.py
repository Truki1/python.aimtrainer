import pygame
import random
import time
import math
import os

pygame.init()

# ----------------------------------------------------
# WINDOW SETUP
# ----------------------------------------------------

WIDTH, HEIGHT = 1000, 700
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Aim Trainer")

TARGET_PADDING = 80
GAME_DURATION = 5  # seconds

WHITE = pygame.Color("white")
BLACK = pygame.Color("black")
RED = pygame.Color("red")

FONT = pygame.font.SysFont("comicsans", 26)
BIG_FONT = pygame.font.SysFont("comicsans", 46)

# ----------------------------------------------------
# HIGHSCORE FILE PATH (IM SELBEN ORNDER WIE DAS SKRIPT)
# ----------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HIGHSCORE_PATH = os.path.join(BASE_DIR, "highscore.txt")


# ----------------------------------------------------
# TARGET CLASS
# ----------------------------------------------------

class Target:
    def __init__(self):
        self.size = 40
        self.color = RED
        self.new_position()

    def new_position(self):
        self.x = random.randint(TARGET_PADDING, WIDTH - TARGET_PADDING)
        self.y = random.randint(TARGET_PADDING, HEIGHT - TARGET_PADDING)

    def draw(self, win):
        pygame.draw.circle(win, self.color, (self.x, self.y), self.size)

    def collide(self, mx, my):
        return math.hypot(self.x - mx, self.y - my) <= self.size


# ----------------------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------------------

def load_highscore():
    if not os.path.exists(HIGHSCORE_PATH):
        return 0
    try:
        with open(HIGHSCORE_PATH, "r") as f:
            return int(f.read().strip())
    except:
        return 0


def save_highscore(score):
    with open(HIGHSCORE_PATH, "w") as f:
        f.write(str(score))


def draw_centered_text(text, y, font=FONT, color=WHITE):
    img = font.render(text, True, color)
    x = (WIDTH - img.get_width()) // 2
    window.blit(img, (x, y))


# ----------------------------------------------------
# GAME LOOP
# ----------------------------------------------------

def game_loop():
    target = Target()
    clock = pygame.time.Clock()

    clicks = 0
    hits = 0
    points = 0

    start_time = time.time()

    while True:
        clock.tick(60)
        elapsed = time.time() - start_time
        remaining = GAME_DURATION - elapsed

        if remaining <= 0:
            return "menu", hits, clicks, points

        clicked = False
        mouse_pos = pygame.mouse.get_pos()

        # EVENT HANDLING
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", hits, clicks, points

            if event.type == pygame.MOUSEBUTTONDOWN:
                clicked = True
                clicks += 1

        # HIT CHECK
        if clicked and target.collide(*mouse_pos):
            hits += 1
            points += 100
            target.new_position()

        # DRAWING
        window.fill(BLACK)
        target.draw(window)

        # Timer (top left)
        timer_text = FONT.render(f"{int(remaining)}s", True, WHITE)
        window.blit(timer_text, (10, 10))

        # Accuracy (top right)
        accuracy = (hits / clicks * 100) if clicks else 0
        acc_text = FONT.render(f"{accuracy:.2f}%", True, WHITE)
        window.blit(acc_text, (WIDTH - 130, 10))

        # Score (bottom left)
        points_text = FONT.render(f"{points:06d}", True, WHITE)
        window.blit(points_text, (10, HEIGHT - 40))

        pygame.display.update()


# ----------------------------------------------------
# MENU AFTER GAME
# ----------------------------------------------------

def menu(hits, clicks, points):
    accuracy = (hits / clicks * 100) if clicks else 0
    highscore = load_highscore()

    if points > highscore:
        save_highscore(points)
        highscore = points

    clock = pygame.time.Clock()

    button_width = 280
    button_height = 70
    button_x = (WIDTH - button_width) // 2
    retry_y = 380
    quit_y = 470

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()

                if button_x <= mx <= button_x + button_width:
                    if retry_y <= my <= retry_y + button_height:
                        return "retry"
                    if quit_y <= my <= quit_y + button_height:
                        return "quit"

        # DRAW MENU
        window.fill(BLACK)

        draw_centered_text(f"Highscore: {highscore}", 120, BIG_FONT)
        draw_centered_text(f"Hits: {hits}", 180)
        draw_centered_text(f"Clicks: {clicks}", 220)
        draw_centered_text(f"Accuracy: {accuracy:.2f}%", 260)
        draw_centered_text(f"Points: {points}", 300)

        pygame.draw.rect(window, WHITE, (button_x, retry_y, button_width, button_height))
        pygame.draw.rect(window, BLACK, (button_x, retry_y, button_width, button_height * 0.8))

        pygame.draw.rect(window, WHITE, (button_x, quit_y, button_width, button_height))
        pygame.draw.rect(window, BLACK, (button_x, quit_y, button_width, button_height * 0.8))

        draw_centered_text("Retry", retry_y + 18)
        draw_centered_text("Quit", quit_y + 18)

        pygame.display.update()


# ----------------------------------------------------
# MAIN LOOP
# ----------------------------------------------------

def main():
    while True:
        mode, hits, clicks, points = game_loop()
        if mode == "quit":
            break

        next_action = menu(hits, clicks, points)
        if next_action == "quit":
            break

    pygame.quit()


if __name__ == "__main__":
    main()
