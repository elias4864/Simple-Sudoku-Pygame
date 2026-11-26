
import pygame

# 1. Initialize Pygame
pygame.init()

# 2. Set up the display window
WIDTH, HEIGHT = 300, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My First Pygame")

# Set up clock
clock = pygame.time.Clock()

# Player properties
player = pygame.Rect(125, 275, 50, 50)
player_speed = 5

# Colors
BACKGROUND = (100, 30, 30)
PLAYER_COLOR = (300, 50, 50)

# 3. Main Game Loop
running = True

while running:

    # A. Process events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # B. Player movement
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        player.x -= player_speed

    if keys[pygame.K_RIGHT]:
        player.x += player_speed

    if keys[pygame.K_UP]:
        player.y -= player_speed

    if keys[pygame.K_DOWN]:
        player.y += player_speed

    # Keep player inside the window
    player.clamp_ip(screen.get_rect())

    # C. Render graphics
    screen.fill(BACKGROUND)

    pygame.draw.rect(
        screen,
        PLAYER_COLOR,
        player
    )

    # Update display
    pygame.display.flip()

    # 60 FPS
    clock.tick(60)

# 4. Quit Pygame
pygame.quit()
