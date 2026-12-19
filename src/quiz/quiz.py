import json
import random
import time
from pathlib import Path

import pygame

WIDTH, HEIGHT = 720, 720
WHITE = (255, 255, 255)
GRAY = (205, 215, 230)
GOLD = (255, 215, 90)
BG = (18, 34, 78)
BLUE = (22, 48, 96)
GREEN = (18, 82, 52)
RED = (86, 22, 34)
DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)
HIGHSCORE_FILE = DATA_DIR / "highscores.json"
STATS_FILE = DATA_DIR / "statistics.json"

# Fragenformat: Frage, Antwortmöglichkeiten, richtige Antwort(en), Erklärung
QUESTION_BANK = {
    "Allgemeinwissen": [
        (
            "Wie viele Kontinente gibt es üblicherweise?",
            ["5", "6", "7", "8"],
            "7",
            "Die gängige Einteilung zählt sieben Kontinente.",
        ),
        (
            "Welches Metall ist bei Raumtemperatur flüssig?",
            ["Eisen", "Quecksilber", "Kupfer", "Silber"],
            "Quecksilber",
            "Quecksilber ist bei Raumtemperatur flüssig.",
        ),
        (
            "Wie viele Seiten hat ein Hexagon?",
            ["5", "6", "7", "8"],
            "6",
            "Ein Hexagon ist ein Sechseck.",
        ),
        (
            "Welche Sprache spricht man hauptsächlich in Brasilien?",
            ["Spanisch", "Portugiesisch", "Französisch", "Englisch"],
            "Portugiesisch",
            "Brasilien ist das größte portugiesischsprachige Land.",
        ),
    ],
    "Geschichte": [
        (
            "In welchem Jahr fiel die Berliner Mauer?",
            ["1961", "1989", "1991", "1945"],
            "1989",
            "Die Maueröffnung war 1989.",
        ),
        (
            "Wer war der erste römische Kaiser?",
            ["Julius Caesar", "Augustus", "Nero", "Trajan"],
            "Augustus",
            "Augustus gilt als erster römischer Kaiser.",
        ),
        (
            "In welchem Land begann die Renaissance?",
            ["Frankreich", "Italien", "Deutschland", "Spanien"],
            "Italien",
            "Die Renaissance nahm ihren Anfang in Italien.",
        ),
    ],
    "Geografie": [
        (
            "Was ist die Hauptstadt von Frankreich?",
            ["Berlin", "Paris", "Madrid", "Rom"],
            "Paris",
            "Paris ist die Hauptstadt Frankreichs.",
        ),
        (
            "Welcher ist der längste Fluss Afrikas?",
            ["Kongo", "Nil", "Niger", "Sambesi"],
            "Nil",
            "Der Nil gilt traditionell als längster Fluss Afrikas.",
        ),
        (
            "Auf welchem Kontinent liegt Peru?",
            ["Asien", "Afrika", "Südamerika", "Europa"],
            "Südamerika",
            "Peru liegt an der Westküste Südamerikas.",
        ),
    ],
    "Wissenschaft": [
        (
            "Welcher Planet ist der Sonne am nächsten?",
            ["Venus", "Mars", "Merkur", "Erde"],
            "Merkur",
            "Merkur ist der innerste Planet.",
        ),
        (
            "Wie lautet die chemische Formel von Wasser?",
            ["CO2", "H2O", "O2", "NaCl"],
            "H2O",
            "Wasser besteht aus zwei Wasserstoff- und einem Sauerstoffatom.",
        ),
        (
            "Welche Kraft hält uns auf der Erde?",
            ["Magnetismus", "Reibung", "Gravitation", "Elektrizität"],
            "Gravitation",
            "Die Erdanziehung ist Gravitation.",
        ),
    ],
    "Sport": [
        (
            "Wie viele Spieler hat eine Fussballmannschaft gleichzeitig auf dem Feld?",
            ["9", "10", "11", "12"],
            "11",
            "Eine Mannschaft spielt mit elf Spielern.",
        ),
        (
            "Bei welcher Sportart gibt es einen Slam Dunk?",
            ["Tennis", "Basketball", "Handball", "Golf"],
            "Basketball",
            "Der Slam Dunk ist ein Wurf direkt in den Korb.",
        ),
        (
            "Wie viele Ringe hat das olympische Symbol?",
            ["4", "5", "6", "7"],
            "5",
            "Das Symbol zeigt fünf verbundene Ringe.",
        ),
    ],
    "Gaming": [
        (
            "Wie heisst der Held der Super-Mario-Reihe?",
            ["Sonic", "Mario", "Link", "Kirby"],
            "Mario",
            "Mario ist Nintendos bekannte Spielfigur.",
        ),
        (
            "In welchem Spiel baut man mit Blöcken?",
            ["Minecraft", "FIFA", "Overwatch", "Tetris"],
            "Minecraft",
            "Minecraft ist ein Sandbox-Spiel mit Blöcken.",
        ),
        (
            "Welche Firma entwickelte die PlayStation?",
            ["Nintendo", "Microsoft", "Sony", "Sega"],
            "Sony",
            "Die PlayStation stammt von Sony.",
        ),
    ],
    "Filme und Serien": [
        (
            "Wie heisst die Zauberschule in Harry Potter?",
            ["Beauxbatons", "Hogwarts", "Durmstrang", "Ilvermorny"],
            "Hogwarts",
            "Harry Potter besucht Hogwarts.",
        ),
        (
            "In welcher Filmreihe kommt Darth Vader vor?",
            ["Star Trek", "Star Wars", "Matrix", "Avatar"],
            "Star Wars",
            "Darth Vader ist eine Figur aus Star Wars.",
        ),
        (
            "Wie heisst der Cowboy aus Toy Story?",
            ["Buzz", "Woody", "Andy", "Rex"],
            "Woody",
            "Woody ist der Cowboy aus Toy Story.",
        ),
    ],
    "Musik": [
        (
            "Wie viele Tasten hat ein klassisches Klavier meistens?",
            ["66", "76", "88", "90"],
            "88",
            "Ein Standardklavier hat 88 Tasten.",
        ),
        (
            "Welches Instrument hat typischerweise sechs Saiten?",
            ["Flöte", "Gitarre", "Trompete", "Pauke"],
            "Gitarre",
            "Eine gewöhnliche Gitarre hat sechs Saiten.",
        ),
        (
            "Wer wird oft als King of Pop bezeichnet?",
            ["Elvis Presley", "Michael Jackson", "Prince", "Freddie Mercury"],
            "Michael Jackson",
            "Michael Jackson wird als King of Pop bezeichnet.",
        ),
    ],
    "Informatik": [
        (
            "Welche Sprache nutzt das Schlüsselwort def für Funktionen?",
            ["Java", "Python", "C#", "HTML"],
            "Python",
            "In Python beginnt eine Funktionsdefinition mit def.",
        ),
        (
            "Welcher HTTP-Status bedeutet Not Found?",
            ["200", "301", "403", "404"],
            "404",
            "404 bedeutet, dass die Ressource nicht gefunden wurde.",
        ),
        (
            "Welche SQL-Anweisung liest Daten aus einer Tabelle?",
            ["INSERT", "SELECT", "DELETE", "UPDATE"],
            "SELECT",
            "SELECT fragt Daten ab.",
        ),
        (
            "Welcher Linux-Befehl zeigt den aktuellen Ordner?",
            ["ls", "cd", "pwd", "mkdir"],
            "pwd",
            "pwd zeigt das Arbeitsverzeichnis.",
        ),
        (
            "Wofür steht HTML?",
            [
                "HyperText Markup Language",
                "HighText Machine Language",
                "Home Tool Markup Language",
                "Hyperlink Text Mode",
            ],
            "HyperText Markup Language",
            "HTML ist eine Auszeichnungssprache für Webseiten.",
        ),
        (
            "Welche Datenstruktur arbeitet nach LIFO?",
            ["Queue", "Stack", "Tree", "Graph"],
            "Stack",
            "LIFO bedeutet Last In, First Out.",
        ),
    ],
    "Tiere und Natur": [
        (
            "Welches Tier ist das grösste Säugetier?",
            ["Elefant", "Blauwal", "Giraffe", "Hai"],
            "Blauwal",
            "Der Blauwal ist das grösste bekannte Tier.",
        ),
        (
            "Wie viele Beine hat eine Spinne?",
            ["6", "8", "10", "12"],
            "8",
            "Spinnen gehören zu den Spinnentieren und haben acht Beine.",
        ),
        (
            "Welches Gas nehmen Pflanzen bei der Fotosynthese auf?",
            ["Sauerstoff", "Stickstoff", "Kohlendioxid", "Helium"],
            "Kohlendioxid",
            "Pflanzen nehmen CO2 auf und geben Sauerstoff ab.",
        ),
    ],
}
DIFFICULTIES = ["Easy", "Medium", "Hard", "Expert", "Random"]
MODES = ["Quick Quiz", "Endless", "Time Attack", "Survival", "Multiplayer"]
QUESTION_TYPES = [
    "Multiple Choice",
    "Richtig oder Falsch",
    "Zahl erraten",
    "Fehlendes Wort",
    "Mehrfachauswahl",
]


def load_json(path, default):
    try:
        return (
            json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
        )
    except (OSError, json.JSONDecodeError):
        return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def game():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Arcade Quiz")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 30)
    small = pygame.font.SysFont("Arial", 22)
    tiny = pygame.font.SysFont("Arial", 18)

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
    question_start = 0
    round_start = 0
    joker_used = False
    hidden_answers = []
    used = set()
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

    def begin_round(chosen_mode=None):
        nonlocal questions, q_index, score, streak, lives, player, player_scores
        nonlocal \
            answer, \
            selected, \
            feedback, \
            question_start, \
            round_start, \
            joker_used, \
            hidden_answers, \
            used, \
            state, \
            mode
        if chosen_mode:
            mode = chosen_mode
        pool = []
        for topic, qs in QUESTION_BANK.items():
            if category == "Alle Themen" or topic == category:
                pool.extend([(topic, q) for q in qs])
        random.shuffle(pool)
        count = (
            10
            if mode in ("Quick Quiz", "Multiplayer")
            else (999 if mode == "Endless" else 30)
        )
        questions = pool[:count] if mode != "Endless" else pool * 20
        if difficulty == "Random":
            pass
        else:
            # Derzeit gibt es keine getrennten Schwierigkeits-Tags in der lokalen Fragenbank.
            pass
        q_index, score, streak, lives, player = 0, 0, 0, 3, 1
        player_scores = [0, 0]
        answer, selected, feedback = "", [], ""
        joker_used, hidden_answers, used = False, [], set()
        question_start = round_start = time.time()
        state = "playing"

    def current():
        """Gibt Thema und Fragedaten einheitlich als Zweier-Tupel zurück."""
        return questions[q_index]

    def qtype():
        return QUESTION_TYPES[q_index % len(QUESTION_TYPES)]

    def finish_question(correct):
        nonlocal \
            score, \
            streak, \
            lives, \
            q_index, \
            answer, \
            selected, \
            feedback, \
            feedback_until
        nonlocal player, state, joker_used
        stats["answered"] += 1
        if correct:
            streak += 1
            points = {"Easy": 10, "Medium": 20, "Hard": 30, "Expert": 50, "Random": 20}[
                difficulty
            ]
            score += points + (5 * streak if streak >= 3 else 0)
            stats["correct"] += 1
            feedback = f"Richtig! +{points} Punkte"
        else:
            streak = 0
            lives -= 1 if mode == "Survival" else 0
            score = max(0, score - 5)
            feedback = "Leider falsch."
        feedback_until = time.time() + 1.25
        answer, selected = "", []
        joker_used = False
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
            state = "finished"

    while running:
        now = time.time()
        screen.fill(
            BG
            if state in ("menu", "category", "difficulty", "mode", "scores", "stats")
            else BLUE
        )
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                if state == "playing" or state != "menu":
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
                if (
                    event.key == pygame.K_j
                    and not joker_used
                    and kind in ("Multiple Choice", "Mehrfachauswahl")
                ):
                    joker_used = True
                    wrong = [a for a in q[1] if a != q[2]]
                    hidden_answers = random.sample(wrong, min(2, len(wrong)))
                elif event.key == pygame.K_RETURN:
                    correct_answer = q[2]
                    if kind == "Richtig oder Falsch":
                        correct = answer.strip().lower() in (
                            "r",
                            "richtig",
                            "w",
                            "wahr",
                            "ja",
                        )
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
                        correct = answer.strip().lower() == str(
                            correct_answer
                        ).lower() or answer.strip() == str(correct_answer)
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
                    highscores.append(
                        {"score": score, "mode": mode, "category": category}
                    )
                    highscores = sorted(
                        highscores, key=lambda x: x["score"], reverse=True
                    )[:10]
                    save_json(HIGHSCORE_FILE, highscores)
                    save_json(STATS_FILE, stats)
                    state = "menu"
            elif state in ("scores", "stats") and event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                state = "menu"

        if state == "menu":
            draw_text("ARCADE QUIZ", 220, 85, GOLD, font)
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
                draw_text(f"[{i + 1}] {name}", 230, 170 + i * 65)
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
                draw_text(f"[{i + 1}] {name}", 100, 155 + i * 75)
                draw_text(descriptions[i], 340, 160 + i * 75, GRAY, tiny)
        elif state == "scores":
            draw_text("HIGHSCORES", 235, 75, GOLD, font)
            for i, item in enumerate(highscores[:8]):
                draw_text(
                    f"{i + 1}. {item.get('score', 0)} Punkte – {item.get('mode', '')}",
                    90,
                    150 + i * 48,
                )
            draw_text("Enter = Zurück", 250, 640, GRAY, tiny)
        elif state == "stats":
            draw_text("STATISTIKEN", 230, 75, GOLD, font)
            draw_text(f"Spiele gespielt: {stats.get('played', 0)}", 150, 190)
            draw_text(f"Beantwortete Fragen: {stats.get('answered', 0)}", 150, 245)
            draw_text(f"Richtige Antworten: {stats.get('correct', 0)}", 150, 300)
            draw_text("Enter = Zurück", 250, 640, GRAY, tiny)
        elif state == "playing":
            if q_index >= len(questions):
                state = "finished"
                continue
            topic, q = current()
            kind = qtype()
            elapsed = now - round_start
            remaining = max(0, 60 - int(elapsed))
            if mode == "Time Attack" and remaining <= 0:
                state = "finished"
                continue
            draw_text(
                f"{mode} | {category if category != 'Alle Themen' else topic}",
                25,
                25,
                GOLD,
                small,
            )
            draw_text(
                f"Frage {q_index + 1} | Punkte: {score} | Serie: {streak} | Leben: {lives}",
                25,
                65,
                WHITE,
                tiny,
            )
            if mode == "Time Attack":
                draw_text(f"Zeit: {remaining}s", 580, 65, GOLD, tiny)
            draw_text(
                f"Spieler {player}"
                if mode == "Multiplayer"
                else f"Level: {difficulty}",
                25,
                95,
                GRAY,
                tiny,
            )
            draw_lines(q[0], 35, 175, WIDTH - 70)
            if kind == "Richtig oder Falsch":
                draw_lines(
                    f"Ist „{q[2]}“ die richtige Antwort auf die Frage?",
                    45,
                    285,
                    WIDTH - 90,
                    GOLD,
                    small,
                )
                draw_text("Antworte mit R = Richtig oder F = Falsch", 45, 370, GOLD)
            elif kind == "Zahl erraten":
                draw_text(
                    "Wie viele Buchstaben hat die richtige Antwort? (Toleranz ±1)",
                    45,
                    330,
                    GOLD,
                    tiny,
                )
            elif kind == "Fehlendes Wort":
                draw_text("Gib das fehlende Wort / die Lösung ein", 45, 330, GOLD)
            elif kind == "Mehrfachauswahl":
                draw_text("Wähle alle passenden Antworten (1–4)", 45, 330, GOLD)
            else:
                draw_text("Wähle eine Antwort (1–4) oder tippe sie ein:", 45, 330, GOLD)
            if kind in ("Multiple Choice", "Mehrfachauswahl"):
                for i, option in enumerate(q[1]):
                    if option not in hidden_answers:
                        draw_text(f"[{i + 1}] {option}", 70, 390 + i * 42, WHITE)
            draw_text("> " + answer, 45, 590, GOLD, small)
            draw_text(
                "ENTER = bestätigen | J = 50:50 Joker | ESC = Menü", 35, 655, GRAY, tiny
            )
            if feedback and now < feedback_until:
                draw_text(
                    feedback, 230, 615, GREEN if "Richtig" in feedback else GOLD, tiny
                )
        elif state == "finished":
            screen.fill(GREEN if score > 0 else RED)
            draw_text("RUNDE BEENDET", 205, 170, GOLD, font)
            draw_text(f"Endpunktzahl: {score}", 210, 260, WHITE, font)
            draw_text(
                f"Richtige Antworten insgesamt: {stats.get('correct', 0)}",
                130,
                325,
                WHITE,
            )
            if mode == "Survival":
                draw_text(f"Übrige Leben: {lives}", 250, 375)
            if mode == "Multiplayer":
                draw_text(
                    f"Spieler 1: {player_scores[0]} | Spieler 2: {player_scores[1]}",
                    100,
                    420,
                    WHITE,
                    small,
                )
            draw_text("ENTER = Hauptmenü", 220, 550, GRAY, small)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    game()
