(function () {
  "use strict";

  // Midnight in Japan, from October 31 through November 30, 2026.
  const events = {
    autumn2026: {
      start: Date.UTC(2026, 9, 30, 15),
      end: Date.UTC(2026, 10, 30, 15),
      stylesheet: "../styles/seasonal-decorations.css?v=christmas2026-market-v4"
    },
    christmas2026: {
      start: Date.UTC(2026, 10, 30, 15),
      end: Date.UTC(2026, 11, 25, 15),
      stylesheet: "../styles/seasonal-decorations.css?v=christmas2026-market-v4"
    }
  };

  function isActive(event, now) { return now >= event.start && now < event.end; }
  function previewMode(location) {
    if (!/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname)) return null;
    const mode = new URLSearchParams(location.search).get("mmcSeason");
    return ["off", "autumn", "christmas", "reduced"].includes(mode) ? mode : null;
  }
  if (typeof module !== "undefined" && module.exports) module.exports = { events, isActive, previewMode };
  if (typeof document === "undefined") return;

  const script = document.currentScript;
  let event = null;
  const preview = previewMode(window.location);
  const header = document.querySelector(".site-header");
  if (!script || !header || window.__mmcSeasonalInitialized) return;
  window.__mmcSeasonalInitialized = true;
  let root = null, stylesheet = null, endTimer = null, resizeFrame = null;

  function leaf(className) {

    return `<svg class="mmc-seasonal__leaf ${className}" viewBox="0 0 100 110" aria-hidden="true"><path d="M50 91 39 78 23 79 28 65 10 54 26 48 21 30 39 36 50 9 61 36 79 30 74 48 90 54 72 65 77 79 61 78Z" fill="currentColor" stroke="#9e5430" stroke-width="2" stroke-linejoin="round"/><path d="M50 101V38M50 80 31 57M50 80 69 57" fill="none" stroke="#fff1d0" stroke-opacity=".65" stroke-width="2" stroke-linecap="round"/></svg>`;
  }

  function createDecoration() {
    const layer = document.createElement("div");
    layer.id = "mmc-seasonal-decorations";
    layer.className = "mmc-seasonal" + (event === events.christmas2026 ? " mmc-seasonal--christmas" : "");
    layer.setAttribute("aria-hidden", "true");
    if (event === events.christmas2026) {
      const atmosphere = `<span class="mmc-christmas__snow" aria-hidden="true"></span><span class="mmc-christmas__sparkles" aria-hidden="true"></span><span class="mmc-christmas__wreath" aria-hidden="true"><svg viewBox="0 0 100 110"><circle cx="50" cy="51" r="29" fill="none" stroke="#325b48" stroke-width="14" stroke-dasharray="4 2"/><circle cx="50" cy="51" r="34" fill="none" stroke="#73906a" stroke-width="4" stroke-dasharray="3 6"/><g fill="#b6443d"><circle cx="30" cy="28" r="3"/><circle cx="73" cy="35" r="3"/><circle cx="26" cy="64" r="3"/><circle cx="70" cy="72" r="3"/></g><path d="M50 20 C22 1 25 26 47 24 L39 35 50 29 61 35 53 24 C75 26 78 1 50 20Z" fill="#a43d35" stroke="#f0d4aa" stroke-width="1"/></svg></span>`;
      layer.innerHTML = `<div class="mmc-seasonal__rail mmc-seasonal__rail--left">${atmosphere}<span class="mmc-christmas__figure mmc-christmas__tree mmc-christmas__top"></span><span class="mmc-christmas__figure mmc-christmas__snowman mmc-christmas__bottom"></span></div><div class="mmc-seasonal__rail mmc-seasonal__rail--right">${atmosphere}<span class="mmc-christmas__figure mmc-christmas__snowman mmc-christmas__top"></span><span class="mmc-christmas__figure mmc-christmas__tree mmc-christmas__bottom"></span></div>`;
    } else {
    layer.innerHTML = `<div class="mmc-seasonal__rail mmc-seasonal__rail--left"><div class="mmc-seasonal__top">${leaf("leaf-a")}${leaf("leaf-b")}</div><div class="mmc-seasonal__bottom">${leaf("leaf-c")}${leaf("leaf-d")}${leaf("leaf-e")}</div></div><div class="mmc-seasonal__rail mmc-seasonal__rail--right"><div class="mmc-seasonal__top">${leaf("leaf-f")}${leaf("leaf-g")}</div><div class="mmc-seasonal__bottom">${leaf("leaf-h")}${leaf("leaf-i")}${leaf("leaf-j")}</div></div>`;
    }
    const garland = document.createElement("div");
    garland.className = "mmc-seasonal__garland";
    garland.setAttribute("aria-hidden", "true");
    garland.innerHTML = `<svg viewBox="0 0 390 30" preserveAspectRatio="none" aria-hidden="true"><path d="M0 3Q195 24 390 3" fill="none" stroke="#b8875c" stroke-width="1.5"/><g fill="#b85236"><path d="m37 7 5 6 6-2-2 6-4 5-4-5-2-6Z"/><path d="m145 17 5 5 5-2-1 5-4 4-4-4-1-5Z"/><path d="m282 14 5 5 5-2-1 5-4 4-4-4-1-5Z"/></g><g fill="#d49a47"><path d="m90 13 5 5 5-2-1 5-4 4-4-4-1-5Z"/><path d="m214 18 5 5 5-2-1 5-4 4-4-4-1-5Z"/><path d="m346 8 5 5 5-2-1 5-4 4-4-4-1-5Z"/></g></svg>`;
    if (event === events.christmas2026) {
      garland.classList.add("mmc-seasonal__garland--christmas");
      garland.innerHTML = `<svg viewBox="0 0 390 30" preserveAspectRatio="none" aria-hidden="true"><path d="M0 3Q195 26 390 3" fill="none" stroke="#63805e" stroke-width="1.5"/><g fill="#be4d42"><circle cx="45" cy="11" r="3"/><circle cx="150" cy="21" r="3"/><circle cx="285" cy="18" r="3"/></g><g fill="#d5a858"><circle cx="95" cy="17" r="3"/><circle cx="220" cy="23" r="3"/><circle cx="345" cy="12" r="3"/></g><g fill="#769569"><circle cx="70" cy="14" r="3"/><circle cx="185" cy="23" r="3"/><circle cx="320" cy="15" r="3"/></g></svg>`;
    }
    header.appendChild(garland);
    document.body.appendChild(layer);
    root = layer;
  }

  function updateRails() {
    if (!root || window.innerWidth <= 760) return;
    const candidates = [...document.querySelectorAll("main, main .page-width, main .page-hero, main .content-section, main .card-section, main .hero-content, main .lounge-board, main .feature-section, main .mission-card, main .news-section, main .today-words, main .today-one-teaser, main .today-game, main .daily-quiz-teaser, main .works-grid, main .lounge-hero, main .lounge-today, main .lounge-archive")]
      .map((element) => element.getBoundingClientRect())
      .filter((rect) => rect.width > 200 && rect.width < window.innerWidth - 40);
    const left = candidates.length ? Math.min(...candidates.map((rect) => rect.left)) : 0;
    const right = candidates.length ? Math.min(...candidates.map((rect) => window.innerWidth - rect.right)) : 0;
    const leftRail = root.querySelector(".mmc-seasonal__rail--left");
    const rightRail = root.querySelector(".mmc-seasonal__rail--right");
    if (event === events.christmas2026) {
      // Keep both sides visible while adapting their width to the available margins.
      for (const [rail, margin] of [[leftRail, left], [rightRail, right]]) {
        rail.hidden = false;
        rail.style.width = `${Math.max(40, Math.min(142, margin - 4))}px`;
      }
    } else {
      leftRail.hidden = left < 125;
      rightRail.hidden = right < 125;
    }
  }
  function show() {
    if (root) return;
    stylesheet = document.createElement("link");
    stylesheet.rel = "stylesheet";
    stylesheet.href = new URL(event.stylesheet, script.src).href;
    stylesheet.dataset.mmcSeasonalStyle = "";
    document.head.appendChild(stylesheet);
    createDecoration();
    updateRails();
  }
  function hide() {
    if (!root) return;
    root.remove();
    header.querySelector(".mmc-seasonal__garland")?.remove();
    stylesheet?.remove();
    root = null;
    stylesheet = null;
  }
  function sync() {
    const now = Date.now();
    const selected = preview === "autumn" ? events.autumn2026 : preview === "christmas" || preview === "reduced" ? events.christmas2026 : Object.values(events).find((item) => isActive(item, now));
    if (root && (preview === "off" || event !== selected)) hide();
    event = selected || null;
    if (preview !== "off" && event) show();
    clearTimeout(endTimer);
    if (!preview) {
      const next = Object.values(events).flatMap((item) => [item.start, item.end]).filter((time) => time > now).sort((a, b) => a - b)[0];
      if (next) endTimer = setTimeout(sync, Math.min(next - now + 20, 2147483647));
    }
  }
  if (preview === "reduced") document.documentElement.classList.add("mmc-seasonal-reduced");
  window.addEventListener("resize", () => {
    if (resizeFrame) cancelAnimationFrame(resizeFrame);
    resizeFrame = requestAnimationFrame(updateRails);
  }, { passive: true });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) sync(); });
  sync();
})();
