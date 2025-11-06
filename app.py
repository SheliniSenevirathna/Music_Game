import pygame
import random
import sys
import time
from pygame import midi

# --- Initialization ---
pygame.init()
midi.init()

# --- MIDI Setup ---
player = midi.Output(0)
player.set_instrument(0)  # Acoustic Grand Piano

# --- Screen Setup ---
WIDTH, HEIGHT = 800, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎵 Black Key Rhythm Game")

# --- Colors ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (80, 80, 80)
RED = (255, 70, 70)
YELLOW = (255, 220, 90)
BG_TOP = (25, 20, 70)
BG_BOTTOM = (100, 40, 130)

# --- Fonts ---
font = pygame.font.SysFont("arial", 32, bold=True)
small_font = pygame.font.SysFont("arial", 24, bold=True)

# --- Game Settings ---
KEY_WIDTH = 100
KEY_HEIGHT = 220
START_SPEED = 2
SPEED_INCREMENT = 0.25
SPAWN_DELAY = 1000  # milliseconds
BLACK_NOTES = [61, 63, 66, 68, 70, 73, 75, 78]  # Black key MIDI notes

# --- Game Variables ---
score = 0
start_time = 0

def draw_gradient_background():
    """Create a smooth vertical gradient background."""
    for i in range(HEIGHT):
        color = (
            BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * i // HEIGHT,
            BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * i // HEIGHT,
            BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * i // HEIGHT,
        )
        pygame.draw.line(screen, color, (0, i), (WIDTH, i))

def draw_text(text, color, y_offset=0, size="normal"):
    fnt = font if size == "normal" else small_font
    label = fnt.render(text, True, color)
    rect = label.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
    screen.blit(label, rect)

def draw_score_and_time():
    elapsed = int(time.time() - start_time)
    score_text = small_font.render(f"Score: {score}", True, YELLOW)
    time_text = small_font.render(f"Time: {elapsed}s", True, YELLOW)
    screen.blit(score_text, (20, 15))
    screen.blit(time_text, (WIDTH - 140, 15))

class Key:
    def __init__(self, x, note):
        self.x = x
        self.y = -KEY_HEIGHT
        self.note = note
        self.active = True

    def move(self, speed):
        if self.active:
            self.y += speed
            if self.y > HEIGHT:
                self.active = False

    def draw(self):
        pygame.draw.rect(screen, BLACK, (self.x, self.y, KEY_WIDTH, KEY_HEIGHT))
        pygame.draw.rect(screen, GRAY, (self.x, self.y, KEY_WIDTH, KEY_HEIGHT), 3)

    def is_clicked(self, pos):
        rect = pygame.Rect(self.x, self.y, KEY_WIDTH, KEY_HEIGHT)
        return rect.collidepoint(pos)

def reset_game():
    global current_key, speed, last_spawn_time, score, start_time
    score = 0
    start_time = time.time()
    speed = START_SPEED
    current_key = None
    last_spawn_time = pygame.time.get_ticks()

def spawn_black_key():
    """Spawn a single black key with a random note and position."""
    x = random.randint(150, WIDTH - 200)
    note = random.choice(BLACK_NOTES)
    return Key(x, note)

# --- Initialize game ---
reset_game()
clock = pygame.time.Clock()
running = True

# --- Main Loop ---
while running:
    draw_gradient_background()
    draw_score_and_time()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and current_key:
            pos = pygame.mouse.get_pos()
            if current_key.is_clicked(pos):
                # ✅ Correct click
                player.note_on(current_key.note, 100)
                pygame.time.wait(150)
                player.note_off(current_key.note, 100)
                current_key.active = False
                score += 1

                # Gradual speed increase each successful hit
                speed += SPEED_INCREMENT

                # 🎯 Extra boost when reaching score milestones
                if score == 10:
                    speed += 1  # moderate boost
                elif score == 20:
                    speed += 1.5  # faster jump
                elif score == 30:
                    speed += 2  # even faster

                current_key = None
                last_spawn_time = pygame.time.get_ticks()
            else:
                # ❌ Wrong click — restart
                draw_text("Try again!", RED)
                pygame.display.flip()
                pygame.time.wait(1500)
                reset_game()

    # Spawn next key
    now = pygame.time.get_ticks()
    if current_key is None and now - last_spawn_time > SPAWN_DELAY:
        current_key = spawn_black_key()

    # Move and draw the key
    if current_key and current_key.active:
        current_key.move(speed)
        current_key.draw()
    elif current_key and not current_key.active:
        # ❌ Missed the key — restart
        draw_text("Try again!", RED)
        pygame.display.flip()
        pygame.time.wait(1500)
        reset_game()

    pygame.display.flip()
    clock.tick(60)

# --- Cleanup ---
player.close()
midi.quit()
pygame.quit()
sys.exit()
