from pathlib import Path
import json
import random
import time
import pygame

from main import PROJECT_ROOT

try:
    from snake.snakegame import WIN_IMAGE_PATH
except Exception:
    WIN_IMAGE_PATH = None

WIDTH, HEIGHT = 720, 720
WHITE = (255, 255, 255)
GRAY = (205, 215, 230)
GOLD = (255, 215, 90)
BG = (18, 34, 78)
BLUE = (22, 48, 96)
GREEN = (18, 82, 52)
RED = (86, 22, 34)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = BASE_DIR / "images"
DATA_DIR.mkdir(exist_ok=True)

HIGHSCORE_FILE = DATA_DIR / "highscores.json"
STATS_FILE = DATA_DIR / "statistics.json"
WIN_FILE = IMAGES_DIR / "Win2.gif"
LOST_FILE = IMAGES_DIR / "Lost.jpg"
ARCADE_FILE = IMAGES_DIR / "Arcade Quiz.webp"
GAME_OVER_FILE = IMAGES_DIR / "Game Over.gif"


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    """Durchsucht alle Ordner im Root-Directory."""
    search_roots = [
        PROJECT_ROOT / "assets" / "sounds",
        PROJECT_ROOT / "assets" / "images",
        PROJECT_ROOT / "assets",
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "audio",
        BASE_DIR.parent,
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
    return PROJECT_ROOT / "assets" / "sounds" / filename


WIN_SOUND_PATH = _find_asset(
    "emand_edroff-victory-bell-success-fanfare-576275.mp3",
    ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3", "*win*.wav"),
)
GAMEOVER_SOUND_PATH = _find_asset(
    "koiroylers-game-over-voice-355993.mp3",
    ("*game-over*.mp3", "*gameover*.mp3", "*game_over*.mp3"),
)
GAMEOVER_ALT_SOUND_PATH = _find_asset(
    "universfield-game-over-deep-male-voice-clip-352695.mp3",
    ("*gameover*.mp3", "*game-over-sound*.mp3", "*game_over*.mp3"),
)


def find_win_sound() -> Path:
    return WIN_SOUND_PATH


def gameover_sound() -> Path:
    if GAMEOVER_SOUND_PATH.exists():
        return GAMEOVER_SOUND_PATH
    return GAMEOVER_ALT_SOUND_PATH


def init_audio() -> bool:
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        return True
    except Exception:
        return False


def load_sounds() -> dict[str, pygame.mixer.Sound]:
    sounds: dict[str, pygame.mixer.Sound] = {}
    if not init_audio():
        return sounds

    candidates = {
        "win": (WIN_SOUND_PATH, find_win_sound()),
        "gameover": (GAMEOVER_SOUND_PATH, gameover_sound(), GAMEOVER_ALT_SOUND_PATH),
    }

    for key, paths in candidates.items():
        for path in paths:
            if path and path.exists():
                try:
                    sounds[key] = pygame.mixer.Sound(str(path))
                    break
                except Exception:
                    continue
    return sounds


def play_sound(sounds: dict[str, pygame.mixer.Sound], key: str) -> None:
    snd = sounds.get(key)
    if snd is None:
        return
    try:
        snd.stop()
        snd.play()
    except Exception:
        pass


QUESTION_BANK = {
    "Allgemeinwissen": [
        ("Wie viele Kontinente gibt es üblicherweise?", ["5", "6", "7", "8"], "7", "Die gängige Einteilung zählt sieben Kontinente."),
        ("Welches Metall ist bei Raumtemperatur flüssig?", ["Eisen", "Quecksilber", "Kupfer", "Silber"], "Quecksilber", "Quecksilber ist bei Raumtemperatur flüssig."),
        ("Wie viele Seiten hat ein Hexagon?", ["5", "6", "7", "8"], "6", "Ein Hexagon ist ein Sechseck."),
        ("Welche Sprache spricht man hauptsächlich in Brasilien?", ["Spanisch", "Portugiesisch", "Französisch", "Englisch"], "Portugiesisch", "Brasilien ist das größte portugiesischsprachige Land."),
    ],
    "Geschichte": [
        ("In welchem Jahr fiel die Berliner Mauer?", ["1961", "1989", "1991", "1945"], "1989", "Die Maueröffnung war 1989."),
        ("Wer war der erste römische Kaiser?", ["Julius Caesar", "Augustus", "Nero", "Trajan"], "Augustus", "Augustus gilt als erster römischer Kaiser."),
        ("In welchem Land begann die Renaissance?", ["Frankreich", "Italien", "Deutschland", "Spanien"], "Italien", "Die Renaissance nahm ihren Anfang in Italien."),
    ],
    "Geografie": [
        ("Was ist die Hauptstadt von Frankreich?", ["Berlin", "Paris", "Madrid", "Rom"], "Paris", "Paris ist die Hauptstadt Frankreichs."),
        ("Welcher ist der längste Fluss Afrikas?", ["Kongo", "Nil", "Niger", "Sambesi"], "Nil", "Der Nil gilt traditionell als längster Fluss Afrikas."),
        ("Auf welchem Kontinent liegt Peru?", ["Asien", "Afrika", "Südamerika", "Europa"], "Südamerika", "Peru liegt an der Westküste Südamerikas."),
    ],
    "Wissenschaft": [
        ("Welcher Planet ist der Sonne am nächsten?", ["Venus", "Mars", "Merkur", "Erde"], "Merkur", "Merkur ist der innerste Planet."),
        ("Wie lautet die chemische Formel von Wasser?", ["CO2", "H2O", "O2", "NaCl"], "H2O", "Wasser besteht aus zwei Wasserstoff- und einem Sauerstoffatom."),
        ("Welche Kraft hält uns auf der Erde?", ["Magnetismus", "Reibung", "Gravitation", "Elektrizität"], "Gravitation", "Die Erdanziehung ist Gravitation."),
    ],
    "Sport": [
        ("Wie viele Spieler hat eine Fussballmannschaft gleichzeitig auf dem Feld?", ["9", "10", "11", "12"], "11", "Eine Mannschaft spielt mit elf Spielern."),
        ("Bei welcher Sportart gibt es einen Slam Dunk?", ["Tennis", "Basketball", "Handball", "Golf"], "Basketball", "Der Slam Dunk ist ein Wurf direkt in den Korb."),
        ("Wie viele Ringe hat das olympische Symbol?", ["4", "5", "6", "7"], "5", "Das Symbol zeigt fünf verbundene Ringe."),
    ],
    "Gaming": [
        ("Wie heisst der Held der Super-Mario-Reihe?", ["Sonic", "Mario", "Link", "Kirby"], "Mario", "Mario ist Nintendos bekannte Spielfigur."),
        ("In welchem Spiel baut man mit Blöcken?", ["Minecraft", "FIFA", "Overwatch", "Tetris"], "Minecraft", "Minecraft ist ein Sandbox-Spiel mit Blöcken."),
        ("Welche Firma entwickelte die PlayStation?", ["Nintendo", "Microsoft", "Sony", "Sega"], "Sony", "Die PlayStation stammt von Sony."),
    ],
    "Filme und Serien": [
        ("Wie heisst die Zauberschule in Harry Potter?", ["Beauxbatons", "Hogwarts", "Durmstrang", "Ilvermorny"], "Hogwarts", "Harry Potter besucht Hogwarts."),
        ("In welcher Filmreihe kommt Darth Vader vor?", ["Star Trek", "Star Wars", "Matrix", "Avatar"], "Star Wars", "Darth Vader ist eine Figur aus Star Wars."),
        ("Wie heisst der Cowboy aus Toy Story?", ["Buzz", "Woody", "Andy", "Rex"], "Woody", "Woody ist der Cowboy aus Toy Story."),
    ],
    "Musik": [
        ("Wie viele Tasten hat ein klassisches Klavier meistens?", ["66", "76", "88", "90"], "88", "Ein Standardklavier hat 88 Tasten."),
        ("Welches Instrument hat typischerweise sechs Saiten?", ["Flöte", "Gitarre", "Trompete", "Pauke"], "Gitarre", "Eine gewöhnliche Gitarre hat sechs Saiten."),
        ("Wer wird oft als King of Pop bezeichnet?", ["Elvis Presley", "Michael Jackson", "Prince", "Freddie Mercury"], "Michael Jackson", "Michael Jackson wird als King of Pop bezeichnet."),
    ],
    "Informatik": [
        ("Welche Sprache nutzt das Schlüsselwort def für Funktionen?", ["Java", "Python", "C#", "HTML"], "Python", "In Python beginnt eine Funktionsdefinition mit def."),
        ("Welcher HTTP-Status bedeutet Not Found?", ["200", "301", "403", "404"], "404", "404 bedeutet, dass die Ressource nicht gefunden wurde."),
        ("Welche SQL-Anweisung liest Daten aus einer Tabelle?", ["INSERT", "SELECT", "DELETE", "UPDATE"], "SELECT", "SELECT fragt Daten ab."),
        ("Welcher Linux-Befehl zeigt den aktuellen Ordner?", ["ls", "cd", "pwd", "mkdir"], "pwd", "pwd zeigt das Arbeitsverzeichnis."),
        ("Wofür steht HTML?", ["HyperText Markup Language", "HighText Machine Language", "Home Tool Markup Language", "Hyperlink Text Mode"], "HyperText Markup Language", "HTML ist eine Auszeichnungssprache für Webseiten."),
        ("Welche Datenstruktur arbeitet nach LIFO?", ["Queue", "Stack", "Tree", "Graph"], "Stack", "LIFO bedeutet Last In, First Out."),
    ],
    "Tiere und Natur": [
        ("Welches Tier ist das grösste Säugetier?", ["Elefant", "Blauwal", "Giraffe", "Hai"], "Blauwal", "Der Blauwal ist das grösste bekannte Tier."),
        ("Wie viele Beine hat eine Spinne?", ["6", "8", "10", "12"], "8", "Spinnen gehören zu den Spinnentieren und haben acht Beine."),
        ("Welches Gas nehmen Pflanzen bei der Fotosynthese auf?", ["Sauerstoff", "Stickstoff", "Kohlendioxid", "Helium"], "Kohlendioxid", "Pflanzen nehmen CO2 auf und geben Sauerstoff ab."),
    ],
"Weltraum": [
        ("Welcher Planet hat die meisten bekannten Monde im Sonnensystem?", ["Mars", "Saturn", "Venus", "Merkur"], "Saturn", "Saturn führt das Rennen bei den bekannten Monden regelmässig an."),
        ("Wie heisst unsere Galaxie?", ["Andromeda", "Milchstrasse", "Triangulum", "Sombrero"], "Milchstrasse", "Unser Sonnensystem liegt in der Milchstrasse."),
        ("Welcher Mensch betrat als Erster den Mond?", ["Buzz Aldrin", "Yuri Gagarin", "Neil Armstrong", "Michael Collins"], "Neil Armstrong", "Neil Armstrong betrat 1969 bei Apollo 11 den Mond."),
    ],

"Fussball": [
        (
            "Welcher Fussballspieler ist der Beste?",
            ["Ronaldo", "Messi", "Mbappé", "Neymar"],
            "Messi",
            "Das ist natürlich Geschmackssache – hier als Beispiel gesetzt.",
        ),
        (
            "Wie viele Spieler stehen pro Mannschaft auf dem Platz?",
            ["9", "10", "11", "12"],
            "11",
            "Eine Mannschaft besteht aus zehn Feldspielern und einem Torwart.",
        ),
        (
            "Wie lange dauert ein reguläres Fussballspiel ohne Nachspielzeit?",
            ["60 Minuten", "80 Minuten", "90 Minuten", "100 Minuten"],
            "90 Minuten",
            "Zwei Halbzeiten zu je 45 Minuten.",
        ),
    ],




}

DIFFICULTIES = ["Easy", "Medium", "Hard", "Expert", "Random"]
MODES = ["Quick Quiz", "Endless", "Time Attack", "Survival", "Multiplayer"]
QUESTION_TYPES = ["Multiple Choice", "Richtig oder Falsch", "Zahl erraten", "Fehlendes Wort", "Mehrfachauswahl"]


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
    except (OSError, json.JSONDecodeError):
        return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_image_surface(paths, size=(220, 150)):
    for path in paths:
        if not path:
            continue
        try:
            loaded = pygame.image.load(str(path))
            return pygame.transform.smoothscale(loaded, size)
        except Exception:
            continue
    return None


def load_gif_frames(path: Path | None, size: tuple[int, int]) -> list[tuple[pygame.Surface, int]]:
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


def game(win_surface=None):
    if not pygame.get_init():
        pygame.init()

    screen = win_surface if win_surface is not None else pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("CodeQuiz")

    sounds = load_sounds()

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 30)
    small = pygame.font.SysFont("Arial", 22)
    tiny = pygame.font.SysFont("Arial", 18)

    arcade_surface = load_image_surface((ARCADE_FILE,), size=(160, 64))
    win_img = load_image_surface((WIN_FILE, WIN_IMAGE_PATH), size=(220, 140))
    win_frames = load_gif_frames(WIN_FILE, size=(220, 140))
    gameover_frames = load_gif_frames(GAME_OVER_FILE, size=(220, 140))
    lost_img = load_image_surface((LOST_FILE,), size=(220, 140))

    highscores = load_json(HIGHSCORE_FILE, [])
    stats = load_json(STATS_FILE, {"played": 0, "correct": 0, "answered": 0})
    topics = list(QUESTION_BANK)
    state = "menu"
    menu_items = [
        "Quick Quiz",
        "Kategorie wählen",
        "Schwierigkeit wählen",
        "Spielmodus wählen",
        "Highscores",
        "Statistiken",
        "Beenden",
    ]
    menu_choice = 0
    category = "Alle Themen"
    difficulty = "Random"
    mode = "Quick Quiz"
    questions = []
    q_index = 0
    score = 0
    streak = 0
    lives = 3
    player = 1
    player_scores = [0, 0]
    answer = ""
    selected = []
    feedback = ""
    feedback_until = 0
    round_start = 0
    joker_used = False
    hidden_answers = []
    end_sound_played = False
    finished_at = 0.0
    running = True

    def draw_text(txt, x, y, color=WHITE, f=small):
        surf = f.render(str(txt), True, color)
        screen.blit(surf, (x, y))

    def draw_lines(txt, x, y, max_width, color=WHITE, f=font):
        words, line, yy = txt.split(), "", y
        for word in words:
            test = (line + " " + word).strip()
            if f.size(test)[0] > max_width and line:
                draw_text(line, x, yy, color, f)
                yy += f.get_linesize() + 5
                line = word
            else:
                line = test
        if line:
            draw_text(line, x, yy, color, f)

    def enter_finished_state():
        nonlocal state, end_sound_played, finished_at
        state = "finished"
        finished_at = time.time()
        end_sound_played = False

    def begin_round(chosen_mode=None):
        nonlocal questions, q_index, score, streak, lives, player, player_scores
        nonlocal answer, selected, feedback, round_start, joker_used, hidden_answers, end_sound_played, state, mode
        if chosen_mode:
            mode = chosen_mode
        pool = []
        for topic, qs in QUESTION_BANK.items():
            if category == "Alle Themen" or topic == category:
                pool.extend([(topic, q) for q in qs])
        random.shuffle(pool)
        count = 10 if mode in ("Quick Quiz", "Multiplayer") else (999 if mode == "Endless" else 30)
        questions = pool[:count] if mode != "Endless" else pool * 20
        q_index, score, streak, lives, player = 0, 0, 0, 3, 1
        player_scores = [0, 0]
        answer, selected, feedback = "", [], ""
        joker_used, hidden_answers = False, []
        end_sound_played = False
        round_start = time.time()
        state = "playing"

    def current():
        return questions[q_index]

    def qtype():
        return QUESTION_TYPES[q_index % len(QUESTION_TYPES)]

    def finish_question(correct):
        nonlocal score, streak, lives, q_index, answer, selected, feedback, feedback_until
        nonlocal player, joker_used, hidden_answers
        stats["answered"] += 1
        if correct:
            streak += 1
            points = {"Easy": 10, "Medium": 20, "Hard": 30, "Expert": 50, "Random": 20}[difficulty]
            score += points + (5 * streak if streak >= 3 else 0)
            stats["correct"] += 1
            feedback = f"Richtig! +{points} Punkte"
        else:
            streak = 0
            if mode == "Survival":
                lives -= 1
            score = max(0, score - 5)
            feedback = "Leider falsch."
        feedback_until = time.time() + 1.25
        answer, selected = "", []
        joker_used, hidden_answers = False, []
        if mode == "Multiplayer":
            player_scores[player - 1] = score
            player = 2 if player == 1 else 1
            score = player_scores[player - 1]
        q_index += 1
        if (
            (mode == "Time Attack" and time.time() - round_start >= 60)
            or (mode == "Survival" and lives <= 0)
            or q_index >= len(questions)
        ):
            enter_finished_state()

    while running:
        now = time.time()
        screen.fill(BG if state in ("menu", "category", "difficulty", "mode", "scores", "stats") else BLUE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                if state != "menu":
                    state = "menu"
                else:
                    running = False
                continue

            if state == "menu":
                if event.key in (pygame.K_UP, pygame.K_w):
                    menu_choice = (menu_choice - 1) % len(menu_items)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    menu_choice = (menu_choice + 1) % len(menu_items)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    choice = menu_items[menu_choice]
                    if choice == "Quick Quiz":
                        category = "Alle Themen"
                        begin_round("Quick Quiz")
                    elif choice == "Kategorie wählen":
                        state = "category"
                    elif choice == "Schwierigkeit wählen":
                        state = "difficulty"
                    elif choice == "Spielmodus wählen":
                        state = "mode"
                    elif choice == "Highscores":
                        state = "scores"
                    elif choice == "Statistiken":
                        state = "stats"
                    else:
                        running = False
            elif state == "category":
                if event.key == pygame.K_0:
                    category = topics[9] if len(topics) >= 10 else "Alle Themen"
                    state = "menu"
                elif event.key == pygame.K_a:
                    category = "Alle Themen"
                    state = "menu"
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    i = event.key - pygame.K_1
                    if i < len(topics):
                        category = topics[i]
                        state = "menu"
            elif state == "difficulty":
                if pygame.K_1 <= event.key <= pygame.K_5:
                    difficulty = DIFFICULTIES[event.key - pygame.K_1]
                    state = "menu"
            elif state == "mode":
                if pygame.K_1 <= event.key <= pygame.K_5:
                    mode = MODES[event.key - pygame.K_1]
                    category = "Alle Themen"
                    begin_round(mode)
            elif state == "playing" and now >= feedback_until:
                _topic, q = current()
                kind = qtype()
                if event.key == pygame.K_j and not joker_used and kind in ("Multiple Choice", "Mehrfachauswahl"):
                    joker_used = True
                    wrong = [a for a in q[1] if a != q[2]]
                    hidden_answers = random.sample(wrong, min(2, len(wrong)))
                elif event.key == pygame.K_RETURN:
                    correct_answer = q[2]
                    if kind == "Richtig oder Falsch":
                        correct = answer.strip().lower() in ("r", "richtig", "w", "wahr", "ja")
                    elif kind == "Zahl erraten":
                        target = len(str(correct_answer))
                        try:
                            correct = abs(float(answer) - target) <= 1
                        except ValueError:
                            correct = False
                    elif kind == "Fehlendes Wort":
                        correct = answer.strip().lower() == str(correct_answer).lower()
                    elif kind == "Mehrfachauswahl":
                        correct = set(selected) == {correct_answer}
                    else:
                        correct = (
                            answer.strip().lower() == str(correct_answer).lower()
                            or answer.strip() == str(correct_answer)
                        )
                    finish_question(correct)
                elif event.key == pygame.K_BACKSPACE:
                    answer = answer[:-1]
                elif kind in ("Multiple Choice", "Mehrfachauswahl") and event.key in (
                    pygame.K_1,
                    pygame.K_2,
                    pygame.K_3,
                    pygame.K_4,
                ):
                    idx = event.key - pygame.K_1
                    if idx < len(q[1]) and q[1][idx] not in hidden_answers:
                        answer = q[1][idx]
                        if kind == "Mehrfachauswahl":
                            selected = [answer]
                elif event.unicode and event.unicode.isprintable():
                    answer += event.unicode
            elif state == "finished":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    stats["played"] += 1
                    final_score = max(player_scores) if mode == "Multiplayer" else score
                    highscores.append({"score": final_score, "mode": mode, "category": category})
                    highscores = sorted(highscores, key=lambda x: x["score"], reverse=True)[:10]
                    save_json(HIGHSCORE_FILE, highscores)
                    save_json(STATS_FILE, stats)
                    state = "menu"
            elif state in ("scores", "stats") and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                state = "menu"

        if state == "menu":
            if arcade_surface is not None:
                screen.blit(arcade_surface, (45, 70))
            draw_text("CODEQUIZ", 230, 85, GOLD, font)
            for i, item in enumerate(menu_items):
                draw_text(
                    ("▶ " if i == menu_choice else "  ") + item,
                    210,
                    180 + i * 55,
                    GOLD if i == menu_choice else WHITE,
                    small,
                )
            draw_text("Pfeiltasten + Enter | ESC = Zurück", 160, 630, GRAY, tiny)
        elif state == "category":
            draw_text("Kategorie wählen", 220, 65, GOLD, font)
            draw_text("[A] Alle Themen", 80, 125)
            for i, name in enumerate(topics):
                key_label = "0" if i == 9 else str(i + 1)
                draw_text(f"[{key_label}] {name}", 80, 170 + i * 43)
            draw_text("ESC = Zurück", 80, 650, GRAY, tiny)
        elif state == "difficulty":
            draw_text("Schwierigkeit wählen", 170, 80, GOLD, font)
            for i, name in enumerate(DIFFICULTIES):
                draw_text(f"[{i+1}] {name}", 230, 170 + i * 65)
        elif state == "mode":
            draw_text("Spielmodus wählen", 190, 80, GOLD, font)
            descriptions = [
                "10 Fragen",
                "Bis alle Fragen gespielt sind",
                "60 Sekunden",
                "3 Leben",
                "Zwei Spieler, abwechselnd",
            ]
            for i, name in enumerate(MODES):
                draw_text(f"[{i+1}] {name}", 100, 155 + i * 75)
                draw_text(descriptions[i], 340, 160 + i * 75, GRAY, tiny)
        elif state == "scores":
            draw_text("HIGHSCORES", 235, 75, GOLD, font)
            for i, item in enumerate(highscores[:8]):
                draw_text(f"{i+1}. {item.get('score', 0)} Punkte – {item.get('mode', '')}", 90, 150 + i * 48)
            draw_text("Enter = Zurück", 250, 640, GRAY, tiny)
        elif state == "stats":
            draw_text("STATISTIKEN", 230, 75, GOLD, font)
            draw_text(f"Spiele gespielt: {stats.get('played', 0)}", 150, 190)
            draw_text(f"Beantwortete Fragen: {stats.get('answered', 0)}", 150, 245)
            draw_text(f"Richtige Antworten: {stats.get('correct', 0)}", 150, 300)
            draw_text("Enter = Zurück", 250, 640, GRAY, tiny)
        elif state == "playing":
            if q_index >= len(questions):
                enter_finished_state()
                continue
            topic, q = current()
            kind = qtype()
            elapsed = now - round_start
            remaining = max(0, 60 - int(elapsed))
            if mode == "Time Attack" and remaining <= 0:
                enter_finished_state()
                continue
            draw_text(f"{mode} | {category if category != 'Alle Themen' else topic}", 25, 25, GOLD, small)
            draw_text(f"Frage {q_index+1} | Punkte: {score} | Serie: {streak} | Leben: {lives}", 25, 65, WHITE, tiny)
            if mode == "Time Attack":
                draw_text(f"Zeit: {remaining}s", 580, 65, GOLD, tiny)
            draw_text(f"Spieler {player}" if mode == "Multiplayer" else f"Level: {difficulty}", 25, 95, GRAY, tiny)
            draw_lines(q[0], 35, 175, WIDTH - 70)
            if kind == "Richtig oder Falsch":
                draw_lines(f"Ist „{q[2]}“ die richtige Antwort auf die Frage?", 45, 285, WIDTH - 90, GOLD, small)
                draw_text("Antworte mit R = Richtig oder F = Falsch", 45, 370, GOLD)
            elif kind == "Zahl erraten":
                draw_text("Wie viele Buchstaben hat die richtige Antwort? (Toleranz ±1)", 45, 330, GOLD, tiny)
            elif kind == "Fehlendes Wort":
                draw_text("Gib das fehlende Wort / die Lösung ein", 45, 330, GOLD)
            elif kind == "Mehrfachauswahl":
                draw_text("Wähle alle passenden Antworten aus (1–4)", 45, 330, GOLD)
            else:
                draw_text("Wähle eine Antwort (1–4) oder tippe sie ein:", 45, 330, GOLD)
            if kind in ("Multiple Choice", "Mehrfachauswahl"):
                for i, option in enumerate(q[1]):
                    if option not in hidden_answers:
                        draw_text(f"[{i+1}] {option}", 70, 390 + i * 42, WHITE)
            draw_text("> " + answer, 45, 590, GOLD, small)
            draw_text("ENTER = bestätigen | J = 50:50 Joker | ESC = Menü", 35, 655, GRAY, tiny)
            if feedback and now < feedback_until:
                draw_text(feedback, 230, 615, GREEN if "Richtig" in feedback else GOLD, tiny)
        elif state == "finished":
            if mode == "Multiplayer":
                won_round = max(player_scores) > 0
            elif mode == "Survival":
                won_round = lives > 0 and score > 0
            else:
                won_round = score > 0

            if not end_sound_played:
                play_sound(sounds, "win" if won_round else "gameover")
                end_sound_played = True

            screen.fill(GREEN if won_round else RED)
            title = "Du hast die RUNDE GEWONNEN" if won_round else "Die Runde wurde beendet"
            title_surf = font.render(title, True, GOLD)
            screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 75)))

            frames = win_frames if won_round else gameover_frames
            if frames:
                total_dur = sum(dur for _, dur in frames)
                elapsed_gif = (now - finished_at) % total_dur
                acc = 0.0
                current_frame = frames[0][0]
                for surf, dur in frames:
                    acc += dur
                    if elapsed_gif <= acc:
                        current_frame = surf
                        break
                rect = current_frame.get_rect(center=(WIDTH // 2, 185))
                screen.blit(current_frame, rect)
            else:
                end_img = win_img if won_round else lost_img
                if end_img is not None:
                    rect = end_img.get_rect(center=(WIDTH // 2, 185))
                    screen.blit(end_img, rect)
                else:
                    draw_text(print(f"[Quiz] Kein Game-Over-GIF geladen: {GAME_OVER_FILE} (exists={GAME_OVER_FILE.exists()})"))

            draw_text(f"Endpunktzahl: {max(player_scores) if mode == 'Multiplayer' else score}", 210, 295, WHITE, font)
            draw_text(f"Richtige Antworten insgesamt: {stats.get('correct', 0)}", 130, 345, WHITE)
            if mode == "Survival":
                draw_text(f"Übrige Leben: {lives}", 250, 395)
            if mode == "Multiplayer":
                draw_text(f"Spieler 1: {player_scores[0]} | Spieler 2: {player_scores[1]}", 100, 440, WHITE, small)
            draw_text("ENTER = Hauptmenü", 220, 560, GRAY, small)

        pygame.display.flip()
        clock.tick(60)

    if win_surface is None:
        pygame.quit()


if __name__ == "__main__":
    game()