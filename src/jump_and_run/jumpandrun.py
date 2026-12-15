import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Welcome to Jump and Run")

clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)

# Colors
SKY = (135, 206, 235)
GREEN = (50, 180, 80)
DARK_GREEN = (30, 120, 50)
BLUE = (40, 90, 220)
YELLOW = (255, 220, 0)
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)

def jumpandrun():
    # Player initial state function / reset helper
    def reset_game():
        nonlocal player, velocity_y, score, game_won, coins
        player = pygame.Rect(80, 380, 35, 50)
        velocity_y = 0
        score = 0
        game_won = False
        coins = [
            pygame.Rect(230, 330, 20, 20),
            pygame.Rect(450, 260, 20, 20),
            pygame.Rect(700, 190, 20, 20),
        ]

    player = None
    velocity_y = 0
    score = 0
    game_won = False
    coins = []
    reset_game()

    speed = 5
    jump_strength = -13
    gravity = 0.6
    on_ground = False

    # Platforms
    platforms = [
        pygame.Rect(0, 450, 900, 50),
        pygame.Rect(180, 370, 150, 20),
        pygame.Rect(400, 300, 150, 20),
        pygame.Rect(650, 230, 150, 20),
    ]

    # Goal
    goal = pygame.Rect(820, 170, 35, 60)

    running = print_thanks = True

    while running:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                # Restart with 'R'
                if event.key == pygame.K_r:
                    reset_game()
                    print_thanks = True

                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if on_ground and not game_won:
                        velocity_y = jump_strength

        keys = pygame.key.get_pressed()

        if not game_won:
            # Horizontal movement
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.x -= speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.x += speed

            # Keep player inside the screen
            player.left = max(player.left, 0)
            player.right = min(player.right, WIDTH)

            # Vertical movement
            velocity_y += gravity
            player.y += int(velocity_y)

            # Platform collision
            on_ground = False

            for platform in platforms:
                if player.colliderect(platform) and velocity_y >= 0:
                    player.bottom = platform.top
                    velocity_y = 0
                    on_ground = True

            # Collect coins
            for coin in coins[:]:
                if player.colliderect(coin):
                    coins.remove(coin)
                    score += 1

            # Reach the goal
            if player.colliderect(goal):
                game_won = True

            # Restart position if the player falls
            if player.top > HEIGHT:
                player.x = 80
                player.y = 380
                velocity_y = 0

        # Drawing
        screen.fill(SKY)

        # Clouds
        pygame.draw.circle(screen, WHITE, (150, 80), 25)
        pygame.draw.circle(screen, WHITE, (180, 80), 35)
        pygame.draw.circle(screen, WHITE, (215, 80), 25)

        # Platforms
        for platform in platforms:
            pygame.draw.rect(screen, DARK_GREEN, platform)
            pygame.draw.rect(
                screen,
                GREEN,
                (platform.x, platform.y, platform.width, 7)
            )

        # Coins
        for coin in coins:
            pygame.draw.ellipse(screen, YELLOW, coin)

        # Goal flag
        pygame.draw.rect(screen, BLACK, (goal.x, goal.y, 5, goal.height))
        pygame.draw.polygon(
            screen,
            (220, 40, 40),
            [
                (goal.x + 5, goal.y),
                (goal.x + 35, goal.y + 12),
                (goal.x + 5, goal.y + 24),
            ],
        )

        # Player
        pygame.draw.rect(screen, BLUE, player)

        text = font.render(f"Coins: {score}", True, BLACK)
        screen.blit(text, (20, 20))

        if game_won:
            message = font.render(
                "You win! Press 'R' to Restart or ESC to quit.",
                True,
                BLACK
            )
            screen.blit(message, (WIDTH // 2 - 220, 80))
            if print_thanks:
                print("Thanks for Playing Jump and Run")
                print_thanks = False

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    jumpandrun()