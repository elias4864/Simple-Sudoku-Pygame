from art_pictures_and_more import *
from art_pictures_and_more.art import Logo
from art_pictures_and_more.game_dixionary import games

print(Logo)

playgame = True
while playgame:

    choice_one = input('What do you want Play? "C: Color games" or "B: Black White games"').lower()

    if choice_one == "c":
            input(f'Wich Color game you will Play?{games["Color Games"]}')



    elif choice_one == "b":
        input(f'Wich Black White Game you will Play?{games["Black White Games"]}')






    else:
        print('Pleas enter "C" for Color Games or "B" for Black White Games')
        choice_one = input('What do you want Play? "C: Color games" or "B: Black White games"').lower()