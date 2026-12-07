import random
import pygame

pygame.init()
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Number Guess Game")

secret = random.randint(1, 5)
guess_text = ""
result_image = None
game_over = False

# Load the image shown when the game finishes
win_img = pygame.image.load("../../Win.jpg").convert()
win_img = pygame.transform.scale(win_img, (WIDTH, HEIGHT))

font = pygame.font.SysFont(None, 36)
clock = pygame.time.Clock()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and not game_over:
            if event.key == pygame.K_RETURN and guess_text.isdigit():
                if int(guess_text) == secret:
                    result_image = win_img
                    game_over = True
                else:
                    guess_text = ""
            elif event.key == pygame.K_BACKSPACE:
                guess_text = guess_text[:-1]
            elif event.unicode.isdigit():
                guess_text += event.unicode

    screen.fill((30, 30, 30))

    if game_over and result_image:
        screen.blit(result_image, (0, 0))
    else:
        prompt = font.render("Guess 1-5 + Enter:", True, (255, 255, 255))
        entry = font.render(guess_text, True, (0, 220, 130))
        screen.blit(prompt, (150, 140))
        screen.blit(entry, (280, 190))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
