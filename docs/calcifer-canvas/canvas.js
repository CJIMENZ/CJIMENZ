(() => {
  "use strict";

  const player = document.getElementById("canvas-film");
  const film = document.getElementById("film");
  const status = document.getElementById("player-status");
  const fullscreenButton = document.getElementById("film-fullscreen");
  const watchLinks = [...document.querySelectorAll("[data-play-film]")];
  const cover = document.getElementById("film-cover");
  const chapterLinks = [...document.querySelectorAll("[data-chapter]")];
  if (!player || !film || !status) return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const fullscreenTarget = player.parentElement;
  const isPlainClick = (event) =>
    !event.defaultPrevented && event.button === 0 &&
    !event.metaKey && !event.ctrlKey && !event.altKey && !event.shiftKey;

  function announce(message, visible = false) {
    status.textContent = message;
    status.classList.toggle("sr-only", !visible);
  }

  function selectChapter(seconds) {
    let selected = null;
    for (const link of chapterLinks) {
      if (seconds >= Number(link.dataset.chapter)) selected = link;
    }
    for (const link of chapterLinks) {
      if (link === selected) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }
  }

  function openFilm(seconds, label) {
    const url = new URL(player.dataset.embed);
    url.searchParams.set("start", String(Math.floor(seconds)));
    url.searchParams.set("autoplay", "1");
    player.src = url.href;
    player.hidden = false;
    player.removeAttribute("aria-hidden");
    player.removeAttribute("tabindex");
    if (cover) cover.hidden = true;
    selectChapter(seconds);
    film.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    announce(label + " Press Play in the video if playback does not start automatically.");
  }

  for (const watchLink of watchLinks) {
    watchLink.addEventListener("click", (event) => {
      if (!isPlainClick(event)) return;
      event.preventDefault();
      openFilm(0, "Opening the Calcifer Canvas film.");
    });
  }

  for (const link of chapterLinks) {
    link.addEventListener("click", (event) => {
      if (!isPlainClick(event)) return;
      const seconds = Number(link.dataset.chapter);
      if (!Number.isFinite(seconds) || seconds < 0 || seconds >= 144) return;
      event.preventDefault();
      openFilm(seconds, "Opening “" + link.dataset.chapterLabel + "”.");
    });
  }

  const requestFullscreen = fullscreenTarget &&
    (fullscreenTarget.requestFullscreen || fullscreenTarget.webkitRequestFullscreen);
  if (fullscreenButton && requestFullscreen) {
    fullscreenButton.hidden = false;
    fullscreenButton.addEventListener("click", async () => {
      try {
        await requestFullscreen.call(fullscreenTarget);
      } catch {
        announce("Use the fullscreen control inside the YouTube player.", true);
      }
    });
  }

  player.addEventListener("error", () => {
    announce("The player could not load. Use the YouTube or Drive link below it.", true);
  });
})();
