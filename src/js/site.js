(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduced = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* year */
  var yr = $("#yr"); if (yr) yr.textContent = new Date().getFullYear();

  /* header shadow + mobile CTA */
  var hdr = $(".hdr"), mcta = $(".mcta"), hero = $(".hero"), book = $("#book");
  var bookVisible = false;
  function onScroll() {
    var y = window.scrollY;
    hdr.classList.toggle("scrolled", y > 8);
    if (mcta) mcta.classList.toggle("show", y > (hero ? hero.offsetHeight - 80 : 600) && !bookVisible);
  }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* mobile nav */
  var burger = $("#burger"), nav = $("#nav");
  function closeNav() { nav.classList.remove("open"); burger.setAttribute("aria-expanded", "false"); burger.setAttribute("aria-label", "Open menu"); }
  burger.addEventListener("click", function () {
    var open = !nav.classList.contains("open");
    nav.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  });
  $$("a", nav).forEach(function (a) { a.addEventListener("click", closeNav); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeNav(); });

  /* reveal on scroll, staggered within each parent */
  var rv = $$(".rv");
  if ("IntersectionObserver" in window && !reduced) {
    var groups = new Map();
    rv.forEach(function (el) {
      var p = el.parentElement, i = groups.get(p) || 0;
      el.style.setProperty("--d", Math.min(i * 0.08, 0.4) + "s");
      groups.set(p, i + 1);
    });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
  } else { rv.forEach(function (el) { el.classList.add("in"); }); }

  if (book && "IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { bookVisible = es[0].isIntersecting; onScroll(); }, { threshold: 0.05 }).observe(book);
  }

  /* missed-call calculator */
  var rMiss = $("#rMiss"), rClose = $("#rClose"), rTicket = $("#rTicket");
  function money(n) { return "$" + Math.round(n).toLocaleString("en-US"); }
  function fill(r) { r.style.setProperty("--p", ((r.value - r.min) / (r.max - r.min) * 100) + "%"); }
  function calc() {
    var m = +rMiss.value, c = +rClose.value, t = +rTicket.value;
    $("#vMiss").textContent = m; $("#vClose").textContent = c + "%"; $("#vTicket").textContent = money(t);
    $("#calcOut").textContent = money(m * (c / 100) * t * 4.33);
    [rMiss, rClose, rTicket].forEach(fill);
  }
  if (rMiss) { [rMiss, rClose, rTicket].forEach(function (r) { r.addEventListener("input", calc); }); calc(); }

  /* ---------- talking website demo ---------- */
  var log = $("#talkLog"), chipsEl = $("#chips"), form = $("#talkForm"), input = $("#talkText");
  var mic = $("#micBtn"), soundBtn = $("#soundBtn"), stateEl = $("#talkState");
  var voiceOn = true, busy = false, started = false, voice = null;
  var synth = window.speechSynthesis;

  function pickVoice() {
    if (!synth) return;
    var vs = synth.getVoices().filter(function (v) { return /^en[-_]US/i.test(v.lang); });
    var pref = ["Samantha", "Google US English", "Microsoft Aria", "Microsoft Jenny", "Ava", "Allison", "Zira"];
    for (var i = 0; i < pref.length; i++) {
      for (var j = 0; j < vs.length; j++) { if (vs[j].name.indexOf(pref[i]) !== -1) { voice = vs[j]; return; } }
    }
    voice = vs[0] || null;
  }
  if (synth) { pickVoice(); if ("onvoiceschanged" in synth) synth.onvoiceschanged = pickVoice; }

  function setState(t, speaking) {
    stateEl.innerHTML = "";
    stateEl.appendChild(document.createTextNode(t));
    if (speaking) { var b = document.createElement("span"); b.className = "bars"; b.innerHTML = "<i></i><i></i><i></i><i></i>"; stateEl.appendChild(b); }
  }

  function speak(text, done) {
    if (!voiceOn || !synth || !userActed) { if (done) setTimeout(done, 300); return; }
    synth.cancel();
    var u = new SpeechSynthesisUtterance(text.replace(/&/g, "and"));
    if (voice) u.voice = voice;
    u.rate = 1.04; u.pitch = 1;
    u.onstart = function () { setState("Speaking", true); mic.classList.add("speaking"); };
    u.onend = u.onerror = function () { setState("Online now. Ask me anything"); mic.classList.remove("speaking"); if (done) done(); };
    synth.speak(u);
  }

  function scrollLog() { log.scrollTop = log.scrollHeight; }
  function addMsg(text, who, cls) {
    var m = document.createElement("div");
    m.className = "msg " + who + (cls ? " " + cls : "");
    if (cls === "book") { m.innerHTML = "<b>&#10003; JOB BOOKED</b>"; m.appendChild(document.createTextNode(text)); }
    else m.textContent = text;
    log.appendChild(m); scrollLog(); return m;
  }
  function botSay(text, opts, cb) {
    busy = true;
    var t = document.createElement("div"); t.className = "msg bot typing"; t.innerHTML = "<i></i><i></i><i></i>";
    log.appendChild(t); scrollLog();
    setState("Typing");
    setTimeout(function () {
      t.remove();
      addMsg(text, "bot", opts && opts.cls);
      busy = false;
      setChips(opts && opts.chips);
      speak(text, cb);
      if (!voiceOn || !userActed) { setState("Online now. Ask me anything"); }
    }, Math.min(500 + text.length * 9, 1500));
  }

  var DEFAULT_CHIPS = ["My AC is blowing warm air", "How much is a tune-up?", "Do you do free roof inspections?", "Do you offer financing?"];
  var SLOT_CHIPS = ["Tonight, 7 to 9pm", "Tomorrow, 8 to 10am", "Tomorrow, 1 to 3pm"];

  function setChips(list) {
    chipsEl.innerHTML = "";
    (list || DEFAULT_CHIPS).forEach(function (c) {
      var b = document.createElement("button"); b.type = "button"; b.className = "chip"; b.textContent = c;
      b.addEventListener("click", function () { userActed = true; ask(c); });
      chipsEl.appendChild(b);
    });
  }

  var KB = [
    { k: /^(tonight|tomorrow), \d/i, slot: true },
    { k: /text the on-call/i, a: "Done. I've texted our on-call tech your details and they'll call you within 15 minutes. Please stay outside until they do.", c: ["Thanks!"] },
    { k: /^(yes|book|schedule)\b/i, a: "Great. Here are the next openings. Which one works for you?", c: SLOT_CHIPS },
    { k: /gas|smell|carbon|co detector|smoke|sparks?/i, a: "If you smell gas, leave the house now and call 911 or your gas company from outside. Once you're safe, I'll get our on-call tech to you right away. Want me to text them now?", c: ["Yes, text the on-call tech", "Book a regular visit"] },
    { k: /warm air|not cool|no cool|ac.*(broke|out|stopped|not)|air condition|a\/c|blowing hot/i, a: "Sorry, that's rough in this heat. It's often a capacitor, a frozen coil or low refrigerant. We have a tech on call tonight. The diagnostic is $89, or $129 after hours, and it comes off the repair. Should I book you in?", c: ["Yes, book me in", "What does a new AC cost?", "Do you offer financing?"] },
    { k: /no heat|furnace|heater|heat pump|cold house|heating/i, a: "No heat is a priority call for us. Our diagnostic is $89, or $129 after hours, credited to the repair. Do you want the first available slot?", c: ["Yes, book me in", "Do you offer financing?"] },
    { k: /tune|maintenance|service plan|check.?up|clean/i, a: "A full tune-up is $99 per system. Our Comfort Club plan is $15 a month and covers two tune-ups a year, priority booking and 15% off repairs. Want to book a tune-up?", c: ["Book a tune-up", "Tell me about Comfort Club"] },
    { k: /comfort club|membership|plan/i, a: "Comfort Club is $15 a month. You get spring and fall tune-ups, no after-hours fees, priority scheduling and 15% off repairs. I can sign you up at your first visit.", c: ["Book a tune-up", "Do you offer financing?"] },
    { k: /new (ac|unit|system)|replace|replacement|install|how much.*(ac|unit|system)|cost.*(ac|unit|system)/i, a: "Most full system replacements we do land between $7,500 and $14,000, depending on size and efficiency. A comfort advisor gives you exact options for free, in person or by video. Want me to set that up?", c: ["Yes, book a free estimate", "Do you offer financing?"] },
    { k: /financ|payment|monthly|credit/i, a: "Yes. We offer financing with approved credit, including 0% options for 18 months on new systems. You can apply in about two minutes during your estimate.", c: ["Book a free estimate", "How much is a tune-up?"] },
    { k: /insur|claim|adjuster/i, a: "We work with all major insurance carriers. We document the damage with photos and can meet your adjuster on site. Coverage decisions are up to your insurer, but we will help you through every step.", c: ["Book an inspection", "Do you offer financing?"] },
    { k: /roof|shingle|leak|hail|storm|inspection|gutter/i, a: "Yes, roof inspections are free. We check for hail and wind damage, take photos and walk you through the insurance claim process if there's damage. Want to book an inspection this week?", c: ["Yes, book an inspection", "Do you work with insurance?"] },
    { k: /area|where|serve|zip|city|located|come to/i, a: "We cover the whole metro area and anywhere within about 40 miles. If you tell me your ZIP code when you book, I'll confirm it.", c: ["Book a visit", "How much is a tune-up?"] },
    { k: /hours|open|weekend|sunday|saturday|24/i, a: "The office is open 7am to 6pm on weekdays, but I'm here 24/7 and we have a tech on call every night and weekend.", c: ["Book a visit"] },
    { k: /human|person|real|someone|talk to|call me|manager/i, a: "Of course. I'll have someone from the team call you back. During business hours that's usually within 15 minutes. What's the best number to reach you?", c: ["Book a visit instead"] },
    { k: /book|schedule|appointment|come out|send someone|yes|visit|estimate|available|text the on-call/i, a: "Great. Here are the next openings. Which one works for you?", c: SLOT_CHIPS, slots: true },
    { k: /price|cost|how much|charge|fee/i, a: "The diagnostic visit is $89, or $129 after hours, and it comes off the repair. Tune-ups are $99. Roof inspections are free. What do you need help with?", c: DEFAULT_CHIPS },
    { k: /thank|thanks|great|perfect|awesome/i, a: "You're welcome! Anything else I can help with?", c: DEFAULT_CHIPS },
    { k: /\b(hi|hello|hey)\b/i, a: "Hi! I'm the Summit Heating and Air assistant. I can answer questions and book a visit any time. What's going on at your place?", c: DEFAULT_CHIPS }
  ];

  function answer(q) {
    for (var i = 0; i < KB.length; i++) {
      if (KB[i].k.test(q)) {
        if (KB[i].slot) {
          botSay("You're booked for " + q.replace(/^\w/, function (c) { return c.toLowerCase(); }) + ". Your tech will text you when they're on the way.", { cls: "book", chips: ["Thanks!", "How much is a tune-up?"] });
          return;
        }
        botSay(KB[i].a, { chips: KB[i].c });
        return;
      }
    }
    botSay("Good question. I don't want to guess on that one, so I'll pass it to the team and they'll text you back. Meanwhile, can I help you book a visit?", { chips: ["Book a visit", "How much is a tune-up?"] });
  }

  function ask(q) {
    q = (q || "").trim(); if (!q || busy) return;
    if (synth) synth.cancel();
    addMsg(q, "me");
    setChips([]);
    answer(q);
  }

  var userActed = false;
  form.addEventListener("submit", function (e) { e.preventDefault(); userActed = true; ask(input.value); input.value = ""; });

  function greet() {
    if (started) return; started = true;
    botSay("Hi! Thanks for visiting Summit Heating & Air. I can answer questions out loud or by text and book a visit 24/7. What's going on at your place?", { chips: DEFAULT_CHIPS });
  }
  var demo = $(".talk");
  if ("IntersectionObserver" in window) {
    var dio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { setTimeout(greet, 700); dio.disconnect(); } }, { threshold: 0.4 });
    dio.observe(demo);
  } else greet();

  /* "Hear the demo" plays a short scripted exchange out loud */
  var playing = false;
  $$("[data-start-demo]").forEach(function (b) {
    b.addEventListener("click", function (e) {
      e.preventDefault(); userActed = true; voiceOn = true; soundBtn.setAttribute("aria-pressed", "true");
      demo.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" });
      if (playing) return; playing = true;
      var run = function () {
        if (!started) { started = true; }
        addMsg("My AC is blowing warm air. Can someone come out?", "me");
        setChips([]);
        var ac = KB.filter(function (x) { return x.k.test("blowing warm air"); })[0];
        botSay(ac.a, { chips: ac.c }, function () { playing = false; });
      };
      setTimeout(run, started ? 300 : 900);
    });
  });

  soundBtn.addEventListener("click", function () {
    voiceOn = !voiceOn; userActed = true;
    soundBtn.setAttribute("aria-pressed", String(voiceOn));
    if (!voiceOn && synth) { synth.cancel(); setState("Online now. Ask me anything"); mic.classList.remove("speaking"); }
  });

  /* voice input */
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition, rec = null, listening = false;
  mic.addEventListener("click", function () {
    userActed = true;
    if (!started) greet();
    if (!SR) {
      input.focus();
      input.placeholder = "Voice input isn't supported here. Type instead";
      return;
    }
    if (listening && rec) { rec.stop(); return; }
    if (synth) synth.cancel();
    rec = new SR(); rec.lang = "en-US"; rec.interimResults = true; rec.maxAlternatives = 1;
    rec.onstart = function () { listening = true; mic.classList.add("on"); setState("Listening..."); };
    rec.onresult = function (e) {
      var t = ""; for (var i = e.resultIndex; i < e.results.length; i++) t += e.results[i][0].transcript;
      input.value = t;
      if (e.results[e.results.length - 1].isFinal) { input.value = ""; ask(t); }
    };
    rec.onerror = function (e) {
      if (e.error === "not-allowed" || e.error === "service-not-allowed") input.placeholder = "Mic blocked. Type your question instead";
    };
    rec.onend = function () { listening = false; mic.classList.remove("on"); if (!busy) setState("Online now. Ask me anything"); };
    try { rec.start(); } catch (err) { /* already started */ }
  });

  /* ---------- booking form ---------- */
  var bf = $("#bookForm"), out = $("#formOut"), btn = $("#bookBtn"), KEY = null;
  $$("[data-plan]").forEach(function (a) {
    a.addEventListener("click", function () { var s = $("#fPlan"); if (s) s.value = a.getAttribute("data-plan"); });
  });
  fetch("form.json", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) { if (j && j.key && j.key.charAt(0) !== "_") KEY = j.key; })
    .catch(function () {});

  function say(state, text) {
    out.hidden = false; out.setAttribute("data-state", state); out.textContent = text;
  }
  function okEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); }

  if (bf) bf.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(bf), bad = [];
    ["name", "company", "phone", "email", "trade"].forEach(function (n) {
      var el = bf.elements[n], v = (d.get(n) || "").toString().trim();
      var invalid = !v || (n === "email" && !okEmail(v)) || (n === "phone" && v.replace(/\D/g, "").length < 10);
      el.classList.toggle("bad", invalid); if (invalid) bad.push(el);
    });
    if (bad.length) { say("err", "Please check the highlighted fields. We need a valid phone number and email to reach you."); bad[0].focus(); return; }
    if (d.get("botcheck")) return;
    if (!KEY) { say("err", "The form isn't connected right now. Please try again in a minute."); return; }

    btn.disabled = true; btn.textContent = "Sending...";
    var p = new FormData();
    p.append("access_key", KEY);
    p.append("subject", "Strategy call request: " + d.get("company") + " (" + d.get("trade") + ")");
    p.append("from_name", "Intivist website");
    ["name", "company", "phone", "email", "trade", "plan", "website", "message"].forEach(function (n) { p.append(n, (d.get(n) || "").toString()); });

    fetch("https://api.web3forms.com/submit", { method: "POST", body: p })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (j && j.success) { bf.reset(); say("ok", "Thanks, " + d.get("name") + ". We'll reach out within one business day to set up your call."); }
        else say("err", "Something went wrong on our end. Please try again in a moment.");
      })
      .catch(function () { say("err", "Couldn't send. Check your connection and try again."); })
      .then(function () { btn.disabled = false; btn.textContent = "Book my strategy call"; });
  });
})();
