import pygame

pygame.init()

# Font that is used to render the text
font20 = pygame.font.Font('freesansbold.ttf', 20)

# RGB values of standard colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
CYAN = (0, 200, 255)

# Basic parameters of the screen
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong - 3 Geeks")

clock = pygame.time.Clock()
FPS = 30


class Striker:
    def __init__(self, posx, posy, width, height, speed, color):
        self.posx = posx
        self.posy = posy
        self.width = width
        self.height = height
        self.speed = speed
        self.color = color
        self.geekRect = pygame.Rect(posx, posy, width, height)

    def display(self):
        pygame.draw.rect(screen, self.color, self.geekRect)

    def update(self, yFac):
        self.posy += self.speed * yFac

        if self.posy <= 0:
            self.posy = 0
        elif self.posy + self.height >= HEIGHT:
            self.posy = HEIGHT - self.height

        self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def displayScore(self, text, score, x, y, color):
        rendered = font20.render(text + str(score), True, color)
        textRect = rendered.get_rect()
        textRect.center = (x, y)
        screen.blit(rendered, textRect)

    def getRect(self):
        return self.geekRect


class Ball:
    def __init__(self, posx, posy, radius, speed, color):
        self.posx = posx
        self.posy = posy
        self.radius = radius
        self.speed = speed
        self.color = color
        self.xFac = 1
        self.yFac = -1
        self.firstTime = 1

    def display(self):
        pygame.draw.circle(screen, self.color, (int(self.posx), int(self.posy)), self.radius)

    def update(self):
        self.posx += self.speed * self.xFac
        self.posy += self.speed * self.yFac

        if self.posy <= 0 or self.posy >= HEIGHT:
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
        self.posx = WIDTH // 2
        self.posy = HEIGHT // 2
        self.xFac *= -1
        self.firstTime = 1

    def hit(self):
        self.xFac *= -1

    def getRect(self):
        return pygame.Rect(
            int(self.posx - self.radius),
            int(self.posy - self.radius),
            self.radius * 2,
            self.radius * 2,
        )


def main():
    running = True

    # Striker definieren (geek3 sitzt in der Mitte)
    geek1 = Striker(20, 0, 10, 100, 10, GREEN)
    geek2 = Striker(WIDTH - 30, 0, 10, 100, 10, GREEN)
    geek3 = Striker(WIDTH // 2 - 5, HEIGHT // 2 - 50, 10, 100, 10, CYAN)
    ball = Ball(WIDTH // 2, HEIGHT // 2, 7, 7, WHITE)

    listOfGeeks = [geek1, geek2, geek3]

    geek1Score, geek2Score, geek3Score = 0, 0, 0
    geek1YFac, geek2YFac, geek3YFac = 0, 0, 0
    lastTouch = None

    while running:
        screen.fill(BLACK)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                # Geek 2: Pfeil hoch / runter
                if event.key == pygame.K_UP:
                    geek2YFac = -1
                if event.key == pygame.K_DOWN:
                    geek2YFac = 1
                # Geek 1: W / S
                if event.key == pygame.K_w:
                    geek1YFac = -1
                if event.key == pygame.K_s:
                    geek1YFac = 1
                # Geek 3: I / K
                if event.key == pygame.K_i:
                    geek3YFac = -1
                if event.key == pygame.K_k:
                    geek3YFac = 1

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    geek2YFac = 0
                if event.key in (pygame.K_w, pygame.K_s):
                    geek1YFac = 0
                if event.key in (pygame.K_i, pygame.K_k):
                    geek3YFac = 0

        # Kollisionserkennung und merken, wer den Ball zuletzt berührt hat
        for idx, geek in enumerate(listOfGeeks, start=1):
            if ball.getRect().colliderect(geek.getRect()):
                ball.hit()
                lastTouch = idx

        # Positionen aktualisieren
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

        # Objekte anzeigen
        geek1.display()
        geek2.display()
        geek3.display()
        ball.display()

        # Punktestände anzeigen (ohne Überlappung)
        geek1.displayScore("Geek_1 : ", geek1Score, 110, 20, WHITE)
        geek3.displayScore("Geek_3 : ", geek3Score, WIDTH // 2, 20, CYAN)
        geek2.displayScore("Geek_2 : ", geek2Score, WIDTH - 110, 20, WHITE)

        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
    pygame.quit()