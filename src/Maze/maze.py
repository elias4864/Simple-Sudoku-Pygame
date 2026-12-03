from pathlib import Path
from maze_loader import load_walls
import pygame

walls = load_walls(Path(__file__).parent.parent.parent / "maze.txt")

# =====Hintergrund==========
# Definierung Farbe des Spieler
mazerunner = (255, 0, 0)
p2_mazehunter_color = (0, 0, 255)
speed_up_color =(255,255,0)


# ===== Mauern Bausteine =======
# walls = [
#     pygame.Rect(10, 10, 770, 10),
#     pygame.Rect(10, 50, 90, 10),
#     pygame.Rect(170, 50, 50, 10),
#     pygame.Rect(370, 50, 50, 10),
#     pygame.Rect(450, 50, 90, 10),
#     pygame.Rect(90, 90, 90, 10),
#     pygame.Rect(210, 90, 50, 10),
#     pygame.Rect(330, 90, 50, 10),
#     pygame.Rect(450, 90, 250, 10),
#     pygame.Rect(50, 130, 50, 10),
#     pygame.Rect(170, 130, 170, 10),
#     pygame.Rect(370, 130, 130, 10),
#     pygame.Rect(690, 130, 50, 10),
#     pygame.Rect(90, 170, 50, 10),
#     pygame.Rect(170, 170, 50, 10),
#     pygame.Rect(290, 170, 90, 10),
#     pygame.Rect(410, 170, 50, 10),
#     pygame.Rect(570, 170, 130, 10),
#     pygame.Rect(50, 210, 50, 10),
#     pygame.Rect(130, 210, 50, 10),
#     pygame.Rect(250, 210, 90, 10),
#     pygame.Rect(650, 210, 50, 10),
#     pygame.Rect(50, 250, 50, 10),
#     pygame.Rect(130, 250, 130, 10),
#     pygame.Rect(330, 250, 50, 10),
#     pygame.Rect(450, 250, 210, 10),
#     pygame.Rect(690, 250, 50, 10),
#     pygame.Rect(10, 290, 50, 10),
#     pygame.Rect(90, 290, 50, 10),
#     pygame.Rect(170, 290, 130, 10),
#     pygame.Rect(330, 290, 50, 10),
#     pygame.Rect(410, 290, 50, 10),
#     pygame.Rect(570, 290, 130, 10),
#     pygame.Rect(50, 330, 130, 10),
#     pygame.Rect(290, 330, 50, 10),
#     pygame.Rect(370, 330, 50, 10),
#     pygame.Rect(450, 330, 50, 10),
#     pygame.Rect(690, 330, 50, 10),
#     pygame.Rect(90, 370, 50, 10),
#     pygame.Rect(210, 370, 290, 10),
#     pygame.Rect(650, 370, 50, 10),
#     pygame.Rect(730, 370, 50, 10),
#     pygame.Rect(50, 410, 50, 10),
#     pygame.Rect(130, 410, 90, 10),
#     pygame.Rect(250, 410, 50, 10),
#     pygame.Rect(330, 410, 50, 10),
#     pygame.Rect(450, 410, 90, 10),
#     pygame.Rect(570, 410, 170, 10),
#     pygame.Rect(10, 450, 130, 10),
#     pygame.Rect(290, 450, 50, 10),
#     pygame.Rect(650, 450, 50, 10),
#     pygame.Rect(90, 490, 170, 10),
#     pygame.Rect(410, 490, 50, 10),
#     pygame.Rect(530, 490, 130, 10),
#     pygame.Rect(50, 530, 50, 10),
#     pygame.Rect(210, 530, 90, 10),
#     pygame.Rect(330, 530, 90, 10),
#     pygame.Rect(450, 530, 50, 10),
#     pygame.Rect(570, 530, 50, 10),
#     pygame.Rect(650, 530, 90, 10),
#     pygame.Rect(10, 570, 770, 10),
#     pygame.Rect(10, 10, 10, 570),
#     pygame.Rect(50, 50, 10, 130),
#     pygame.Rect(50, 210, 10, 50),
#     pygame.Rect(50, 290, 10, 90),
#     pygame.Rect(50, 450, 10, 50),
#     pygame.Rect(90, 170, 10, 50),
#     pygame.Rect(90, 250, 10, 50),
#     pygame.Rect(90, 370, 10, 50),
#     pygame.Rect(90, 490, 10, 50),
#     pygame.Rect(130, 10, 10, 170),
#     pygame.Rect(130, 250, 10, 50),
#     pygame.Rect(130, 370, 10, 50),
#     pygame.Rect(130, 530, 10, 50),
#     pygame.Rect(170, 50, 10, 50),
#     pygame.Rect(170, 170, 10, 50),
#     pygame.Rect(170, 290, 10, 90),
#     pygame.Rect(170, 410, 10, 130),
#     pygame.Rect(210, 90, 10, 50),
#     pygame.Rect(210, 170, 10, 90),
#     pygame.Rect(210, 330, 10, 130),
#     pygame.Rect(210, 530, 10, 50),
#     pygame.Rect(250, 50, 10, 50),
#     pygame.Rect(250, 130, 10, 90),
#     pygame.Rect(250, 290, 10, 50),
#     pygame.Rect(250, 410, 10, 90),
#     pygame.Rect(290, 10, 10, 90),
#     pygame.Rect(290, 210, 10, 90),
#     pygame.Rect(290, 330, 10, 50),
#     pygame.Rect(290, 450, 10, 90),
#     pygame.Rect(330, 50, 10, 90),
#     pygame.Rect(330, 250, 10, 90),
#     pygame.Rect(330, 410, 10, 50),
#     pygame.Rect(330, 490, 10, 50),
#     pygame.Rect(370, 10, 10, 50),
#     pygame.Rect(370, 130, 10, 130),
#     pygame.Rect(370, 410, 10, 90),
#     pygame.Rect(410, 50, 10, 90),
#     pygame.Rect(410, 170, 10, 170),
#     pygame.Rect(410, 370, 10, 170),
#     pygame.Rect(450, 50, 10, 50),
#     pygame.Rect(450, 170, 10, 50),
#     pygame.Rect(450, 250, 10, 50),
#     pygame.Rect(450, 450, 10, 50),
#     pygame.Rect(450, 530, 10, 50),
#     pygame.Rect(490, 130, 10, 90),
#     pygame.Rect(490, 290, 10, 90),
#     pygame.Rect(490, 410, 10, 130),
#     pygame.Rect(530, 90, 10, 410),
#     pygame.Rect(530, 530, 10, 50),
#     pygame.Rect(570, 10, 10, 50),
#     pygame.Rect(570, 90, 10, 50),
#     pygame.Rect(570, 170, 10, 50),
#     pygame.Rect(570, 290, 10, 90),
#     pygame.Rect(570, 410, 10, 50),
#     pygame.Rect(610, 50, 10, 50),
#     pygame.Rect(610, 130, 10, 50),
#     pygame.Rect(610, 210, 10, 50),
#     pygame.Rect(610, 330, 10, 90),
#     pygame.Rect(610, 450, 10, 90),
#     pygame.Rect(650, 10, 10, 50),
#     pygame.Rect(650, 90, 10, 50),
#     pygame.Rect(650, 170, 10, 50),
#     pygame.Rect(650, 250, 10, 50),
#     pygame.Rect(650, 330, 10, 50),
#     pygame.Rect(650, 410, 10, 50),
#     pygame.Rect(690, 50, 10, 50),
#     pygame.Rect(690, 130, 10, 50),
#     pygame.Rect(690, 210, 10, 50),
#     pygame.Rect(690, 290, 10, 90),
#     pygame.Rect(690, 450, 10, 90),
#     pygame.Rect(730, 10, 10, 130),
#     pygame.Rect(730, 170, 10, 130),
#     pygame.Rect(730, 370, 10, 50),
#     pygame.Rect(730, 450, 10, 90),
#     pygame.Rect(770, 10, 10, 570),
# ]


# ==Game Status für die Wiederholung====
game_state = "playing"
# ==Hunter and Player score=====
h_score = 0
p_score = 0


background = (0, 0, 0)
# Mauer Farbe
wallcolor = (100, 100, 100)
# Ziel Farbe
goalcolor = (0, 255, 0)
# ======Spieler===========

# Spieler Geschwindikeit
player_speed = 5
# Zusatzt Spieler
p2_mazehunter_speed = 5
# Start Punkt des Spieler
player = pygame.Rect(100, 100, 10, 10)
goal = pygame.Rect(700, 500, 30, 30)
p2_mazehunter = pygame.Rect(200, 120, 10, 10)


# =========Das Spiel======

# Spiel Maze Läuft
mazerunning = True
pygame.init()
# Schriftart
font = pygame.font.SysFont(None, 50)
# Nachricht wenn man das Ziel erreicht hat
message = font.render("Du hast gewonnen!", True, (0, 255, 0))
# Nachricht wenn Hunter Spieler Erwischt
p2_message1 = font.render("Du hast verloren!", True, (0, 0, 255))
p2_message2 = font.render("Der Hunter hat dich gefangen!", True, (0, 0, 255))
# Bewegungs Geschwindikeit
clock = pygame.time.Clock()

# Grösse des Bildschirmfenster das sich öffnet
screen = pygame.display.set_mode((800, 640))
# Anzeige des Mazehunters
mazehunter_visible = False

# While Schleife zum Start des Spieles
while mazerunning:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            mazerunning = False
        # Neues Keydown Menü für neue events
        if event.type == pygame.KEYDOWN:
            if game_state == "game_over":
                # Enter um das Spiel Neuzustarten
                if event.key == pygame.K_RETURN:
                    player.topleft = (100, 100)
                    p2_mazehunter.topleft = (200, 120)
                    mazehunter_visible = False
                    game_state = "playing"

                # Wenn Escape gedrückt wird Game Schliest sich
                elif event.key == pygame.K_ESCAPE:
                    mazerunning = False

            elif game_state == "playing" and event.key == pygame.K_p:
                # Wenn P gedrückt wird Hunter wird sichtbar
                mazehunter_visible = True

    screen.fill(background)
    player_score_text = font.render(
        f"Player: {p_score}", True, (255, 0, 0)
    )

    hunter_score_text = font.render(
        f"Hunter: {h_score}", True, (0, 0, 255)
    )

    screen.blit(player_score_text, (100, 605))
    screen.blit(hunter_score_text, (600, 605))
    # Logic falls Hunter oder Player in die Wand laufen
    old_player = player.copy()
    old_mazehunter = p2_mazehunter.copy()
    if game_state == "playing":
        # Bewegungen des Maze Runers bei den Verschiedenen Tasten
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player.x -= player_speed

        if keys[pygame.K_RIGHT]:
            player.x += player_speed

        if keys[pygame.K_UP]:
            player.y -= player_speed

        if keys[pygame.K_DOWN]:
            player.y += player_speed

        # Maze Hunter Bewegungen
        if keys[pygame.K_a]:
            p2_mazehunter.x -= p2_mazehunter_speed
        if keys[pygame.K_d]:
            p2_mazehunter.x += p2_mazehunter_speed
        if keys[pygame.K_w]:
            p2_mazehunter.y -= p2_mazehunter_speed
        if keys[pygame.K_s]:
            p2_mazehunter.y += p2_mazehunter_speed

        if player.colliderect(goal):
            game_state = "game_over"
            p_score += 1

        elif p2_mazehunter.colliderect(player):
            game_state = "game_over"
            h_score += 1
    # Definerung des Letzten Ortes

    # Mazehunter wird Sichtbar
    if mazehunter_visible:
        pygame.draw.rect(screen, p2_mazehunter_color, p2_mazehunter)

    # ====Border Begrenzung=========
    player.x = min(player.x, 790)
    player.x = max(player.x, 0)
    player.y = min(player.y, 590)
    player.y = max(player.y, 0)

    # Was passiert wenn Spieler Genegen die Mauer Fährt
    for wall in walls:
        if player.colliderect(wall):
            player = old_player.copy()

        if p2_mazehunter.colliderect(wall):
            p2_mazehunter = old_mazehunter.copy()

    # Border Begrenzung Maze Hunter
    p2_mazehunter.x = min(p2_mazehunter.x, 790)
    p2_mazehunter.x = max(p2_mazehunter.x, 0)
    p2_mazehunter.y = min(p2_mazehunter.y, 590)
    p2_mazehunter.y = max(p2_mazehunter.y, 0)

    pygame.draw.rect(screen, mazerunner, player)
    pygame.draw.rect(screen, goalcolor, goal)
    # Abruf der Liste um alle Mauern Gleichzeitig erstellen zu können
    for wall in walls:
        pygame.draw.rect(screen, wallcolor, wall)
        # Definierung des Gameover
    if game_state == "game_over":
        # Wenn Player das Ziel erreicht
        if p_score > 0 and player.colliderect(goal):
            end_message = font.render("Player hat gewonnen!", True, (255, 0, 0))
        # Wenn Hunter den Player Fängt
        else:
            end_message = font.render("Hunter hat gewonnen!", True, (0, 0, 255))
        # Restart des Games
        restart_message = pygame.font.SysFont(None, 35).render(
            "Play again: ENTER   |   Quit: ESC", True, (255, 255, 255)
        )
        # Nachricht wenn dasGame Vorbei ist und dann der restart
        screen.blit(end_message, (180, 220))
        screen.blit(restart_message, (150, 300))

        # Nachrichten wenn Spieler oder + P wenn Hunter Gewinnt

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
