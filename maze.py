import pygame

#=====Hintergrund==========
#Definierung Farbe des Spieler
mazerunner = (255,0,0)

background = (0,0,0)
# Mauer Farbe
wallcolor = (100, 100,100)
#======Spieler===========

#Spieler Geschwindikeit
player_speed = 5

#Start Punkt des Spieler
player = pygame.Rect(100,100,10,10)


#=========Das Spiel======

#Spiel Maze Läuft
mazerunning = True
pygame.init()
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
    pygame.draw.rect(
        screen,
        mazerunner,
        player
    )


    pygame.display.flip()
    clock.tick(60)







pygame.quit()