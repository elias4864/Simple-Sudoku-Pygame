import os
import random
from string import ascii_letters

import pygame


class Hangman:
    def __init__(self, words_path="./words.txt"):
        pygame.init()
        pygame.font.init()

        self.width = 520
        self.height = 540
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Hangman")

        self.clock = pygame.time.Clock()
        self.fps = 60

        self.font = pygame.font.SysFont("Courier New", 28, bold=True)
        self.small_font = pygame.font.SysFont("Courier New", 20)

        self.background_color = pygame.Color("white")
        self.gallow_color = pygame.Color(50, 50, 50)
        self.body_color = pygame.Color(20, 20, 20)

        self.words = self._load_words(words_path)
        self.reset_game()

    def _load_words(self, path):
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as file:
                words = [w.strip().lower() for w in file.read().splitlines() if w.strip()]
                if words:
                    return words
        return ["python", "pygame", "computer", "galgenmaennchen", "tastatur"]

    def reset_game(self):
        self.secret_word = random.choice(self.words)
        self.guessed_word = "*" * len(self.secret_word)
        self.wrong_guesses = []
        self.wrong_guess_count = 0
        self.taking_guess = True
        self.running = True

    def _guess_taker(self, guess_letter):
        guess_letter = guess_letter.lower()
        if len(guess_letter) != 1 or guess_letter not in ascii_letters:
            return

        if guess_letter in self.secret_word and guess_letter not in self.guessed_word:
            self._right_guess(guess_letter)
        elif guess_letter not in self.secret_word and guess_letter not in self.wrong_guesses:
            self._wrong_guess(guess_letter)

    def _right_guess(self, guess_letter):
        chars = list(self.guessed_word)
        for index, item in enumerate(self.secret_word):
            if item == guess_letter:
                chars[index] = guess_letter
        self.guessed_word = "".join(chars)

    def _wrong_guess(self, guess_letter):
        self.wrong_guesses.append(guess_letter)
        self.wrong_guess_count += 1

    def _gallow(self):
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(75, 280, 140, 12))
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(135, 40, 12, 240))
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(135, 40, 95, 12))
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(220, 40, 10, 35))

    def _man_pieces(self):
        if self.wrong_guess_count >= 1:
            pygame.draw.circle(self.screen, self.body_color, (225, 97), 22, 4)
        if self.wrong_guess_count >= 2:
            pygame.draw.line(self.screen, self.body_color, (225, 119), (225, 185), 5)
        if self.wrong_guess_count >= 3:
            pygame.draw.line(self.screen, self.body_color, (225, 135), (190, 168), 5)
        if self.wrong_guess_count >= 4:
            pygame.draw.line(self.screen, self.body_color, (225, 135), (260, 168), 5)
        if self.wrong_guess_count >= 5:
            pygame.draw.line(self.screen, self.body_color, (225, 185), (195, 235), 5)
        if self.wrong_guess_count >= 6:
            pygame.draw.line(self.screen, self.body_color, (225, 185), (255, 235), 5)

    def _draw_status_and_messages(self):
        word_surface = self.font.render(f"Wort: {' '.join(self.guessed_word)}", True, (0, 0, 138))
        self.screen.blit(word_surface, (20, 340))

        wrong_text = " ".join(self.wrong_guesses)
        wrong_surface = self.small_font.render(f"Fehlversuche ({self.wrong_guess_count}/6): {wrong_text}", True, (150, 0, 0))
        self.screen.blit(wrong_surface, (20, 395))

        if self.guessed_word == self.secret_word:
            self.taking_guess = False
            pygame.draw.rect(self.screen, (0, 0, 79), (20, 440, 480, 40))
            msg = self.font.render("GEWONNEN! (R = Neustart)", True, (255, 235, 0))
            self.screen.blit(msg, (35, 445))
        elif self.wrong_guess_count >= 6:
            self.taking_guess = False
            pygame.draw.rect(self.screen, (70, 70, 70), (20, 440, 480, 75))
            msg = self.font.render("VERLOREN! (R = Neustart)", True, (255, 90, 90))
            self.screen.blit(msg, (35, 445))
            secret = self.small_font.render(f"Gesuchtes Wort: {self.secret_word}", True, (255, 255, 255))
            self.screen.blit(secret, (35, 482))
        else:
            hint = self.small_font.render("Druecke einen Buchstaben zum Raten", True, (20, 140, 60))
            self.screen.blit(hint, (20, 455))

    def main(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and not self.taking_guess:
                        self.reset_game()
                    elif self.taking_guess:
                        self._guess_taker(event.unicode)

            self.screen.fill(self.background_color)
            self._gallow()
            self._man_pieces()
            self._draw_status_and_messages()

            pygame.display.flip()
            self.clock.tick(self.fps)

        pygame.quit()


if __name__ == "__main__":
    game = Hangman()
    game.main()