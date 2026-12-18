const output = document.querySelector("#console-output");
const form = document.querySelector("#console-form");
const input = document.querySelector("#console-input");
const restartButton = document.querySelector("#console-restart");
const gameMode = document.body.dataset.consoleGame;

const printLine = (text, type = "") => {
  const line = document.createElement("p");
  line.className = `console-line${type ? ` console-line--${type}` : ""}`;
  line.textContent = text;
  output.append(line);
  output.scrollTop = output.scrollHeight;
};

const printArt = (text) => {
  const art = document.createElement("pre");
  art.className = "console-line console-line--art";
  art.textContent = text;
  output.append(art);
  output.scrollTop = output.scrollHeight;
};

const finishInput = () => {
  input.disabled = true;
  form.querySelector("button").disabled = true;
};

if (gameMode === "guess-the-number") {
  const minimum = 1;
  const maximum = 10;
  const maxAttempts = 7;
  let secret;
  let attempts;
  let finished;

  const startRound = () => {
    secret = Math.floor(Math.random() * (maximum - minimum + 1)) + minimum;
    attempts = 0;
    finished = false;
    output.replaceChildren();
    input.disabled = false;
    form.querySelector("button").disabled = false;
    input.value = "";
    printLine("Zahlenraten gestartet.", "system");
    printLine(`Ich denke an eine Zahl von ${minimum} bis ${maximum}.`);
    printLine(`Du hast ${maxAttempts} Versuche. Gib eine Zahl ein.`);
    input.focus();
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (finished) return;

    const rawGuess = input.value.trim();
    if (!/^\d+$/.test(rawGuess)) {
      printLine("Bitte gib eine ganze Zahl ein.", "error");
      input.select();
      return;
    }

    const guess = Number(rawGuess);
    if (guess < minimum || guess > maximum) {
      printLine(`Die Zahl muss zwischen ${minimum} und ${maximum} liegen.`, "warning");
      input.select();
      return;
    }

    attempts += 1;
    printLine(`> ${guess}`);

    if (guess === secret) {
      const points = (maxAttempts - attempts + 1) * 10;
      printLine(`Richtig! In ${attempts} Versuch(en) erraten (+${points} Punkte).`, "success");
      finished = true;
      finishInput();
      return;
    }

    const attemptsLeft = maxAttempts - attempts;
    if (attemptsLeft === 0) {
      printLine(`Keine Versuche mehr. Die Zahl war ${secret}.`, "error");
      finished = true;
      finishInput();
      return;
    }

    printLine(guess < secret ? "Zu niedrig. Versuch es höher." : "Zu hoch. Versuch es niedriger.");
    printLine(`Noch ${attemptsLeft} Versuch(e).`, "warning");
    input.value = "";
    input.focus();
  });

  restartButton.addEventListener("click", startRound);
  startRound();
} else if (gameMode === "rock-paper-scissors") {
  const germanMoves = {
    schere: "scissors",
    stein: "rock",
    papier: "paper",
    brunnen: "well",
    feder: "feather",
    schwert: "sword",
  };
  const englishMoves = Object.fromEntries(
    Object.entries(germanMoves).map(([german, english]) => [english, german]),
  );
  const choices = Object.keys(germanMoves);
  const beats = {
    rock: ["scissors", "feather"],
    paper: ["rock", "well"],
    scissors: ["paper", "feather"],
    well: ["rock", "scissors"],
    feather: ["paper", "well"],
    sword: ["rock", "scissors", "feather"],
  };
  const difficulties = {
    nightmare: { counterWeight: 3.5, lossDrop: 2, drawPenalty: 0, shieldChance: 0, jamChance: 0 },
    abyss: { counterWeight: 5, lossDrop: 2, drawPenalty: 1, shieldChance: 0.25, jamChance: 0.1 },
    godmode: { counterWeight: 7.5, lossDrop: 3, drawPenalty: 1, shieldChance: 0.35, jamChance: 0.22 },
  };
  const maxScore = 10;
  let playerScore;
  let computerScore;
  let finished;
  let difficulty;
  let lastPlayerMove;

  const startMatch = () => {
    playerScore = 0;
    computerScore = 0;
    finished = false;
    difficulty = null;
    lastPlayerMove = null;
    output.replaceChildren();
    input.disabled = false;
    form.querySelector("button").disabled = false;
    input.value = "";
    printLine("Schere, Stein, Papier gestartet.", "system");
    printLine("Schwierigkeit wählen: nightmare, abyss oder godmode.");
    input.focus();
  };

  const pickComputerMove = (lastMove) => {
    if (!lastMove) return choices[Math.floor(Math.random() * choices.length)];
    const weights = choices.map((choice) =>
      beats[germanMoves[choice]].includes(lastMove) ? difficulty.counterWeight : 1,
    );
    const totalWeight = weights.reduce((sum, weight) => sum + weight, 0);
    let roll = Math.random() * totalWeight;
    for (let index = 0; index < choices.length; index += 1) {
      roll -= weights[index];
      if (roll < 0) return choices[index];
    }
    return choices[choices.length - 1];
  };

  const endMatch = () => {
    printLine(`Endstand: Du ${playerScore} : ${computerScore} Computer.`, "system");
    if (playerScore > computerScore) {
      printLine("Match gewonnen!", "success");
    } else if (computerScore > playerScore) {
      printLine("Der Computer hat das Match gewonnen.", "error");
    } else {
      printLine("Das Match endet unentschieden.", "warning");
    }
    finished = true;
    finishInput();
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (finished) return;

    const command = input.value.trim().toLocaleLowerCase("de");
    printLine(`> ${command}`);

    if (!difficulty) {
      if (!Object.hasOwn(difficulties, command)) {
        printLine("Bitte nightmare, abyss oder godmode eingeben.", "error");
        input.select();
        return;
      }
      difficulty = difficulties[command];
      printLine(`Schwierigkeit ${command} gewählt. Wer zuerst ${maxScore} Punkte erreicht, gewinnt.`, "system");
      printLine("Züge: schere, stein, papier, brunnen, feder, schwert. 'q' beendet das Match.");
      printLine(`Stand: Du ${playerScore} : ${computerScore} Computer`);
      input.value = "";
      input.focus();
      return;
    }

    if (command === "q" || command === "quit") {
      printLine("Spiel beendet.", "system");
      endMatch();
      return;
    }

    if (!choices.includes(command)) {
      printLine("Ungültiger Zug. Wähle schere, stein, papier, brunnen, feder oder schwert.", "error");
      input.select();
      return;
    }

    let move = germanMoves[command];
    if (Math.random() < difficulty.jamChance) {
      const vulnerableMoves = choices.filter(
        (choice) => beats[germanMoves[choice]].length <= 2 && germanMoves[choice] !== move,
      );
      if (vulnerableMoves.length > 0) {
        const jammed = vulnerableMoves[Math.floor(Math.random() * vulnerableMoves.length)];
        printLine(`Jam! Dein Zug ${command} wurde zu ${jammed}.`, "warning");
        move = germanMoves[jammed];
      }
    }

    const computerCommand = pickComputerMove(lastPlayerMove);
    const computerMove = germanMoves[computerCommand];
    lastPlayerMove = move;
    printLine(`Computer: ${englishMoves[computerMove]}`);

    if (move === computerMove) {
      printLine("Unentschieden.", "warning");
      if (difficulty.drawPenalty > 0) {
        playerScore = Math.max(0, playerScore - difficulty.drawPenalty);
        printLine(`Gleichstand-Strafe: -${difficulty.drawPenalty} Punkt(e).`, "warning");
      }
    } else if (beats[move].includes(computerMove)) {
      if (Math.random() < difficulty.shieldChance) {
        printLine("Der Computer blockt deinen Gewinn mit einem Schild.", "warning");
      } else {
        playerScore += 1;
        printLine("Diese Runde gewinnst du.", "success");
      }
    } else {
      computerScore += 1;
      playerScore = Math.max(0, playerScore - difficulty.lossDrop);
      printLine(`Der Computer gewinnt. Du verlierst ${difficulty.lossDrop} Punkt(e).`, "error");
    }

    printLine(`Stand: Du ${playerScore} : ${computerScore} Computer`);
    if (playerScore >= maxScore || computerScore >= maxScore) {
      endMatch();
      return;
    }

    input.value = "";
    input.focus();
  });

  restartButton.addEventListener("click", startMatch);
  startMatch();
} else if (gameMode === "advent-calendar") {
  let doors = {};
  let asciiHeader = "";
  let asciiMotives = {};
  let opened = new Set();
  let testMode = false;
  let awaitingAnswer = null;
  let pendingArt = null;
  let ready = false;
  const progressKey = `arcadecode.advent.${new Date().getFullYear()}`;

  const allowedDay = () => {
    if (testMode) return 24;
    const today = new Date();
    return today.getMonth() === 11 ? Math.min(24, today.getDate()) : 0;
  };

  const printCalendar = () => {
    const permitted = allowedDay();
    const today = new Date();
    printLine("ADVENTSKALENDER - 24 TÜRCHEN", "system");
    for (let row = 0; row < 4; row += 1) {
      const cells = [];
      for (let col = 0; col < 6; col += 1) {
        const day = row * 6 + col + 1;
        const isToday = today.getMonth() === 11 && today.getDate() === day;
        const marker = opened.has(day) ? "+" : day <= permitted ? (isToday ? "*" : "o") : "#";
        cells.push(`[${marker}${String(day).padStart(2, "0")}]`);
      }
      printLine(cells.join(" "));
    }
    printLine(`Geöffnet: ${opened.size}/24 | Freigeschaltet bis Tag ${permitted}.`);
  };

  const printCountdown = () => {
    const today = new Date();
    if (today.getMonth() !== 11) {
      printLine("Ausserhalb des Dezembers: Nutze 'test', um alle Türchen auszuprobieren.", "warning");
      return;
    }

    if (today.getDate() < 24) {
      const daysLeft = 24 - today.getDate();
      printLine(`Heute ist der ${today.getDate()}. Dezember - noch ${daysLeft} Tag(e) bis Heiligabend.`);
    } else if (today.getDate() === 24) {
      printLine("Heute ist Heiligabend! Das 24. Türchen wartet auf dich.", "success");
    } else {
      printLine("Frohe Feiertage! Alle 24 Advents-Türchen sind freigeschaltet.", "success");
    }

    if (today.getDate() < 6) {
      printLine(`Noch ${6 - today.getDate()} Tag(e) bis zum Nikolaustag.`);
    } else if (today.getDate() === 6) {
      printLine("Heute ist Nikolaustag! Stiefel nicht vergessen.", "success");
    }
    if (today.getDate() < 26) {
      printLine(`Noch ${26 - today.getDate()} Tag(e) bis zum Stephanstag.`);
    }
  };

  const openDoor = (day) => {
    if (!Number.isInteger(day) || day < 1 || day > 24) {
      printLine("Bitte eine Türchennummer zwischen 1 und 24 eingeben.", "error");
      return;
    }
    if (day > allowedDay()) {
      printLine(`Türchen ${day} ist noch gesperrt. Nutze 'test', um den Testmodus einzuschalten.`, "warning");
      return;
    }

    opened.add(day);
    localStorage.setItem(progressKey, JSON.stringify([...opened].sort((a, b) => a - b)));
    const door = doors[String(day)];
    printLine(`Türchen ${day}: ${door.titel}`, "success");
    printLine(door.text);
    if (door.frage) {
      printLine(`Rätsel: ${door.frage}`);
      printLine("Gib etwas ein, um die Lösung zu sehen.");
      awaitingAnswer = door.antwort || "Überraschung!";
      pendingArt = asciiMotives[String(day)] || null;
    } else if (asciiMotives[String(day)]) {
      printArt(asciiMotives[String(day)]);
    }
    printCalendar();
  };

  const startCalendar = async () => {
    output.replaceChildren();
    input.disabled = false;
    form.querySelector("button").disabled = false;
    input.value = "";
    ready = false;

    try {
      const [doorsResponse, artResponse] = await Promise.all([
        fetch("../games/advent-calendar/tueren.json"),
        fetch("../games/advent-calendar/art.json"),
      ]);
      if (!doorsResponse.ok) throw new Error(`Türchendaten nicht geladen (HTTP ${doorsResponse.status}).`);
      if (!artResponse.ok) throw new Error(`ASCII-Motive nicht geladen (HTTP ${artResponse.status}).`);
      doors = await doorsResponse.json();
      const artData = await artResponse.json();
      asciiHeader = artData.header;
      asciiMotives = artData.motives;
      if (typeof asciiHeader !== "string" || !asciiMotives || typeof asciiMotives !== "object") {
        throw new TypeError("Die ASCII-Motive haben ein ungültiges Format.");
      }
      const saved = localStorage.getItem(progressKey);
      const savedDays = saved ? JSON.parse(saved) : [];
      if (!Array.isArray(savedDays)) throw new TypeError("Gespeicherter Kalenderfortschritt ist ungültig.");
      opened = new Set(savedDays.map(Number).filter((day) => Number.isInteger(day) && day >= 1 && day <= 24));
      testMode = false;
      awaitingAnswer = null;
      pendingArt = null;
      ready = true;
      printArt(asciiHeader);
      printLine("Adventskalender gestartet.", "system");
      printLine("Befehle: Türchennummer, zufall, status, test, reset oder q.");
      printCountdown();
      printCalendar();
      input.focus();
    } catch (error) {
      console.error("Adventskalender konnte nicht geladen werden.", error);
      printLine(`Adventskalender konnte nicht geladen werden: ${error.message}`, "error");
      finishInput();
    }
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!ready) return;

    const command = input.value.trim().toLocaleLowerCase("de");
    printLine(`> ${command}`);
    input.value = "";

    if (awaitingAnswer !== null) {
      printLine(`Lösung: ${awaitingAnswer}`, "success");
      awaitingAnswer = null;
      if (pendingArt) printArt(pendingArt);
      pendingArt = null;
      input.focus();
      return;
    }

    if (command === "q" || command === "quit") {
      printLine("Bis zum nächsten Türchen! Frohe Adventszeit.", "system");
      finishInput();
    } else if (command === "test") {
      testMode = !testMode;
      printLine(`Testmodus ${testMode ? "aktiviert" : "deaktiviert"}.`, "warning");
      printCalendar();
    } else if (command === "status") {
      printLine(`Geöffnete Türchen: ${opened.size}/24.`);
      printLine(`Freigeschaltet bis Tag ${allowedDay()}.`);
      printCalendar();
    } else if (command === "zufall") {
      const permitted = allowedDay();
      if (permitted === 0) {
        printLine("Aktuell ist kein Türchen freigeschaltet. Aktiviere 'test'.", "warning");
      } else {
        const available = Array.from({ length: permitted }, (_, index) => index + 1);
        const unopened = available.filter((day) => !opened.has(day));
        const pool = unopened.length > 0 ? unopened : available;
        openDoor(pool[Math.floor(Math.random() * pool.length)]);
      }
    } else if (command === "reset") {
      opened.clear();
      localStorage.removeItem(progressKey);
      printLine("Fortschritt für dieses Jahr wurde zurückgesetzt.", "warning");
      printCalendar();
    } else if (command === "video") {
      printLine("Video-Ausgabe ist vorerst deaktiviert.", "warning");
    } else if (command === "bild") {
      printLine("Bild-Ausgabe ist vorerst deaktiviert.", "warning");
    } else if (command === "kalenderbild") {
      printLine("Kalenderbild-Ausgabe ist vorerst deaktiviert.", "warning");
    } else if (command === "alle24") {
      printLine("Bilderzeugung für alle Türchen ist vorerst deaktiviert.", "warning");
    } else if (/^\d+$/.test(command)) {
      openDoor(Number(command));
    } else {
      printLine("Ungültige Eingabe. Nutze eine Zahl von 1 bis 24 oder einen der Befehle.", "error");
    }
    input.focus();
  });

  restartButton.addEventListener("click", startCalendar);
  startCalendar();
} else {
  console.error(`Unsupported console game: ${gameMode}`);
}
