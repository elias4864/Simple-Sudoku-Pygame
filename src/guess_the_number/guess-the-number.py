from pathlib import Path
import random
import pygame

WIDTH, HEIGHT = 600, 400
MAX_WRONG_GUESSES = 4
BASE_DIR = Path(__file__).resolve().parents[2]
ASSET_DIR = BASE_DIR / "assets"
WIN_IMAGE_PATH = ASSET_DIR / "images" / "Win.jpg"
LOST_IMAGE_PATH = ASSET_DIR / "images" / "Lost.jpg"


def find_win_sound() -> Path:
    direct = Path(__file__).resolve().parent / "emand_edroff-victory-bell-success-fanfare-576275.mp3"
    if direct.exists():
        return direct

    matches = list(BASE_DIR.rglob("*victory-bell*.mp3")) + list(BASE_DIR.rglob("*win*.mp3"))
    return matches[0] if matches else direct

def find_gameover_sound() -> Path:
    direct = Path(__file__).resolve().parent / "koiroylers-game-over-voice-355993.mp3"
    if direct.exists():
        return direct

    matches = list(BASE_DIR.rglob("*game-over*.mp3")) + list(BASE_DIR.rglob("*gameover*.mp3"))
    return matches[0] if matches else direct


WIN_SOUND_PATH = find_win_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()


def new_round():
    # secret, guess_text, result_image, game_over, status_msg, wrong_guesses
    return random.randint(1, 5), "", None, False, "Guess 1-5 and press Enter", 0


def _load_win_image():
    if not WIN_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(WIN_IMAGE_PATH)).convert()
        return pygame.transform.scale(img, (WIDTH, HEIGHT))
    except pygame.error:
        return None


def _load_lost_image():
    if not LOST_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(LOST_IMAGE_PATH)).convert()
        return pygame.transform.scale(img, (WIDTH, HEIGHT))
    except pygame.error:
        return None


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.init()
        return True
    except pygame.error:
        return False


def _load_win_sound():
    if not WIN_SOUND_PATH.exists() or not _ensure_mixer():
        return None
    try:
        return pygame.mixer.Sound(str(WIN_SOUND_PATH))
    except pygame.error:
        return None


def _load_gameover_sound():
    if not GAMEOVER_SOUND_PATH.exists() or not _ensure_mixer():
        return None
    try:
        return pygame.mixer.Sound(str(GAMEOVER_SOUND_PATH))
    except pygame.error:
        return None


def play_guess_the_number():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Number Guess Game")
    print("Willkommen zum Guess-The-Number Game!")

    win_img = _load_win_image()
    lost_img = _load_lost_image()
    win_sound = _load_win_sound()
    gameover_sound = _load_gameover_sound()
    font = pygame.font.SysFont(None, 36)
    small_font = pygame.font.SysFont(None, 24)
    clock = pygame.time.Clock()

    secret, guess_text, result_image, game_over, status_msg, wrong_guesses = new_round()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif game_over and event.key == pygame.K_r:
                    secret, guess_text, result_image, game_over, status_msg, wrong_guesses = new_round()

                elif not game_over:
                    if event.key == pygame.K_RETURN:
                        if guess_text.isdigit():
                            guess = int(guess_text)
                            if not (1 <= guess <= 5):
                                status_msg = "Enter a number between 1 and 5"
                                guess_text = ""
                            elif guess == secret:
                                result_image = win_img
                                game_over = True
                                status_msg = "Correct! Press R to play again"
                                if win_sound is not None:
                                    win_sound.play()
                            else:
                                wrong_guesses += 1
                                guess_text = ""
                                if wrong_guesses >= MAX_WRONG_GUESSES:
                                    result_image = lost_img
                                    game_over = True
                                    status_msg = f"Out of tries! Number was {secret}. Press R"
                                    if gameover_sound is not None:
                                        gameover_sound.play()
                                elif guess < secret:
                                    status_msg = "Too low! 1 try left"
                                else:
                                    status_msg = "Too high! 1 try left"
                        else:
                            status_msg = "Type a number first"

                    elif event.key == pygame.K_BACKSPACE:
                        guess_text = guess_text[:-1]

                    elif event.unicode.isdigit() and len(guess_text) < 2:
                        guess_text += event.unicode

        if not running:
            break

        screen.fill((30, 30, 30))

        if game_over and result_image:
            screen.blit(result_image, (0, 0))
            restart_hint = small_font.render(
                "Press R to play again or Esc for menu", True, (255, 255, 255)
            )
            screen.blit(restart_hint, (20, 20))
        else:
            prompt = font.render(status_msg, True, (255, 255, 255))
            entry = font.render(guess_text, True, (0, 220, 130))
            prompt_rect = prompt.get_rect(center=(WIDTH // 2, 150))
            entry_rect = entry.get_rect(center=(WIDTH // 2, 205))
            screen.blit(prompt, prompt_rect)
            screen.blit(entry, entry_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    print("Thanks for Playing the guess-the Number Game!")


if __name__ == "__main__":
    play_guess_the_number()