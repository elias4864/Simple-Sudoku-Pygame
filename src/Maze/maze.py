def play_mazerunner():
    from pathlib import Path
    from Maze.maze_loader import load_walls, load_entities
    import pygame
    import random


    maze_folder = Path(__file__).parent / "maze_data"
    maze_files = list(maze_folder.glob("*.txt"))

    if not maze_files:
        raise FileNotFoundError("Keine Maze-Dateien gefunden!")

    # Zufälliges Maze laden
    def load_random_maze():
        random_maze = random.choice(maze_files)

        walls = load_walls(random_maze)
        entities = load_entities(random_maze)

        return walls, entities

    # Erstes Maze laden
    walls, entities = load_random_maze()



    # =====Hintergrund==========
    # Definierung Farbe des Spieler
    mazerunner = (255, 0, 0)
    p2_mazehunter_color = (0, 0, 255)
    speed_up_color =(255,255,0)


    # ===== Mauern Bausteine =======



    # ==Game Status für die Wiederholung====
    game_state = "playing"
    winner = None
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


    # ===== Figuren aus Maze laden =====

    # Player
    player = pygame.Rect(0, 0, 10, 10)
    player.center = entities["player"]

    # Hunter
    p2_mazehunter = pygame.Rect(0, 0, 10, 10)
    p2_mazehunter.center = entities["hunter"]

    # Goal
    goal = pygame.Rect(0, 0, 30, 30)
    goal.center = entities["goal"]

    # Speedups
    speed_ups = entities["speedups"]
    speed_up_radius = 7

    # Startpositionen speichern
    player_start = player.copy()
    hunter_start = p2_mazehunter.copy()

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
    pygame.display.set_caption("Mazerunner 2 Player")
    # Anzeige des Mazehunters
    mazehunter_visible = False
    #Sichbarkeit des Speed ups definiert mit dem Loader
    speed_up_visible = [True] * len(speed_ups)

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

                        # Neues zufälliges Maze laden
                        walls, entities = load_random_maze()

                        # Player neu positionieren
                        player = pygame.Rect(0, 0, 10, 10)
                        player.center = entities["player"]

                        # Hunter neu positionieren
                        p2_mazehunter = pygame.Rect(0, 0, 10, 10)
                        p2_mazehunter.center = entities["hunter"]

                        # Goal neu positionieren
                        goal = pygame.Rect(0, 0, 30, 30)
                        goal.center = entities["goal"]

                        # Speedups neu laden
                        speed_ups = entities["speedups"]
                        speed_up_visible = [True] * len(speed_ups)

                        # Startpositionen aktualisieren
                        player_start = player.copy()
                        hunter_start = p2_mazehunter.copy()

                        # Geschwindigkeiten zurücksetzen
                        player_speed = 5
                        p2_mazehunter_speed = 5

                        # Spielstatus zurücksetzen
                        mazehunter_visible = False
                        game_state = "playing"
                        winner = None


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
                winner = "player"
                p_score += 1

            elif p2_mazehunter.colliderect(player):
                game_state = "game_over"
                winner = "hunter"
                h_score += 1

            #Speed_Boost definierung
            for i, speed_up in enumerate(speed_ups):

                if speed_up_visible[i]:

                    speed_rect = pygame.Rect(
                        speed_up.x - speed_up_radius,
                        speed_up.y - speed_up_radius,
                        speed_up_radius * 2,
                        speed_up_radius * 2
                    )

                    if player.colliderect(speed_rect):
                        player_speed = 8
                        speed_up_visible[i] = False

                    elif p2_mazehunter.colliderect(speed_rect):
                        p2_mazehunter_speed = 8
                        speed_up_visible[i] = False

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
    # Erstellung der Figur
        pygame.draw.rect(screen, mazerunner, player)
        pygame.draw.rect(screen, goalcolor, goal)

        #Speed_up erstellung
        for i, speed_up in enumerate(speed_ups):
            if speed_up_visible[i]:
                pygame.draw.circle(
                    screen,
                    speed_up_color,
                    (int(speed_up.x), int(speed_up.y)),
                    speed_up_radius
                )

        # Abruf der Liste um alle Mauern Gleichzeitig erstellen zu können
        for wall in walls:
            pygame.draw.rect(screen, wallcolor, wall)
            # Definierung des Gameover
        if game_state == "game_over":
            # Wenn Player das Ziel erreicht
            if winner == "player":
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
