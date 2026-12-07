from art_pictures_and_more import *
from art_pictures_and_more.art import Logo
from art_pictures_and_more.game_dixionary import games
from rock_paper_sissirs.rockpapersissors import rock



print(Logo)

playgame = True
while playgame:

    choice_one = input('What do you want Play? "C: Color games" or "B: Black White games" ').lower()

    if choice_one == "c":
        color_choice = input(f'Which Color game you will Play? {games["Color Games"]} ')

    elif choice_one == "b":
        old_choice = input(f'Which Black White Game you will Play? {games["Black White Games"]} ')

        if old_choice == "1":
            print("Black Jack ist noch nicht implementiert")
        elif old_choice == "2":
            rock()

    else:
        print('Please enter "C" for Color Games or "B" for Black White Games')

        choice_one = input('What do you want Play? "C: Color games" or "B: Black White games"').lower()