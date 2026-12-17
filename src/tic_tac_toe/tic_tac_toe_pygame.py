
from sys import path
from pathlib import Path

import pygame as pg
import sys
from random import randint

#Fenster Grösse in Pixeln
WIN_SIZE = 456
#Zellen Grösse ist die Windows Grösse / 3
CELL_SIZE = WIN_SIZE // 3
# Idee 0 = Kreis un 1 = X (Binär system)
# 1 oder 0 = INF
INF = float("inf")
#Vektor Als umgebung
vec2 = pg.math.Vector2

ASSET_DIR = Path(__file__).resolve().parent / "assets"

CELL_CENTER = vec2(CELL_SIZE/2)

#Spiel Logik
class TicTacToe:

    #Bilder Einfügen
    def __init__(self,game):
        self.game = game
        self.field_image = self.get_scaled_image(path='assets/Background.png', res=[WIN_SIZE] *2)
        self.O_image = self.get_scaled_image(path='assets/circle.png', res=[CELL_SIZE] *2)
        self.X_image = self.get_scaled_image(path='assets/cross.png', res=[CELL_SIZE] *2)
        #Spiel Feld 1 = X 0 = O
        self.game_array =[[INF,INF,INF],
                          [INF,INF,INF],
                          [INF,INF,INF]]
        self.player = randint(0,1)
        # Checker ob Jemand Gewonnen hat Quer dann diagonal
        self.line_indices_array =[[(0,0), (0,1),(0,2)],
                                  [(1,0), (1,1),(1,2)],
                                  [(2,0), (2,1),(2,2)],
                                  [(0,0), (1,1), (2,2)],
                                  [(0,2),(1,1),(2,0)],
                                  [(0,0),(1,0),(2,0)],
                                  [(0,1),(1,1),(2,1)],
                                  [(0,2),(1,2),(2,2)]]
        self.winner = None
        self.game_steps = 0
        self.font =pg.font.SysFont('Verdana', CELL_SIZE //4,True)

        #Überprüfung eines Gewinners
    def check_winner(self):
        for line_indices in self.line_indices_array:
            sum_line =sum([self.game_array [i][j] for i,j in line_indices])
            if sum_line in {0, 3}:
                self.winner ='XO'[sum_line == 0]
                self.winner_line = [vec2(line_indices[0][::-1]) * CELL_SIZE + CELL_CENTER,
                                    vec2(line_indices[2][::-1]) * CELL_SIZE + CELL_CENTER]

    # Game Prozess
    def run_game_process(self, mouse_pos):
        #Über welcher zelle genau der Mauszeiger oder Finger ist
        current_cell = vec2(mouse_pos)// CELL_SIZE
        col, row = map(int, current_cell)

        # Prüfen ob die Maus innerhalb des Spielfelds ist
        if 0 <= row < 3 and 0 <= col < 3:
            if self.game_array[row][col] == INF:
                self.game_array[row][col] = self.player
                self.player = not self.player
                self.game_steps += 1
                self.check_winner()

    def draw_objekts(self):
        for y,row in enumerate(self.game_array):
            for x, obj in enumerate(row):
                if obj != INF:
                    self.game.screen.blit(self.X_image if obj else self.O_image,vec2(x,y)* CELL_SIZE)

    def draw_winner(self):
        if self.winner:
            pg.draw.line(self.game.screen,'red', *self.winner_line, CELL_SIZE // 8)
            label = self.font.render(f'Player"{self.winner}"wins!', True, 'green', )
            label2 = self.font.render(' Enter To Restart', True, 'green', )

            self.game.screen.blit(label, (WIN_SIZE // 2 - label.get_width() // 2, WIN_SIZE // 2 - CELL_SIZE // 4))
            self.game.screen.blit(label2, (WIN_SIZE // 2 - label2.get_width() // 2, WIN_SIZE // 2))

    @staticmethod
    def get_scaled_image(path, res):
        img = pg.image.load(str(ASSET_DIR / Path(path).name))
        return pg.transform.smoothscale(img,res)

    # Wer ist dran definierung
    def print_caption(self):
        pg.display.set_caption(f'Player"{"OX"[self.player]}"turn!')
        if self.winner:
            pg.display.set_caption(f'Player"{self.winner}"wins! Press Enter to Restart')
        elif self.game_steps == 9:
            pg.display.set_caption(f'Game Over! Press Enter to Restart')

    def draw(self):
        self.game.screen.blit(self.field_image, (0, 0))
        self.draw_objekts()
        self.draw_winner()

    def run(self):
        self.print_caption()
        self.draw()


# Klasse um mehrere functionen gleichzeitig Auszuführen Spiel Verwaltung
class Game:
    # Wird beim Erstellen eines Game-Objekts automatisch aufgerufen
    def __init__(self):
        pg.init()
        # Erstellt ein Fenster in der Grösse 900 * 900 also zweimal WIN SIZE
        self.screen = pg.display.set_mode([WIN_SIZE] * 2)
        #FPS Begrenzung
        self.clock = pg.time.Clock()
        self.tic_tac_toe = TicTacToe(self)
        self.running = True

    # Neues Spiel starten
    def new_game(self):
        self.tic_tac_toe = TicTacToe(self)

    #Überprüft ereignisse Key down oder usw.
    def check_events(self):
        for event in pg.event.get():
            #Prüfung ob der nutzter das Fenster Schliesen möchte
            if event.type == pg.QUIT:
                self.running = False

            #Prüfung ob die linke Maustaste gedrückt wurde
            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.tic_tac_toe.run_game_process(event.pos)

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RETURN:
                    self.new_game()
                elif event.key == pg.K_ESCAPE:
                    self.running = False

    # Haupt fuktion führt das Spiel aus
    def run(self):
        while self.running:
            self.screen.fill((255, 255, 255))

            self.tic_tac_toe.run()
            self.check_events()
            pg.display.update()
            self.clock.tick(60)
        pg.quit()


def play_tic_tac_toe_pygame() -> None:
    game = Game()
    game.run()


#Klasse Starten
if __name__ == '__main__':
    game = Game()
    game.run()
