const drawAsciiFrame = (frame) => {
  const style = getComputedStyle(frame);
  const measureContext = document.createElement("canvas").getContext("2d");
  if (!measureContext) return;
  measureContext.font = style.font;

  const characterWidth = measureContext.measureText("M").width;
  const lineHeight = Number.parseFloat(style.lineHeight);
  const title = frame.closest(".game-card")?.dataset.frameTitle;
  const columns = Math.max(title ? 30 : 8, Math.floor(frame.clientWidth / characterWidth));
  const rows = Math.max(3, Math.floor(frame.clientHeight / lineHeight));
  const titlePrefix = title ? `+--[ ${title} ]` : "+";
  const top = `${titlePrefix}${"-".repeat(Math.max(1, columns - titlePrefix.length - 1))}+`;
  const side = `|${" ".repeat(columns - 2)}|`;

  frame.textContent = [
    top,
    ...Array.from({ length: rows - 2 }, () => side),
    `+${"-".repeat(columns - 2)}+`,
  ].join("\n");
};

const asciiFrames = document.querySelectorAll(".ascii-frame");
asciiFrames.forEach(drawAsciiFrame);

if ("ResizeObserver" in window) {
  const frameObserver = new ResizeObserver((entries) => {
    entries.forEach((entry) => drawAsciiFrame(entry.target));
  });
  asciiFrames.forEach((frame) => frameObserver.observe(frame));
} else {
  window.addEventListener("resize", () => asciiFrames.forEach(drawAsciiFrame));
}

const navToggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".nav");

navToggle?.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  navToggle.setAttribute("aria-expanded", String(open));
});

document.querySelectorAll(".nav-link").forEach((link) => {
  link.addEventListener("click", () => {
    nav?.classList.remove("open");
    navToggle?.setAttribute("aria-expanded", "false");
  });
});

document.querySelectorAll("[data-game]").forEach((button) => {
  button.addEventListener("click", () => {
    button.textContent = "Wird vorbereitet...";
    setTimeout(() => {
      button.textContent = "Spielen";
    }, 1000);
  });
});