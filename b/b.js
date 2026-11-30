(() => {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const hasGsap = typeof window.gsap !== "undefined" && typeof window.ScrollTrigger !== "undefined";
  document.getElementById("year").textContent = new Date().getFullYear();

  /* ---------------- word splitting ---------------- */
  function splitWords(el) {
    const words = el.textContent.trim().split(/\s+/);
    el.innerHTML = words.map((w) => `<span class="w">${w.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]))}</span>`).join(" ");
    return el.querySelectorAll(".w");
  }

  /* ---------------- i18n ---------------- */
  const i18n = [...document.querySelectorAll("[data-en]")];
  i18n.forEach((el) => { el.dataset.tr = el.innerHTML; });
  let wordsProgress = reduce ? 1 : 0;
  const manifesto = document.querySelector(".js-words");
  const paintWords = () => {
    const ws = manifesto.querySelectorAll(".w");
    const n = Math.round(ws.length * wordsProgress);
    ws.forEach((w, i) => w.classList.toggle("on", i < n));
  };

  const LANGS = ["tr", "en", "it", "de", "fr", "el"];
  const dicts = {};
  const loadDict = (lang) => {
    if (lang === "tr" || lang === "en") return Promise.resolve(null);
    if (!dicts[lang]) dicts[lang] = fetch("../i18n/" + lang + ".json").then((r) => r.json()).catch(() => ({}));
    return dicts[lang];
  };
  function applyLang(lang, dict) {
    const t = (en) => ((dict && dict[en]) || en).replace("|", " ");
    document.documentElement.lang = lang;
    i18n.forEach((el) => {
      if (lang === "tr") el.innerHTML = el.dataset.tr;
      else el.textContent = t(el.dataset.en);
    });
    splitWords(manifesto);
    paintWords();
    document.querySelectorAll(".lang__select").forEach((sel) => { sel.value = lang; });
    try { localStorage.setItem("rm-b-lang", lang); } catch (e) {}
    if (hasGsap) ScrollTrigger.refresh();
  }
  const setLang = (lang) => loadDict(lang).then((dict) => applyLang(lang, dict));
  document.querySelectorAll(".lang__select").forEach((sel) => sel.addEventListener("change", () => setLang(sel.value)));
  splitWords(manifesto);

  /* ---------------- accordion ---------------- */
  const items = [...document.querySelectorAll(".acc__item")];
  const imgs = [...document.querySelectorAll(".acc__media img")];
  items.forEach((item) => {
    item.querySelector(".acc__btn").addEventListener("click", () => {
      items.forEach((it) => {
        const on = it === item;
        it.classList.toggle("is-open", on);
        it.querySelector(".acc__btn").setAttribute("aria-expanded", String(on));
      });
      const idx = +item.dataset.img;
      imgs.forEach((im, i) => im.classList.toggle("is-on", i === idx));
    });
  });

  /* ---------------- clock ---------------- */
  const clock = document.getElementById("clock");
  const fmt = new Intl.DateTimeFormat("tr-TR", { timeZone: "Europe/Istanbul", hour: "2-digit", minute: "2-digit" });
  const tick = () => { clock.textContent = fmt.format(new Date()); };
  tick(); setInterval(tick, 10000);

  /* ---------------- rolling list ---------------- */
  const roll = [...document.querySelectorAll("#roll li")];
  let ri = 0;
  const paintRoll = () => {
    const n = roll.length;
    roll.forEach((li, i) => {
      let o = i - ri;
      if (o > n / 2) o -= n;
      if (o < -n / 2) o += n;
      li.style.setProperty("--o", o);
      li.style.setProperty("--d", Math.abs(o));
    });
  };
  paintRoll();
  if (!reduce) setInterval(() => { ri = (ri + 1) % roll.length; paintRoll(); }, 1500);

  /* ---------------- loader ---------------- */
  const loader = document.querySelector(".loader");
  const count = loader.querySelector("b");
  let loaderDone = false;
  const finishLoader = () => {
    if (loaderDone) return;
    loaderDone = true;
    document.body.classList.remove("is-loading");
    if (!hasGsap || reduce) { loader.remove(); return; }
    gsap.to(loader, { yPercent: -100, duration: 1, ease: "expo.inOut", onComplete: () => loader.remove() });
    gsap.from(".hero__h1 > span, .hero__h2 > span", { yPercent: 110, opacity: 0, duration: 1.3, ease: "expo.out", stagger: 0.12, delay: 0.45 });
    gsap.from(".port", { scale: 0.6, opacity: 0, duration: 1.6, ease: "expo.out", delay: 0.35 });
    gsap.from(".hero__aside, .hero__scroll, .nav, .pill", { opacity: 0, y: 20, duration: 1, ease: "expo.out", stagger: 0.08, delay: 0.7 });
  };
  document.body.classList.add("is-loading");
  if (reduce) { count.textContent = "100"; finishLoader(); }
  else {
    const start = performance.now();
    const step = (t) => {
      const p = Math.min(1, (t - start) / 1100);
      count.textContent = Math.round(p * p * (3 - 2 * p) * 100);
      if (p < 1) requestAnimationFrame(step); else setTimeout(finishLoader, 120);
    };
    requestAnimationFrame(step);
    setTimeout(finishLoader, 2500); // fallback if rAF is throttled (background tab)
  }

  /* ---------------- saved language ---------------- */
  let saved = null;
  try { saved = localStorage.getItem("rm-b-lang"); } catch (e) {}
  const nav2 = (navigator.language || "tr").toLowerCase().slice(0, 2);
  const pref = LANGS.includes(saved) ? saved : (LANGS.includes(nav2) ? nav2 : "en");
  if (pref !== "tr") setLang(pref);

  if (!hasGsap || reduce) {
    wordsProgress = 1; paintWords();
    setPortSize();
    return;
  }

  gsap.registerPlugin(ScrollTrigger);

  /* ---------------- smooth scroll ---------------- */
  if (typeof window.Lenis !== "undefined") {
    const lenis = new Lenis({ lerp: 0.1, smoothWheel: true });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach((a) => a.addEventListener("click", (e) => {
      const id = a.getAttribute("href");
      if (id.length < 2) return;
      const target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      lenis.scrollTo(target, { offset: 0, duration: 1.6 });
    }));
  }

  /* ---------------- 1. Hero porthole dive ---------------- */
  const sea = document.querySelector(".hero__sea");
  const port = document.querySelector(".port");
  function setPortSize() {
    const vmin = Math.min(innerWidth, innerHeight);
    const r0 = vmin * (innerWidth < 640 ? 0.34 : 0.21);
    document.documentElement.style.setProperty("--r0", r0 + "px");
    return r0;
  }
  let r0 = setPortSize();
  gsap.set(sea, { "--r": r0 + "px" });

  const heroTl = gsap.timeline({
    scrollTrigger: {
      trigger: ".hero", start: "top top", end: "bottom bottom", scrub: 0.6,
      invalidateOnRefresh: true,
      onRefresh: () => { r0 = setPortSize(); },
    },
  });
  const rMax = () => Math.hypot(innerWidth, innerHeight) / 2 + 30;
  heroTl
    .to(sea, { "--r": () => rMax() + "px", ease: "power2.in", duration: 1 }, 0)
    .to(port, { scale: () => rMax() / r0, ease: "power2.in", duration: 1 }, 0)
    .to(port, { opacity: 0, duration: 0.25 }, 0.75)
    .to(".hero__sea img", { scale: 1, ease: "none", duration: 1 }, 0)
    .to(".hero__h1", { xPercent: -60, opacity: 0, ease: "power1.in", duration: 0.6 }, 0)
    .to(".hero__h2", { xPercent: 60, opacity: 0, ease: "power1.in", duration: 0.6 }, 0)
    .to(".hero__aside, .hero__scroll", { y: 40, opacity: 0, duration: 0.35 }, 0);

  /* ---------------- 2. Manifesto ---------------- */
  ScrollTrigger.create({
    trigger: manifesto, start: "top 80%", end: "bottom 40%", scrub: true,
    onUpdate: (self) => { wordsProgress = self.progress; paintWords(); },
  });
  gsap.from(".mcol, .mlogo", {
    y: 40, opacity: 0, duration: 1, ease: "expo.out", stagger: 0.08,
    scrollTrigger: { trigger: ".manifesto__grid", start: "top 85%" },
  });

  /* ---------------- 3. Rise ---------------- */
  const mm = gsap.matchMedia();
  mm.add("(min-width: 641px)", () => {
    const card = document.querySelector(".rise__card");
    const tl = gsap.timeline({
      scrollTrigger: { trigger: ".rise", start: "top top", end: "+=220%", scrub: 0.6, pin: true, anticipatePin: 1, invalidateOnRefresh: true },
    });
    tl.fromTo(card, { y: () => innerHeight + 40 }, { y: () => -card.offsetHeight - 60, ease: "none", duration: 1 }, 0)
      .fromTo(card, { rotation: -4 }, { rotation: 3, ease: "none", duration: 1 }, 0)
      .fromTo(".rise__tag", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.15 }, 0.2)
      .to(".rise__w1", { xPercent: -8, ease: "none", duration: 1 }, 0)
      .to(".rise__w2", { xPercent: 8, ease: "none", duration: 1 }, 0)
      .to(".rise__sub", { opacity: 0, duration: 0.15 }, 0.3)
      .fromTo(".spec > div", { opacity: 0, y: 16 }, { opacity: 1, y: 0, stagger: 0.03, duration: 0.15 }, 0.42);
  });
  mm.add("(max-width: 640px)", () => {
    gsap.from(".rise__card, .spec > div, .rise__tag", {
      y: 40, opacity: 0, duration: 1, ease: "expo.out", stagger: 0.06,
      scrollTrigger: { trigger: ".rise", start: "top 70%" },
    });
  });

  /* ---------------- 4. Accordion reveal ---------------- */
  gsap.from(".acc__item", {
    y: 30, opacity: 0, duration: 1, ease: "expo.out", stagger: 0.07,
    scrollTrigger: { trigger: ".acc", start: "top 75%" },
  });
  gsap.from(".acc__media", {
    clipPath: "inset(20% 15% 20% 15% round 22px)", duration: 1.6, ease: "expo.out",
    scrollTrigger: { trigger: ".acc", start: "top 75%" },
  });

  /* ---------------- 7. Giant word + compass + ticket ---------------- */
  gsap.fromTo(".giant__word", { xPercent: -42 }, {
    xPercent: -58, ease: "none",
    scrollTrigger: { trigger: ".giant", start: "top bottom", end: "bottom top", scrub: true },
  });
  gsap.to(".compass__outer", {
    rotation: 120, ease: "none",
    scrollTrigger: { trigger: ".giant", start: "top bottom", end: "bottom top", scrub: true },
  });
  gsap.to(".compass__rose", {
    rotation: -200, ease: "none",
    scrollTrigger: { trigger: ".giant", start: "top bottom", end: "bottom top", scrub: true },
  });
  gsap.fromTo(".ticket", { y: 220, rotation: -14, opacity: 0 }, {
    y: 0, rotation: -4, opacity: 1, ease: "power2.out",
    scrollTrigger: { trigger: ".giant", start: "top 70%", end: "center 60%", scrub: true },
  });

  /* ---------------- Nav colour over light sections ---------------- */
  const navEl = document.querySelector(".nav");
  const lightTriggers = [];
  const paintNav = () => navEl.classList.toggle("is-dark", lightTriggers.some((t) => t.isActive));
  document.querySelectorAll(".rise, .acc, .proj, .bar").forEach((sec) => {
    const trg = sec.parentElement.classList.contains("pin-spacer") ? sec.parentElement : sec;
    lightTriggers.push(ScrollTrigger.create({ trigger: trg, start: "top 40px", end: "bottom 40px", onToggle: paintNav }));
  });

  /* ---------------- 8. Footer ---------------- */
  gsap.from(".foot__h, .foot__contact > *", {
    y: 40, opacity: 0, duration: 1.1, ease: "expo.out", stagger: 0.06,
    scrollTrigger: { trigger: ".foot", start: "top 80%" },
  });

  window.addEventListener("load", () => ScrollTrigger.refresh());

})();
