from art_pictures_and_more import *
from art_pictures_and_more.art import Logo
from art_pictures_and_more.game_dixionary import games
from rock_paper_sissirs.rockpapersissors import rock_paper_scissors
from spezial_jahreszeiten.weihnachtskalender import play_kalendar
from Maze.maze import play_mazerunner
final_score = 0


print(Logo)

playgame = True
while playgame:

    choice_one = input('What do you want Play? "C: Color games" or "B: Black White games" or "Q": Quit ').lower()

    if choice_one == "c":
        color_choice = input(f'Which Color game you will Play? {games["Color Games"]} ')
        if color_choice == "1":
            play_mazerunner()

    elif choice_one == "b":
        old_choice = input(f'Which Black White Game you will Play? {games["Black White Games"]} ')


        if old_choice == "1":
            print("\n" * 100)
            print("Black Jack ist noch nicht implementiert")
        elif old_choice == "2":
            print("\n" * 100)
            rock_paper_scissors()
        elif old_choice == "3":
            print("\n" * 100)
            play_kalendar()

    elif choice_one == "q":
        print("Thanks for playing!")
        playgame = False
    else:
        print('Please enter "C" for Color Games or "B" for Black White Games')

