(() => {
  const doc = document.documentElement;
  doc.classList.add("js");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const hasGsap = typeof window.gsap !== "undefined" && typeof window.ScrollTrigger !== "undefined";
  if (!hasGsap) doc.classList.remove("js");

  document.querySelectorAll(".js-year, #year").forEach((el) => { el.textContent = new Date().getFullYear(); });
  const heroEl = document.querySelector(".hero, .page-hero");

  /* ---------------- Split text into words ---------------- */
  function splitWords(el) {
    const wrapText = (text) => {
      const frag = document.createDocumentFragment();
      text.split(/(\s+)/).forEach((part) => {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
        const w = document.createElement("span");
        w.className = "w";
        const inner = document.createElement("span");
        inner.textContent = part;
        w.appendChild(inner);
        frag.appendChild(w);
      });
      return frag;
    };
    const walk = (node) => {
      [...node.childNodes].forEach((child) => {
        if (child.nodeType === 3) child.replaceWith(wrapText(child.textContent));
        else if (child.nodeType === 1 && !child.classList.contains("w")) walk(child);
      });
    };
    walk(el);
    return el.querySelectorAll(".w > span");
  }

  /* ---------------- i18n (TR default, EN via data-en) ---------------- */
  const i18nEls = [...document.querySelectorAll("[data-en]")];
  i18nEls.forEach((el) => { el.dataset.tr = el.innerHTML; });
  const listEls = [...document.querySelectorAll("[data-en-list]")];
  listEls.forEach((ul) => { ul.dataset.trList = [...ul.children].map((li) => li.textContent).join("|"); });

  const escape = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const LANGS = ["tr", "en", "it", "de", "fr", "el"];
  const I18N_BASE = (document.documentElement.dataset.i18n || "i18n/");
  const dicts = {};
  const loadDict = (lang) => {
    if (lang === "tr" || lang === "en") return Promise.resolve(null);
    if (!dicts[lang]) dicts[lang] = fetch(I18N_BASE + lang + ".json").then((r) => r.json()).catch(() => ({}));
    return dicts[lang];
  };

  function applyLang(lang, dict) {
    const t = (en) => (dict && dict[en]) || en;
    doc.lang = lang;
    i18nEls.forEach((el) => {
      if (lang === "tr") { el.innerHTML = el.dataset.tr; return; }
      const txt = t(el.dataset.en);
      if (txt.includes("|")) {
        const [a, b] = txt.split("|");
        el.innerHTML = `${escape(a.trim())} <em>${escape(b.trim())}</em>`;
      } else {
        el.textContent = txt;
      }
    });
    listEls.forEach((ul) => {
      const items = lang === "tr" ? ul.dataset.trList.split("|") : ul.dataset.enList.split("|").map(t);
      [...ul.children].forEach((li, i) => { li.textContent = items[i] || li.textContent; });
    });
    // re-split headings, shown in final state
    document.querySelectorAll(".split").forEach((el) => {
      const words = splitWords(el);
      if (hasGsap) gsap.set(words, { yPercent: 0 });
    });
    const st = document.getElementById("statement");
    if (st) { splitWords(st); updateStatement(); }
    document.querySelectorAll(".lang__select").forEach((sel) => { sel.value = lang; });
    document.querySelector(".burger").setAttribute("aria-label", lang === "tr" ? "Menüyü aç" : t("Open menu"));
    try { localStorage.setItem("rm-lang", lang); } catch (e) {}
    if (hasGsap) ScrollTrigger.refresh();
  }
  const setLanguage = (lang) => loadDict(lang).then((dict) => applyLang(lang, dict));

  document.querySelectorAll(".lang__select").forEach((sel) => sel.addEventListener("change", () => setLanguage(sel.value)));

  /* ---------------- Nav: solid on scroll, hide on scroll-down ---------------- */
  const nav = document.getElementById("nav");
  let lastY = window.scrollY;
  const onScroll = () => {
    const y = window.scrollY;
    const heroH = heroEl ? heroEl.offsetHeight : 0;
    nav.classList.toggle("is-solid", !heroEl || y > heroH - 90);
    if (!document.body.classList.contains("menu-open")) nav.classList.toggle("is-hidden", y > lastY && y > 400);
    lastY = y;
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------------- Mobile drawer ---------------- */
  const burger = document.querySelector(".burger");
  const drawer = document.getElementById("drawer");
  const setMenu = (open) => {
    burger.setAttribute("aria-expanded", String(open));
    drawer.hidden = !open;
    document.body.classList.toggle("menu-open", open);
    if (open) drawer.querySelector("a").focus();
  };
  burger.addEventListener("click", () => setMenu(burger.getAttribute("aria-expanded") !== "true"));
  drawer.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !drawer.hidden) { setMenu(false); burger.focus(); } });

  /* ---------------- Form -> mailto ---------------- */
  const form = document.getElementById("form");
  if (form) form.addEventListener("submit", (e) => {
    e.preventDefault();
    const req = ["f-name", "f-phone", "f-msg"].map((id) => document.getElementById(id));
    let ok = true;
    req.forEach((f) => {
      const bad = !f.value.trim();
      f.closest(".field").classList.toggle("has-err", bad);
      f.setAttribute("aria-invalid", String(bad));
      if (bad) ok = false;
    });
    document.getElementById("form-err").hidden = ok;
    if (!ok) { req.find((f) => !f.value.trim()).focus(); return; }
    const v = (id) => document.getElementById(id).value.trim();
    const subject = `Servis talebi — ${v("f-topic")} — ${v("f-boat") || v("f-name")}`;
    const body = `Ad: ${v("f-name")}\nTelefon: ${v("f-phone")}\nTekne/Motor: ${v("f-boat")}\nKonu: ${v("f-topic")}\n\n${v("f-msg")}`;
    window.location.href = `mailto:info@rodosmakina.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  });

  /* ---------------- Statement word highlight ---------------- */
  const statement = document.getElementById("statement");
  let statementProgress = reduce ? 1 : 0;
  function updateStatement() {
    if (!statement) return;
    const ws = statement.querySelectorAll(".w");
    const n = Math.round(ws.length * statementProgress);
    ws.forEach((w, i) => w.classList.toggle("on", i < n));
  }
  if (statement) splitWords(statement);

  /* ---------------- Count-up ---------------- */
  const counters = document.querySelectorAll(".count");

  if (!hasGsap || reduce) {
    counters.forEach((c) => { c.textContent = c.dataset.to; });
    document.querySelectorAll(".split").forEach(splitWords);
    updateStatement();
    initLang();
    return;
  }

  gsap.registerPlugin(ScrollTrigger);

  /* Hero intro (home .hero or sub-page .page-hero) */
  if (heroEl) {
    const heroImg = heroEl.querySelector(".hero__media img");
    const heroReveals = heroEl.querySelectorAll(".reveal-up");
    const heroContent = heroEl.querySelector(".hero__content, .page-hero__content");
    gsap.set(heroReveals, { opacity: 1, y: 0 });
    const tl = gsap.timeline({ defaults: { ease: "expo.out" } });
    if (heroImg) tl.from(heroImg, { scale: 1.25, duration: 2.4, ease: "power2.out" }, 0);
    tl.from(heroEl.querySelectorAll(".line > *"), { yPercent: 110, duration: 1.4, stagger: 0.12 }, 0.2)
      .from(heroReveals, { y: 26, opacity: 0, duration: 1.1, stagger: 0.1 }, 0.5)
      .from(".nav__inner > *", { y: -20, opacity: 0, duration: 1, stagger: 0.08 }, 0.4);
    const meta = heroEl.querySelector(".hero__meta");
    if (meta) tl.from(meta, { opacity: 0, duration: 1 }, 0.9);

    /* Hero scroll: image zoom + content drift */
    if (heroImg) gsap.to(heroImg, {
      scale: 1.15, yPercent: 8, ease: "none",
      scrollTrigger: { trigger: heroEl, start: "top top", end: "bottom top", scrub: true },
    });
    if (heroContent) gsap.to(heroContent, {
      yPercent: -18, opacity: 0.15, ease: "none",
      scrollTrigger: { trigger: heroEl, start: "40% top", end: "bottom top", scrub: true },
    });
  }

  /* Split headings */
  document.querySelectorAll(".split").forEach((el) => {
    const words = splitWords(el);
    gsap.from(words, {
      yPercent: 110, duration: 1.1, ease: "expo.out", stagger: 0.045,
      scrollTrigger: { trigger: el, start: "top 85%", once: true },
    });
  });

  /* Generic reveals (outside hero) */
  ScrollTrigger.batch(".reveal-up:not(.hero .reveal-up):not(.page-hero .reveal-up)", {
    start: "top 88%",
    once: true,
    onEnter: (els) => gsap.to(els, { opacity: 1, y: 0, duration: 1, ease: "expo.out", stagger: 0.08, overwrite: true }),
  });

  /* Steps */
  gsap.utils.toArray(".step, .faq-group").forEach((s) => {
    gsap.from(s.children, {
      y: 30, opacity: 0, duration: 1, ease: "expo.out", stagger: 0.08,
      scrollTrigger: { trigger: s, start: "top 85%", once: true },
    });
  });

  /* Parallax images */
  gsap.utils.toArray(".parallax").forEach((img) => {
    const wrap = img.closest(".parallax-wrap");
    gsap.fromTo(img, { yPercent: -10 }, {
      yPercent: 6, ease: "none",
      scrollTrigger: { trigger: wrap, start: "top bottom", end: "bottom top", scrub: true },
    });
  });

  /* Clip-path reveal for framed images & mosaic */
  gsap.utils.toArray(".frame, .m").forEach((f, i) => {
    gsap.from(f, {
      clipPath: "inset(18% 12% 18% 12% round 18px)", opacity: 0.4, duration: 1.4, ease: "expo.out",
      scrollTrigger: { trigger: f, start: "top 90%", once: true },
    });
  });

  /* Counters */
  counters.forEach((c) => {
    const obj = { v: 0 };
    gsap.to(obj, {
      v: +c.dataset.to, duration: 1.8, ease: "power3.out",
      onUpdate: () => { c.textContent = Math.round(obj.v); },
      scrollTrigger: { trigger: c, start: "top 90%", once: true },
    });
  });

  /* Statement scrub */
  if (statement) ScrollTrigger.create({
    trigger: statement, start: "top 80%", end: "bottom 45%", scrub: true,
    onUpdate: (self) => { statementProgress = self.progress; updateStatement(); },
  });

  /* Services: horizontal pinned scroll on desktop */
  const mm = gsap.matchMedia();
  mm.add("(min-width: 761px)", () => {
    const track = document.querySelector(".services__track");
    const pin = document.querySelector(".services__pin");
    if (!track || !pin) return;
    const dist = () => Math.max(0, track.scrollWidth - window.innerWidth);
    const tween = gsap.to(track, {
      x: () => -dist(), ease: "none",
      scrollTrigger: {
        trigger: pin, start: "center center", end: () => "+=" + dist(),
        pin: true, scrub: 0.8, invalidateOnRefresh: true, anticipatePin: 1,
      },
    });
    gsap.utils.toArray(".svc").forEach((card) => {
      gsap.from(card.querySelector(".svc__img img"), {
        scale: 1.3, ease: "none",
        scrollTrigger: { trigger: card, containerAnimation: tween, start: "left right", end: "right left", scrub: true },
      });
    });
  });
  mm.add("(max-width: 760px)", () => {
    gsap.utils.toArray(".svc, .scard").forEach((card) => {
      gsap.from(card, { y: 40, opacity: 0, duration: 1, ease: "expo.out", scrollTrigger: { trigger: card, start: "top 90%", once: true } });
    });
  });

  /* Footer wordmark */
  gsap.from(".footer__big", {
    yPercent: 40, opacity: 0, ease: "none",
    scrollTrigger: { trigger: ".footer", start: "top bottom", end: "top 40%", scrub: true },
  });

  initLang();

  function initLang() {
    let saved = null;
    try { saved = localStorage.getItem("rm-lang"); } catch (e) {}
    const nav2 = (navigator.language || "tr").toLowerCase().slice(0, 2);
    const pref = LANGS.includes(saved) ? saved : (LANGS.includes(nav2) ? nav2 : "en");
    if (pref !== "tr") setLanguage(pref);
  }

  window.addEventListener("load", () => ScrollTrigger.refresh());
})();
