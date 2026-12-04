// Slop Inc project site: era skins, the news wire, the counting console, the gallery lightbox.
(() => {
  "use strict";
  const root = document.documentElement;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------------------------------------------------------------- the eras
  // Words that change with the era, in the game's own voices (SNN in 2019 and today, the telegraph in 1919)
  const ERA = {
    modern: {
      wordmark: "SLOP <b>INC</b>", title: "SLOP <b>INC</b>",
      kicker: "Live · global outbreak simulation", wire_tag: "SNN", wire_kind: "BREAKING",
      feed: "SNN · WORLD FEED", chyron_tag: "BREAKING", countries: 156, pop: 8.3e9,
      wire: [
        "A waiter in Paris served three tour groups with a fever and the usual attitude.",
        "Smartwatches will soon warn you about an illness before you feel it, says the man selling them.",
        "A tech giant unveils a phone nobody asked for. Pre-orders sell out by lunchtime.",
        "Canada closes its airports, and asks its southern neighbour, very politely, to stay over there.",
        "PAX-Zero is now in 55 countries. It's a pandemic, again.",
        "A total eclipse of the sun crosses Greenland, Iceland and Spain as the sun goes down.",
        "Dr Hartley announces the Cure is out and turns off notifications for a month.",
      ],
    },
    e2019: {
      wordmark: "SLOP <b>INC</b>", title: "SLOP <b>INC</b>",
      kicker: "Special report · before the pandemic", wire_tag: "SNN", wire_kind: "BORDERS CLOSING",
      feed: "SNN · LIVE COVERAGE", chyron_tag: "BREAKING", countries: 156, pop: 7.7e9,
      wire: [
        "Half the world is flying somewhere for the holidays. Flights everywhere are packed for 25 days.",
        "Airports brace for a record holiday weekend.",
        "PAX-Zero is now in 55 countries. It is officially a pandemic, and officially nobody's fault.",
        "The United States hosts the World Cup final as planned. Fans fly in from everywhere for 30 days of packed bars.",
        "Markets crash. An analyst on cable news calls it 'a great time to buy'. Nobody has any money.",
        "Norway closes its airports. The fjords were quiet anyway.",
      ],
    },
    e1919: {
      wordmark: "Slop, <b>Inc.</b>", title: "Slop, <b>Inc.</b>",
      kicker: "Purveyors of pestilence · est. MCMXIX", wire_tag: "WIRE", wire_kind: "TELEGRAMS FROM ABROAD",
      feed: "GAZETTE · NEWSREEL", chyron_tag: "NEWSREEL", countries: 127, pop: 1.8e9,
      wire: [
        "Soldiers back from the front crowd the docks of France stop ships out of its ports are packed for 30 days stop",
        "A town council votes to ban spitting then adjourns to the public house stop",
        "Trade in Algeria has halved stop mills and docks stand idle stop",
        "Dear mother the doctors in Léopoldville have started going door to door stop they look tired stop",
        "The demobilisation ships are leaving Portugal full to the rails stop",
        "Professor Rao has seen the plague under the microscope at last and reports that it is an ugly little thing stop",
      ],
    },
  };

  const wireRun = document.getElementById("wire-run");
  let wireX = 0, wireW = 0;

  function fillWire(era) {
    const items = ERA[era].wire;
    wireRun.innerHTML = "";
    // Twice over, so the crawl can wrap without a gap
    for (let k = 0; k < 2; k++) {
      for (const t of items) {
        const s = document.createElement("span");
        s.textContent = t;
        wireRun.appendChild(s);
      }
    }
    wireW = wireRun.scrollWidth / 2;
    wireX = 0;
  }

  function setEra(era, remember) {
    if (!ERA[era]) era = "modern";
    root.dataset.era = era;
    const e = ERA[era];
    document.querySelectorAll("[data-t]").forEach((el) => {
      const v = e[el.dataset.t];
      if (v !== undefined) el.innerHTML = v;
    });
    document.querySelectorAll(".era-switch button").forEach((b) => {
      b.setAttribute("aria-checked", String(b.dataset.era === era));
    });
    document.getElementById("c-cty-n").textContent = e.countries;
    document.querySelector('meta[name="theme-color"]').content = getComputedStyle(root).getPropertyValue("--bg").trim() || "#090a10";
    fillWire(era);
    restartOutbreak();
    if (remember) {
      try { localStorage.setItem("slop-era", era); } catch (_) { /* private mode */ }
    }
  }

  document.querySelectorAll(".era-switch button, .era-card").forEach((b) => {
    b.addEventListener("click", () => {
      setEra(b.dataset.era, true);
      if (b.classList.contains("era-card")) window.scrollTo({ top: 0, behavior: calm ? "auto" : "smooth" });
    });
  });

  // ---------------------------------------------------------------- the console: an outbreak counting up
  const el = {
    day: document.getElementById("c-day"), inf: document.getElementById("c-inf"),
    cty: document.getElementById("c-cty"), dead: document.getElementById("c-dead"),
    cure: document.getElementById("c-cure"), bar: document.getElementById("c-cure-bar"),
  };
  let t0 = performance.now();

  function short(n) {
    if (n >= 1e9) return (n / 1e9).toFixed(2) + "B";
    if (n >= 1e6) return (n / 1e6).toFixed(n >= 1e8 ? 0 : 1) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(n >= 1e5 ? 0 : 1) + "K";
    return String(Math.round(n));
  }

  function restartOutbreak() { t0 = performance.now(); }

  function outbreakAt(sec) {
    // One campaign squeezed into 70 seconds: a slow start, a wave, the Cure arriving late, then round again
    const e = ERA[root.dataset.era] || ERA.modern;
    const T = 70, p = (sec % T) / T;
    const s = (x, a, b) => Math.min(1, Math.max(0, (x - a) / (b - a)));
    const smooth = (x) => x * x * (3 - 2 * x);
    const wave = smooth(s(p, 0.04, 0.62));
    const inf = Math.max(1, Math.pow(e.pop * 0.42, wave) * (1 - 0.55 * smooth(s(p, 0.8, 1.0))));
    return {
      day: Math.floor(1 + p * 380),
      inf,
      cty: Math.max(1, Math.round(e.countries * smooth(s(p, 0.06, 0.55)))),
      dead: e.pop * 0.31 * smooth(s(p, 0.35, 0.95)),
      cure: 100 * smooth(s(p, 0.30, 0.97)),
    };
  }

  function paintConsole(o) {
    el.day.textContent = o.day;
    el.inf.textContent = short(o.inf);
    el.cty.textContent = o.cty;
    el.dead.textContent = short(o.dead);
    el.cure.textContent = o.cure.toFixed(o.cure < 10 ? 1 : 0) + "%";
    el.bar.style.setProperty("--p", o.cure.toFixed(1) + "%");
  }

  // ---------------------------------------------------------------- one loop for the wire and the console
  let last = performance.now();
  function frame(now) {
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (!document.hidden) {
      wireX -= dt * 60;
      if (wireW > 0 && -wireX >= wireW) wireX += wireW;
      wireRun.style.transform = `translateX(${wireX.toFixed(1)}px)`;
      paintConsole(outbreakAt((now - t0) / 1000));
    }
    requestAnimationFrame(frame);
  }

  // ---------------------------------------------------------------- gallery lightbox
  const lb = document.getElementById("lightbox");
  const lbImg = lb.querySelector("img"), lbCap = lb.querySelector("p");
  document.querySelectorAll(".gallery figure").forEach((f) => {
    f.tabIndex = 0;
    const open = () => {
      const im = f.querySelector("img");
      lbImg.src = im.src;
      lbImg.alt = im.alt;
      lbCap.textContent = (f.querySelector("figcaption") || {}).textContent || im.alt;
      lb.showModal();
    };
    f.addEventListener("click", open);
    f.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); open(); } });
  });
  lb.addEventListener("click", (ev) => { if (ev.target === lb || ev.target.classList.contains("lb-close")) lb.close(); });

  // ---------------------------------------------------------------- sections rise in as they scroll into view
  if (!calm && "IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => {
      for (const e of es) if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }, { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".sect-head, .step, .era-card, .split-img, .scen-col, .reel, .trio > div, .gallery figure, .feat, .get-card")
      .forEach((n) => { n.classList.add("reveal"); io.observe(n); });
  }

  // ---------------------------------------------------------------- the latest release: version, size, date
  fetch("https://api.github.com/repos/treymun/slop-inc/releases/latest", { headers: { Accept: "application/vnd.github+json" } })
    .then((r) => (r.ok ? r.json() : null))
    .then((rel) => {
      if (!rel) return;
      const exe = (rel.assets || []).find((a) => a.name === "SlopInc.exe");
      const date = new Date(rel.published_at).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
      const size = exe ? ` · ${Math.round(exe.size / 1048576)} MB` : "";
      document.getElementById("rel-line").textContent = `${rel.tag_name}, ${date}${size}`;
      document.getElementById("rel-meta").textContent = `Free · ${rel.tag_name}${size} · 64-bit Windows 10 and 11 · nothing to install`;
    })
    .catch(() => { /* offline or rate-limited: the static text stands */ });

  // ---------------------------------------------------------------- start
  let start = "modern";
  const q = new URLSearchParams(location.search).get("era");
  try { start = q || localStorage.getItem("slop-era") || "modern"; } catch (_) { start = q || "modern"; }
  if (start === "1919") start = "e1919";
  if (start === "2019") start = "e2019";
  setEra(start, false);
  if (calm) {
    paintConsole(outbreakAt(44));   // a still frame mid-outbreak
    wireRun.style.position = "static";
  } else {
    requestAnimationFrame(frame);
  }
})();
