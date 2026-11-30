import pygame

#=====Hintergrund==========
#Definierung Farbe des Spieler
mazerunner = (255,0,0)

#===== Mauern Bausteine =======
walls = [
    # Obere Mauern
    pygame.Rect(150, 100, 500, 20),
    pygame.Rect(150, 100, 20, 150),
    pygame.Rect(300, 100, 20, 150),
    pygame.Rect(500, 100, 20, 150),

    # Mittlere Mauern
    pygame.Rect(150, 250, 170, 20),
    pygame.Rect(400, 250, 250, 20),
    pygame.Rect(630, 250, 20, 150),

    # Untere Mauern
    pygame.Rect(150, 350, 20, 150),
    pygame.Rect(150, 480, 300, 20),
    pygame.Rect(400, 350, 20, 150),
    pygame.Rect(550, 350, 20, 150),

    # Rechte Seite
    pygame.Rect(550, 480, 200, 20),
    pygame.Rect(730, 350, 20, 150)
]






background = (0,0,0)
# Mauer Farbe
wallcolor = (100, 100,100)
# Ziel Farbe
goalcolor =(0,255,0)
#======Spieler===========

#Spieler Geschwindikeit
player_speed = 5

#Start Punkt des Spieler
player = pygame.Rect(100,100,10,10)
goal = pygame.Rect(700,500,30,30)



#=========Das Spiel======

#Spiel Maze Läuft
mazerunning = True
pygame.init()
#Schriftart
font = pygame.font.SysFont(None, 50)
#Nachricht wenn man das Ziel erreicht hat
message = font.render("Du hast gewonnen!", True, (0, 255, 0))
#Bewegungs Geschwindikeit
clock = pygame.time.Clock()

#Grösse des Bildschirmfenster das sich öffnet
screen =pygame.display.set_mode((800,600))



#While Schleife zum Start des Spieles
while mazerunning:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            mazerunning = False

    screen.fill(background)

    old_player = player.copy()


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


    #====Border Begrenzung=========
    if player.x > 790:
        player.x=790
    if player.x < 0 :
        player.x= 0
    if player.y > 590:
        player.y=590
    if player.y < 0 :
        player.y= 0

    for wall in walls:
        if player.colliderect(wall):
            player = old_player.copy()



    pygame.draw.rect(
        screen,
        mazerunner,
        player
    )
    pygame.draw.rect(
        screen,
        goalcolor,
        goal
    )
    # Abruf der Liste um alle Mauern Gleichzeitig erstellen zu können
    for wall in walls:
        pygame.draw.rect(
            screen,
            wallcolor,
            wall
        )


    if player.colliderect(goal):
        screen.blit(message, (250, 250))
    pygame.display.flip()
    clock.tick(60)







pygame.quit()