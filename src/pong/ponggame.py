from collections import deque
from pathlib import Path
import random
import pygame

WIDTH, HEIGHT = 900, 600
TARGET_SCORE = 5
FPS = 30

BASE_BALL_SPEED = 4.0
MAX_BALL_SPEED = 9.0
SPEED_INCREMENT = 0.18
BALL_TRAIL_LENGTH = 18
BUFF_DURATION_MS = 5000

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
CYAN = (0, 200, 255)
YELLOW = (255, 215, 0)
MAGENTA = (255, 90, 210)
GRAY = (60, 60, 70)

BASE_DIR = Path(__file__).resolve().parents[2]
WIN_IMAGE_PATH = BASE_DIR / "Win.jpg"
LOST_IMAGE_PATH = BASE_DIR / "Lost.jpg"


class Striker:
    def __init__(self, posx, posy, width, height, speed, color, player_id: int):
        self.posx = posx
        self.posy = posy
        self.width = width
        self.base_height = height
        self.height = height
        self.base_speed = speed
        self.speed = speed
        self.color = color
        self.player_id = player_id
        self.geekRect = pygame.Rect(posx, posy, width, height)
        self.boost_timer_ms = 0
        self.duration_ms = BUFF_DURATION_MS
        self.active_buff: str | None = None

    def apply_buff(self, buff_type: str, duration_ms: int = BUFF_DURATION_MS):
        self.reset_buff()
        self.active_buff = buff_type
        self.duration_ms = duration_ms
        self.boost_timer_ms = duration_ms

        if buff_type == "speed":
            self.speed = self.base_speed * 1.45
        elif buff_type == "big":
            center_y = self.posy + self.height / 2
            self.height = int(self.base_height * 1.5)
            self.posy = max(0, min(HEIGHT - self.height, center_y - self.height / 2))
            self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def reset_buff(self):
        center_y = self.posy + self.height / 2
        self.active_buff = None
        self.boost_timer_ms = 0
        self.speed = self.base_speed
        self.height = self.base_height
        self.posy = max(0, min(HEIGHT - self.height, center_y - self.height / 2))
        self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def tick_buff(self, dt_ms: int):
        if self.active_buff is not None:
            self.boost_timer_ms -= dt_ms
            if self.boost_timer_ms <= 0:
                self.reset_buff()

    def apply_magnet_pull(self, ball: "Ball"):
        if self.active_buff != "magnet":
            return

        striker_center_x = self.posx + self.width / 2
        striker_center_y = self.posy + self.height / 2
        dx = striker_center_x - ball.posx
        dy = striker_center_y - ball.posy
        dist = (dx * dx + dy * dy) ** 0.5

        if 15 < dist < 240:
            pull_strength = 0.045 * (1.0 - dist / 240.0)
            if self.player_id == 1:
                ball.xFac = max(-1.35, min(1.35, ball.xFac - pull_strength))
            elif self.player_id == 2:
                ball.xFac = max(-1.35, min(1.35, ball.xFac + pull_strength))
            else:
                target_dir = -1.0 if ball.posx > striker_center_x else 1.0
                ball.xFac = max(-1.35, min(1.35, ball.xFac + target_dir * pull_strength * 0.6))

            if abs(dy) > 8:
                ball.yFac = max(-1.4, min(1.4, ball.yFac + (0.02 if dy > 0 else -0.02)))

    def display(self, screen):
        pygame.draw.rect(screen, self.color, self.geekRect, border_radius=3)
        if self.active_buff is not None:
            border_color = MAGENTA if self.active_buff == "magnet" else YELLOW
            pygame.draw.rect(screen, border_color, self.geekRect, width=2, border_radius=3)

            ratio = max(0.0, min(1.0, self.boost_timer_ms / max(1, self.duration_ms)))
            bar_w = max(16, self.width + 10)
            bar_x = int(self.posx + self.width / 2 - bar_w / 2)
            bar_y = max(4, int(self.posy) - 8)
            pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, 4))
            pygame.draw.rect(screen, border_color, (bar_x, bar_y, int(bar_w * ratio), 4))

    def update(self, yFac):
        self.posy += self.speed * yFac

        if self.posy <= 0:
            self.posy = 0
        elif self.posy + self.height >= HEIGHT:
            self.posy = HEIGHT - self.height

        self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def displayScore(self, screen, font, text, score, x, y, color):
        rendered = font.render(text + str(score), True, color)
        textRect = rendered.get_rect()
        textRect.center = (x, y)
        screen.blit(rendered, textRect)

    def getRect(self):
        return self.geekRect


class Ball:
    def __init__(self, posx, posy, radius, speed, color, trail_length: int = BALL_TRAIL_LENGTH):
        self.posx = float(posx)
        self.posy = float(posy)
        self.radius = radius
        self.base_speed = float(speed)
        self.speed = float(speed)
        self.color = color
        self.xFac = 1.0
        self.yFac = -1.0
        self.firstTime = 1
        self.history: deque[tuple[int, int]] = deque(maxlen=trail_length)

    def display(self, screen):
        total = len(self.history)
        for idx, (hx, hy) in enumerate(self.history, start=1):
            factor = idx / max(1, total)
            trail_radius = max(2, int(self.radius * factor * 0.85))
            trail_color = tuple(int(c * factor * 0.5) for c in self.color)
            pygame.draw.circle(screen, trail_color, (hx, hy), trail_radius)

        pygame.draw.circle(screen, self.color, (int(self.posx), int(self.posy)), self.radius)

    def update(self):
        self.history.append((int(self.posx), int(self.posy)))

        self.posx += self.speed * self.xFac
        self.posy += self.speed * self.yFac

        if self.posy - self.radius <= 0:
            self.posy = self.radius
            self.yFac *= -1
        elif self.posy + self.radius >= HEIGHT:
            self.posy = HEIGHT - self.radius
            self.yFac *= -1

        if self.posx <= 0 and self.firstTime:
            self.firstTime = 0
            return 1
        elif self.posx >= WIDTH and self.firstTime:
            self.firstTime = 0
            return -1
        else:
            return 0

    def reset(self):
        self.posx = float(WIDTH // 2)
        self.posy = float(HEIGHT // 2)
        self.speed = self.base_speed
        self.xFac *= -1
        self.yFac = random.choice([-1.0, 1.0]) * random.uniform(0.7, 1.1)
        self.firstTime = 1
        self.history.clear()

    def hit(self, striker: Striker | None = None):
        self.xFac *= -1
        self.speed = min(MAX_BALL_SPEED, self.speed + SPEED_INCREMENT)

        if striker is not None and striker.height > 0:
            if striker.player_id == 1:
                self.posx = striker.posx + striker.width + self.radius + 1
            elif striker.player_id == 2:
                self.posx = striker.posx - self.radius - 1
            else:
                if self.xFac > 0:
                    self.posx = striker.posx + striker.width + self.radius + 1
                else:
                    self.posx = striker.posx - self.radius - 1

            rel_offset = ((self.posy - striker.posy) / striker.height) - 0.5
            self.yFac = max(-1.4, min(1.4, self.yFac + rel_offset * 0.9))
            if abs(self.yFac) < 0.35:
                self.yFac = 0.35 if self.yFac >= 0 else -0.35

    def getRect(self):
        return pygame.Rect(
            int(self.posx - self.radius),
            int(self.posy - self.radius),
            self.radius * 2,
            self.radius * 2,
        )


class PowerUp:
    LABELS = {
        "speed": ("S", YELLOW),
        "big": ("B", YELLOW),
        "magnet": ("M", MAGENTA),
    }

    def __init__(self, x: int, y: int, kind: str):
        self.kind = kind
        self.radius = 12
        self.rect = pygame.Rect(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2)

    def display(self, screen, font):
        label, bg_color = self.LABELS.get(self.kind, ("?", YELLOW))
        pygame.draw.circle(screen, bg_color, self.rect.center, self.radius)
        txt = font.render(label, True, BLACK)
        screen.blit(txt, txt.get_rect(center=self.rect.center))


def _load_win_image():
    if not WIN_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(WIN_IMAGE_PATH)).convert_alpha()
        return pygame.transform.scale(img, (400, 300))
    except pygame.error:
        return None


def _load_lost_image() -> pygame.Surface | None:
    if not LOST_IMAGE_PATH.exists():
        return None
    try:
        return pygame.image.load(str(LOST_IMAGE_PATH)).convert_alpha()
    except pygame.error as exc:
        print(f"Failed to load lost image: {exc}")
        return None


def draw_lost_screen(screen: pygame.Surface, lost_img: pygame.Surface | None) -> None:
    screen.fill((20, 20, 25))
    if lost_img is not None:
        rect = lost_img.get_rect(center=screen.get_rect().center)
        screen.blit(lost_img, rect)


def _draw_center_line(screen):
    for y in range(45, HEIGHT - 20, 24):
        pygame.draw.rect(screen, GRAY, (WIDTH // 2 - 2, y, 4, 12))


def play_pong():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong - 3 Geeks")
    print("Welcome to the Pong Game")

    font20 = pygame.font.Font("freesansbold.ttf", 20)
    small_font = pygame.font.Font("freesansbold.ttf", 14)
    win_image = _load_win_image()
    clock = pygame.time.Clock()

    running = True

    geek1 = Striker(20, 0, 10, 100, 10, GREEN, player_id=1)
    geek2 = Striker(WIDTH - 30, 0, 10, 100, 10, GREEN, player_id=2)
    geek3 = Striker(WIDTH // 2 - 5, HEIGHT // 2 - 50, 10, 100, 10, CYAN, player_id=3)
    ball = Ball(WIDTH // 2, HEIGHT // 2, 7, BASE_BALL_SPEED, WHITE, trail_length=BALL_TRAIL_LENGTH)

    geeks_by_id = {1: geek1, 2: geek2, 3: geek3}
    listOfGeeks = [geek1, geek2, geek3]

    geek1Score, geek2Score, geek3Score = 0, 0, 0
    geek1YFac, geek2YFac, geek3YFac = 0, 0, 0
    lastTouch = None
    winner_text = None

    powerup: PowerUp | None = None
    powerup_spawn_timer_ms = 0
    POWERUP_INTERVAL_MS = 7000

    while running:
        dt_ms = clock.tick(FPS)
        screen.fill(BLACK)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_UP:
                    geek2YFac = -1
                if event.key == pygame.K_DOWN:
                    geek2YFac = 1
                if event.key == pygame.K_w:
                    geek1YFac = -1
                if event.key == pygame.K_s:
                    geek1YFac = 1
                if event.key == pygame.K_i:
                    geek3YFac = -1
                if event.key == pygame.K_k:
                    geek3YFac = 1

                if event.key == pygame.K_r and winner_text is not None:
                    geek1Score, geek2Score, geek3Score = 0, 0, 0
                    lastTouch = None
                    winner_text = None
                    powerup = None
                    powerup_spawn_timer_ms = 0
                    for g in listOfGeeks:
                        g.reset_buff()
                    ball.reset()

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    geek2YFac = 0
                if event.key in (pygame.K_w, pygame.K_s):
                    geek1YFac = 0
                if event.key in (pygame.K_i, pygame.K_k):
                    geek3YFac = 0

        if not running:
            break

        if winner_text is None:
            _draw_center_line(screen)

            for g in listOfGeeks:
                g.tick_buff(dt_ms)
                g.apply_magnet_pull(ball)

            if powerup is None:
                powerup_spawn_timer_ms += dt_ms
                if powerup_spawn_timer_ms >= POWERUP_INTERVAL_MS:
                    powerup_spawn_timer_ms = 0
                    px = random.randint(160, WIDTH - 160)
                    py = random.randint(80, HEIGHT - 80)
                    kind = random.choice(["speed", "big", "magnet"])
                    powerup = PowerUp(px, py, kind)

            for idx, geek in enumerate(listOfGeeks, start=1):
                if ball.getRect().colliderect(geek.getRect()):
                    ball.hit(geek)
                    lastTouch = idx

            if powerup is not None and ball.getRect().colliderect(powerup.rect):
                if lastTouch in geeks_by_id:
                    geeks_by_id[lastTouch].apply_buff(powerup.kind, duration_ms=BUFF_DURATION_MS)
                powerup = None

            geek1.update(geek1YFac)
            geek2.update(geek2YFac)
            geek3.update(geek3YFac)
            point = ball.update()

            if point == -1:
                geek1Score += 1
                if lastTouch == 3:
                    geek3Score += 1
            elif point == 1:
                geek2Score += 1
                if lastTouch == 3:
                    geek3Score += 1

            if point:
                ball.reset()
                lastTouch = None

            if geek1Score >= TARGET_SCORE:
                winner_text = "Geek_1 gewinnt!"
            elif geek2Score >= TARGET_SCORE:
                winner_text = "Geek_2 gewinnt!"
            elif geek3Score >= TARGET_SCORE:
                winner_text = "Geek_3 gewinnt!"

            if powerup is not None:
                powerup.display(screen, small_font)

            geek1.display(screen)
            geek2.display(screen)
            geek3.display(screen)
            ball.display(screen)

            info_txt = small_font.render(
                f"Ball: {ball.speed:.1f}  |  Power-Ups: [S] Speed, [B] Groß, [M] Magnet",
                True,
                WHITE,
            )
            screen.blit(info_txt, (WIDTH // 2 - info_txt.get_width() // 2, HEIGHT - 24))
        else:
            if win_image is not None:
                img_rect = win_image.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
                screen.blit(win_image, img_rect)

            label = font20.render(winner_text + " - R zum Neustart", True, WHITE)
            label_rect = label.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 160))
            screen.blit(label, label_rect)

        geek1.displayScore(screen, font20, "Geek_1 : ", geek1Score, 210, 20, WHITE)
        geek3.displayScore(screen, font20, "Geek_3 : ", geek3Score, WIDTH // 2, 20, CYAN)
        geek2.displayScore(screen, font20, "Geek_2 : ", geek2Score, WIDTH - 110, 20, WHITE)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    play_pong()