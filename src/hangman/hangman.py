import os
import random
from pathlib import Path
from string import ascii_letters
import pygame

from black_jack.blackjack import IMAGES_DIR, SOUNDS_DIR, ASSET_DIR, BASE_DIR
from guess_the_number.guessnumber import MODULE_DIR

try:
    from jump_and_run.jumpandrun import _find_first_existing
except ImportError:
    def _find_first_existing(paths: list[Path | None]) -> Path | None:
        for path in paths:
            if path is not None and path.exists():
                return path
        return paths[0] if paths else None


def _find_asset(filename: str, patterns: tuple[str, ...], default_dir: Path | None = None) -> Path:
    search_roots = [
        IMAGES_DIR,
        SOUNDS_DIR,
        ASSET_DIR,
        MODULE_DIR,
        BASE_DIR,
        BASE_DIR.parent,
        BASE_DIR.parent.parent,
    ]
    seen_roots: list[Path] = []
    for root in search_roots:
        resolved = root.resolve()
        if resolved not in seen_roots and resolved.exists():
            seen_roots.append(resolved)

    for root in seen_roots:
        direct = root / filename
        if direct.exists():
            return direct
        for pattern in patterns:
            matches = list(root.rglob(pattern))
            if matches:
                return matches[0]

    fallback_root = default_dir if default_dir is not None else IMAGES_DIR
    return fallback_root / filename


WELCOME_PATH: Path | None = _find_first_existing([
    _find_asset(
        "Hangman.webp",
        ("*hangman*.webp", "*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"),
        IMAGES_DIR,
    ),
])

WIN_IMAGE_PATH: Path | None = _find_first_existing([
    _find_asset("Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"), IMAGES_DIR),
])

DRAW_IMAGE_PATH: Path | None = _find_first_existing([
    _find_asset("Draw.gif", ("*draw*.gif", "*draw*.png", "*draw*.jpg", "*sword*.gif", "*sword*.png"), IMAGES_DIR),
])

CLOCK_CLICK_SOUND_PATH: Path | None = _find_first_existing([
    _find_asset(
        "clock_click.mp3",
        ("*clock*click*.mp3", "*tick*.mp3", "*clock*.mp3", "*clock*click*.wav", "*tick*.wav"),
        default_dir=SOUNDS_DIR,
    ),
])
WELCOME_IMAGES_PATH: Path | None = _find_first_existing([
    _find_asset(
        "Welcome.gif",
        ("*welcome.gif","*begin.gif*","*start.gif*"),
    )
])

LOST_IMAGE_PATH: Path | None = _find_first_existing([
    _find_asset("Lost.jpg", ("*lost*.jpg", "*lost*.jpeg", "*lost*.png"), IMAGES_DIR),
    _find_asset("Game Over.gif", ("*game over*.gif", "*gameover*.gif", "*gameover*.jpg", "*gameover*.png"), IMAGES_DIR),
])

WIN_SOUND_PATH: Path | None = _find_first_existing([
    _find_asset(
        "emand_edroff-victory-bell-success-fanfare-576275.mp3",
        ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3", "*win*.wav"),
        default_dir=SOUNDS_DIR,
    ),
])

GAMEOVER_SOUND_PATH: Path | None = _find_first_existing([
    _find_asset(
        "koiroylers-game-over-voice-355993.mp3",
        ("*game-over*.mp3", "*gameover*.mp3", "*game*over*.wav"),
        default_dir=SOUNDS_DIR,
    ),
])

DRAW_SOUND_PATH: Path | None = _find_first_existing([
    _find_asset(
        "freesound_community-draw-sword1-44724.mp3",
        ("*draw-sword*.mp3", "*draw*.mp3", "*sword*.mp3"),
        default_dir=SOUNDS_DIR,
    ),
])

FALSE_ANSWER_SOUND_PATH: Path | None = _find_first_existing([
    _find_asset(
        "Voicy__, Mr. Han-Man!.mp3",
        ("*han-man*.mp3", "*wrong*.mp3", "*false*.mp3", "*error*.mp3"),
        default_dir=SOUNDS_DIR,
    ),
])


def find_win_sound() -> Path | None:
    if WIN_SOUND_PATH is not None and WIN_SOUND_PATH.exists():
        return WIN_SOUND_PATH
    return _find_first_existing([
        _find_asset(
            "emand_edroff-victory-bell-success-fanfare-576275.mp3",
            ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3", "*win*.wav"),
            default_dir=SOUNDS_DIR,
        ),
    ])


def false_answer_sound() -> Path | None:
    if FALSE_ANSWER_SOUND_PATH is not None and FALSE_ANSWER_SOUND_PATH.exists():
        return FALSE_ANSWER_SOUND_PATH
    return _find_first_existing([
        _find_asset(
            "Voicy__, Mr. Han-Man!.mp3",
            ("*han-man*.mp3", "*wrong*.mp3", "*false*.mp3", "*error*.mp3"),
            default_dir=SOUNDS_DIR,
        ),
    ])


def draw_sound() -> Path | None:
    if DRAW_SOUND_PATH is not None and DRAW_SOUND_PATH.exists():
        return DRAW_SOUND_PATH
    return _find_first_existing([
        _find_asset(
            "freesound_community-draw-sword1-44724.mp3",
            ("*draw-sword*.mp3", "*draw*.mp3", "*sword*.mp3"),
            default_dir=SOUNDS_DIR,
        ),
    ])


def _game_over_sound() -> Path | None:
    if GAMEOVER_SOUND_PATH is not None and GAMEOVER_SOUND_PATH.exists():
        return GAMEOVER_SOUND_PATH
    return _find_first_existing([
        _find_asset(
            "universfield-game-over-deep-male-voice-clip-352695.mp3",
            ("*game-over*.mp3", "*gameover*.mp3", "*voice*.mp3"),
            default_dir=SOUNDS_DIR,
        ),
    ])


def _try_set_window_icon(path: Path | None) -> None:
    if path is None or not path.exists():
        return
    try:
        icon = pygame.image.load(str(path))
        pygame.display.set_icon(icon)
    except Exception:
        try:
            from PIL import Image

            with Image.open(path) as img:
                rgba = img.convert("RGBA")
                surface = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA").copy()
                pygame.display.set_icon(surface)
        except Exception:
            pass


def _load_image_or_gif_frames(
    path: Path | None, size: tuple[int, int]
) -> list[tuple[pygame.Surface, int]]:
    if path is None or not path.exists():
        return []

    try:
        from PIL import Image, ImageSequence

        frames: list[tuple[pygame.Surface, int]] = []
        with Image.open(path) as img:
            frame_count = getattr(img, "n_frames", 1)
            if frame_count > 1:
                for frame in ImageSequence.Iterator(img):
                    duration = max(30, int(frame.info.get("duration", 90)))
                    rgba = frame.convert("RGBA")
                    surf = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA").copy()
                    scaled = pygame.transform.smoothscale(surf, size)
                    frames.append((scaled, duration))
                if frames:
                    return frames

            rgba = img.convert("RGBA")
            surf = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA").copy()
            return [(pygame.transform.smoothscale(surf, size), 1000)]
    except Exception:
        pass

    try:
        surf = pygame.image.load(str(path)).convert_alpha()
        return [(pygame.transform.smoothscale(surf, size), 1000)]
    except Exception:
        return []


class Hangman:
    def __init__(self, words_path="./words.txt"):
        pygame.init()
        pygame.font.init()

        self.mixer_ready = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.mixer_ready = True
        except Exception:
            self.mixer_ready = False

        self.width = 520
        self.height = 540
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("The Hangman-Game")
        _try_set_window_icon(WELCOME_PATH)

        self.clock = pygame.time.Clock()
        self.fps = 60

        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.small_font = pygame.font.SysFont("Courier New", 20)

        self.background_color = pygame.Color("brown")
        self.gallow_color = pygame.Color(50, 50, 50)
        self.body_color = pygame.Color(20, 20, 20)

        self.click_sound = self._load_sound(CLOCK_CLICK_SOUND_PATH)
        self.win_sound = self._load_sound(find_win_sound())
        self.draw_sound = self._load_sound(draw_sound())
        self.false_answer_sound = self._load_sound(false_answer_sound())
        self.gameover_sound = self._load_sound(_game_over_sound())

        self.lost_frames = _load_image_or_gif_frames(LOST_IMAGE_PATH, (180, 120))
        self.win_frames = _load_image_or_gif_frames(WIN_IMAGE_PATH, (180, 120))
        self.draw_frames = _load_image_or_gif_frames(DRAW_IMAGE_PATH, (180, 120))

        self.win_frame_idx = 0
        self.win_last_switch_ms = 0

        self.lost_frame_idx = 0
        self.lost_last_switch_ms = 0
        self.draw_frame_idx = 0
        self.draw_last_switch_ms = 0
        self.draw_sound_played = False

        self.words = self._load_words(words_path)
        self.reset_game()

    def _load_sound(self, path: Path | None) -> pygame.mixer.Sound | None:
        if not self.mixer_ready or path is None or not path.exists():
            return None
        try:
            return pygame.mixer.Sound(str(path))
        except Exception:
            return None

    def _play_sound(self, sound: pygame.mixer.Sound | None) -> None:
        if self.mixer_ready and sound is not None:
            try:
                sound.play()
            except Exception:
                pass

    def _load_words(self, path):
        if os.path.exists(str(path)):
            with open(str(path), "r", encoding="utf-8") as file:
                words = [w.strip().lower() for w in file.read().splitlines() if w.strip()]
                if words:
                    return words
        return ["python", "pygame", "computer", "galgenmaennchen", "tastatur"]

    def reset_game(self):
        """Setzt den Spielzustand wieder auf den Ursprung zurück."""
        now = pygame.time.get_ticks()
        self.secret_word = random.choice(self.words)
        self.guessed_word = "*" * len(self.secret_word)
        self.wrong_guesses = []
        self.wrong_guess_count = 0
        self.taking_guess = True
        self.running = True
        self.end_sound_played = False
        self.draw_sound_played = False

        self.win_frame_idx = 0
        self.win_last_switch_ms = now
        self.lost_frame_idx = 0
        self.lost_last_switch_ms = now
        self.draw_frame_idx = 0
        self.draw_last_switch_ms = now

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
        self._play_sound(self.click_sound)
        self._play_sound(self.false_answer_sound)

    def _gallow(self):
        # Bestehender Galgen
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(75, 280, 140, 12))  # Standfuß
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(135, 40, 12, 240))  # Senkrechter Pfosten
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(135, 40, 95, 12))  # Oberer Querbalken
        pygame.draw.rect(self.screen, self.gallow_color, pygame.Rect(220, 40, 10, 35))  # Seil

        # 1. Stütze oben zwischen Pfosten und Querbalken
        pygame.draw.line(self.screen, self.gallow_color, (141, 95), (185, 46), 10)
        # 2. Stütze unten zwischen Standfuß und Pfosten
        pygame.draw.line(self.screen, self.gallow_color, (95, 285), (141, 235), 10)
        # 3. Stütze unten
        pygame.draw.line(self.screen, self.gallow_color, (141, 360), (185, 46), 10)

    def _man_pieces(self):
        # 6 Stufen passend zu Fehlversuche (x/6)
        if self.wrong_guess_count >= 1:  # Kopf
            pygame.draw.circle(self.screen, self.body_color, (225, 97), 22, 4)
        if self.wrong_guess_count >= 2:  # Körper
            pygame.draw.line(self.screen, self.body_color, (225, 119), (225, 185), 5)
        if self.wrong_guess_count >= 3:  # Linker Arm
            pygame.draw.line(self.screen, self.body_color, (225, 135), (190, 168), 5)
        if self.wrong_guess_count >= 4:  # Rechter Arm
            pygame.draw.line(self.screen, self.body_color, (225, 135), (260, 168), 5)
        if self.wrong_guess_count >= 5:  # Linkes Bein
            pygame.draw.line(self.screen, self.body_color, (225, 185), (195, 235), 5)
        if self.wrong_guess_count >= 6:  # Rechtes Bein
            pygame.draw.line(self.screen, self.body_color, (225, 185), (255, 235), 5)

    def _draw_media(self, frames, idx_attr: str, time_attr: str, pos=(320, 160)):
        if not frames:
            return
        idx = getattr(self, idx_attr)
        last_ms = getattr(self, time_attr)
        now = pygame.time.get_ticks()
        _, duration = frames[idx]
        if len(frames) > 1 and now - last_ms >= duration:
            idx = (idx + 1) % len(frames)
            last_ms = now
            setattr(self, idx_attr, idx)
            setattr(self, time_attr, last_ms)
        self.screen.blit(frames[idx][0], pos)

    """Media when Player has Won the Game"""

    def _draw_win_media(self):
        self._draw_media(self.win_frames, "win_frame_idx", "win_last_switch_ms")

    "Media when Player has Lost"

    def _draw_lost_media(self):
        self._draw_media(self.lost_frames, "lost_frame_idx", "lost_last_switch_ms")

    "When is Draw"

    def _draw_draw_media(self):
        self._draw_media(self.draw_frames, "draw_frame_idx", "draw_last_switch_ms")

    def _draw_status_and_messages(self):
        word_surface = self.font.render(f"Wort: {' '.join(self.guessed_word)}", True, (0, 0, 138))
        self.screen.blit(word_surface, (20, 340))

        wrong_text = " ".join(self.wrong_guesses)
        wrong_surface = self.small_font.render(
            f"Fehlversuche ({self.wrong_guess_count}/6): {wrong_text}", True, (150, 0, 0)
        )
        self.screen.blit(wrong_surface, (20, 395))

        if self.guessed_word == self.secret_word:
            self.taking_guess = False
            if not self.end_sound_played:
                self._play_sound(self.win_sound)
                self.end_sound_played = True
            self._draw_win_media()
            pygame.draw.rect(self.screen, (0, 0, 79), (20, 440, 480, 40))
            msg = self.font.render("GEWONNEN! (R = Neustart)", True, (255, 235, 0))
            self.screen.blit(msg, (35, 445))
        elif self.wrong_guess_count >= 6:
            self.taking_guess = False
            if not self.end_sound_played:
                self._play_sound(self.gameover_sound)
                self.end_sound_played = True
            self._draw_lost_media()
            pygame.draw.rect(self.screen, (70, 70, 70), (20, 440, 480, 75))
            msg = self.font.render("VERLOREN! (R = Neustart)", True, (255, 90, 90))
            self.screen.blit(msg, (35, 445))
            secret = self.small_font.render(f"Gesuchtes Wort war : {self.secret_word}", True, (255, 255, 255))
            self.screen.blit(secret, (35, 482))
        else:
            if self.wrong_guess_count == 4:
                if not self.draw_sound_played:
                    self._play_sound(self.draw_sound)
                    self.draw_sound_played = True
                self._draw_draw_media()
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
                        continue
                    if self.taking_guess:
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