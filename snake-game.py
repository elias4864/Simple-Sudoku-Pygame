import random
import pygame

pygame.init()

WIDTH = 600
HEIGHT = 400
CELL_SIZE = 20
FPS = 10

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GREEN = (70, 200, 90)
RED = (230, 60, 70)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()

font = pygame.font.Font(None, 30)
message_font = pygame.font.Font(None, 40)
small_font = pygame.font.Font(None, 24)