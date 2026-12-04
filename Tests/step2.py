
import pygame

pygame.init()

RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
E= (123,80,70)

screen = pygame.display.set_mode((640, 240))
pygame.display.set_caption("Different Colors")

background = BLUE

running = True

while running:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                background = RED
            elif event.key == pygame.K_g:
                background = GREEN
            elif event.key == pygame.K_b:
                background = BLUE
            elif event.key == pygame.K_e:
                background = E

    screen.fill(background)
    pygame.display.update()

pygame.quit()
