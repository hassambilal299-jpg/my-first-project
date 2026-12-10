(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduced = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* year */
  var yr = $("#yr"); if (yr) yr.textContent = new Date().getFullYear();

  /* header, progress bar, dock, mobile bar */
  var hdr = $(".hdr"), hero = $(".hero"), book = $("#book"), prog = $("#progress"), dock = $("#dock"), mbar = $("#mbar");
  var bookVisible = false, lastY = window.scrollY;
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
    hdr.classList.toggle("scrolled", y > 8);
    var navOpen = $("#nav") && $("#nav").classList.contains("open");
    if (!navOpen) hdr.classList.toggle("hide", y > 500 && y > lastY + 2 && !reduced);
    if (y < lastY - 2) hdr.classList.remove("hide");
    lastY = y;
    if (prog) prog.style.transform = "scaleX(" + (h > 0 ? y / h : 0) + ")";
    var past = y > (hero ? hero.offsetHeight - 120 : 600);
    if (dock) dock.classList.toggle("show", past);
    if (mbar) mbar.classList.toggle("show", past && !bookVisible && !document.querySelector("dialog[open]"));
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
  var bf = $("#bookForm"), out = $("#formOut"), btn = $("#bookBtn"), KEY = null, CAL = null;
  $$("[data-plan]").forEach(function (a) {
    a.addEventListener("click", function () { var s = $("#fPlan"); if (s) s.value = a.getAttribute("data-plan"); });
  });
  fetch("form.json", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) { if (j && j.key && j.key.charAt(0) !== "_") KEY = j.key; if (j && /^https:\/\/calendly\.com\//.test(j.calendly || "")) CAL = j.calendly; })
    .catch(function () {});

  function say(state, text) {
    out.hidden = false; out.setAttribute("data-state", state); out.textContent = text;
  }
  function okEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); }


  /* after a successful submit: open Calendly inline, prefilled */
  function showCal(d) {
    var u = CAL + (CAL.indexOf("?") < 0 ? "?" : "&") + "embed_domain=" + encodeURIComponent(location.hostname || "intivist.com") +
      "&embed_type=Inline&hide_gdpr_banner=1&hide_landing_page_details=1&background_color=ffffff&text_color=0a0c12&primary_color=003ad3" +
      "&name=" + encodeURIComponent(d.get("name") || "") + "&email=" + encodeURIComponent(d.get("email") || "") +
      "&a1=" + encodeURIComponent((d.get("company") || "") + " (" + (d.get("trade") || "") + ", " + (d.get("revenue") || "") + ")");
    var first = (d.get("name") || "").toString().split(" ")[0];
    bf.innerHTML = '<div class="cal"><p class="cal-h">Got it, ' + first.replace(/[<>&"]/g, "") + '. Now pick a time.</p>' +
      '<p class="cal-p">Your details are already filled in. Choose a slot for your 30-minute strategy call.</p>' +
      '<iframe class="cal-embed" title="Book a strategy call" src="' + u + '" width="100%" frameborder="0" loading="lazy"></iframe></div>';
    bf.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
  }

  if (bf) bf.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(bf), bad = [];
    ["name", "company", "phone", "email"].forEach(function (n) {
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
    ["name", "company", "phone", "email", "trade", "revenue", "plan", "message"].forEach(function (n) { p.append(n, (d.get(n) || "").toString()); });
    p.append("problems", d.getAll("pain").join(", ") || "None picked");

    fetch("https://api.web3forms.com/submit", { method: "POST", body: p })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (j && j.success) { if (CAL) showCal(d); else { bf.reset(); say("ok", "Thanks, " + d.get("name") + ". We'll reach out within one business day to set up your call."); } }
        else say("err", "Something went wrong on our end. Please try again in a moment.");
      })
      .catch(function () { say("err", "Couldn't send. Check your connection and try again."); })
      .then(function () { btn.disabled = false; btn.textContent = "Book my strategy call"; });
  });

  /* ---------- v2 motion ---------- */
  /* word-by-word scroll reveal */
  $$("[data-words]").forEach(function (el) {
    function wrap(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var f = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (t) {
            if (!t) return;
            if (/^\s+$/.test(t)) { f.appendChild(document.createTextNode(t)); return; }
            var s = document.createElement("span"); s.className = "w"; s.textContent = t; f.appendChild(s);
          });
          n.parentNode.replaceChild(f, n);
        } else if (n.nodeType === 1) wrap(n);
      });
    }
    wrap(el);
    var ws = $$(".w", el);
    if (reduced) { ws.forEach(function (w) { w.classList.add("on"); }); return; }
    function upd() {
      var r = el.getBoundingClientRect(), vh = window.innerHeight;
      var p = Math.min(1, Math.max(0, (vh * 0.85 - r.top) / (r.height + vh * 0.35)));
      var n = Math.round(p * ws.length);
      ws.forEach(function (w, i) { w.classList.toggle("on", i < n); });
    }
    window.addEventListener("scroll", upd, { passive: true }); upd();
  });

  /* count-up */
  var cio = "IntersectionObserver" in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return; cio.unobserve(e.target);
      var el = e.target, to = +el.getAttribute("data-count"), t0 = null;
      if (reduced) { el.textContent = to; return; }
      requestAnimationFrame(function step(t) {
        if (!t0) t0 = t; var p = Math.min(1, (t - t0) / 1200);
        el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(step);
      });
    });
  }, { threshold: 0.6 }) : null;
  $$("[data-count]").forEach(function (el) { if (cio) cio.observe(el); else el.textContent = el.getAttribute("data-count"); });

  /* without / with toggle */
  var tg = $(".toggle"), stage = $(".vs-stage");
  if (tg && stage) {
    var auto = null;
    function setVs(v) {
      stage.setAttribute("data-state", v); tg.classList.toggle("is-with", v === "with");
      $$("button", tg).forEach(function (b) { b.setAttribute("aria-selected", String(b.getAttribute("data-vs") === v)); });
    }
    $$("button", tg).forEach(function (b) { b.addEventListener("click", function () { clearInterval(auto); setVs(b.getAttribute("data-vs")); }); });
    if (!reduced && "IntersectionObserver" in window) {
      var vio = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { vio.disconnect(); setTimeout(function () { if (auto !== false) setVs("with"); }, 2600); }
      }, { threshold: 0.6 });
      vio.observe(stage);
    }
  }

  /* pinned horizontal system cards (desktop) */
  var sys = $("#system"), pin = $(".sys-pin"), track = $("#sysTrack");
  if (sys && track) {
    var dist = 0, on = false;
    function layout() {
      on = !reduced && window.innerWidth > 900 && window.innerHeight >= 700;
      sys.classList.toggle("pinned", on);
      track.style.transform = "";
      if (!on) { sys.style.height = ""; return; }
      dist = Math.max(0, track.scrollWidth - window.innerWidth);
      sys.style.height = (pin.offsetHeight + dist) + "px";
      move();
    }
    function move() {
      if (!on) return;
      var p = Math.min(1, Math.max(0, -sys.getBoundingClientRect().top / (dist || 1)));
      track.style.transform = "translate3d(" + (-p * dist) + "px,0,0)";
    }
    window.addEventListener("scroll", move, { passive: true });
    window.addEventListener("resize", layout);
    window.addEventListener("load", layout); layout();
    if ("IntersectionObserver" in window) {
      var sio = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) e.target.classList.add("in-view"); }); }, { threshold: 0.4 });
      $$(".sys-card", track).forEach(function (c) { sio.observe(c); });
    } else $$(".sys-card", track).forEach(function (c) { c.classList.add("in-view"); });
  }

  /* program details */
  var PROGS = {
    ignite: { band: "Under $1M revenue", name: "Ignite",
      lead: "For shops that are busy but leaking. You're paying for calls you never answer. Ignite plugs the leak first: every call, chat and web lead answered and booked, day or night.",
      cols: [["Channels", ["Talking website", "Google Business Profile", "Missed-call text-back"]],
             ["Deliverables", ["New high-converting website", "AI voice & chat agent trained on your price book", "Review request after every job", "Online booking to your calendar"]],
             ["Optimizations", ["Monthly strategy call", "Booked-call reporting", "Agent script tuning"]]],
      steps: ["Day 1: kickoff, price book, service area and rules", "Days 2–14: site built, agent trained, your CSRs test-call it", "Day 14: live, with weekly check-ins for the first month"] },
    surge: { band: "$1M–$3M revenue", name: "Surge",
      lead: "For shops with traction that want a full board every month, not just in July and January. Surge adds paid demand and turns your customer list into repeat revenue.",
      cols: [["Channels", ["Google Ads", "Local Services Ads", "Email & SMS to past customers"]],
             ["Deliverables", ["Everything in Ignite", "Membership renewal campaigns", "Shoulder-season tune-up pushes", "Service & city landing pages"]],
             ["Optimizations", ["Call tracking by source", "Cost per booked call", "Seasonal budget planning"]]],
      steps: ["Day 1: kickoff plus ad account and CRM access", "Days 2–14: site, agent, campaigns and tracking built", "Day 14: live, with weekly check-ins and the first budget review at day 30"] },
    dominate: { band: "$3M–$10M revenue", name: "Dominate",
      lead: "For operators going after the replacement and storm work in their market. Dominate puts you everywhere homeowners look and follows up on every estimate your comfort advisors leave on the table.",
      cols: [["Channels", ["Google, LSA, Meta & YouTube", "Social: 4+ platforms", "Retargeting"]],
             ["Deliverables", ["Everything in Surge", "Short-form video from your jobs", "AI follow-up on unsold estimates", "Storm-response campaigns (roofing)"]],
             ["Optimizations", ["Close-rate tracking", "Revenue by source", "Competitive positioning"]]],
      steps: ["Day 1: deep-dive kickoff and content plan", "Days 2–14: full system built, first video shoot scheduled", "Day 14: live, with weekly check-ins and a 30-day results review"] },
    command: { band: "$10M+ revenue", name: "Command",
      lead: "For multi-location shops that want a growth department without the payroll. Command adds the AI voice agent to your main phone line, recruiting for techs and installers, and a dedicated strategist.",
      cols: [["Channels", ["Every channel in Dominate", "AI voice agent on your main line", "Recruiting ads"]],
             ["Deliverables", ["Everything in Dominate", "Overflow & after-hours call handling", "Multi-location sites & pages", "Tech & installer hiring funnels"]],
             ["Optimizations", ["Dedicated strategist", "Leadership reporting", "Quarterly growth planning"]]],
      exclusive: "Command exclusive: AI voice agent on your main phone line",
      steps: ["Day 1: leadership kickoff across locations", "Days 2–14: system, phone agent and hiring funnels built", "Day 14: phased go-live, location by location"] }
  };
  var dlg = $("#progDialog");
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  $$("[data-prog]").forEach(function (b) {
    b.addEventListener("click", function () {
      var p = PROGS[b.getAttribute("data-prog")]; if (!p || !dlg) return;
      $("#pdBand").textContent = p.band; $("#pdTitle").textContent = p.name + " Growth Program";
      $("#pdLead").innerHTML = esc(p.lead) + (p.exclusive ? '<br><span class="pd-x-ex">' + esc(p.exclusive) + "</span>" : "");
      $("#pdCols").innerHTML = p.cols.map(function (c) { return '<div class="pd-col"><p class="pd-h">' + esc(c[0]) + "</p><ul>" + c[1].map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul></div>"; }).join("");
      $("#pdSteps").innerHTML = p.steps.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("");
      $("#pdCta").setAttribute("data-plan", p.name);
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
    });
  });
  if (dlg) {
    $$("[data-close]", dlg).forEach(function (x) { x.addEventListener("click", function () {
      var pl = x.getAttribute("data-plan"); if (pl) { var s = $("#fPlan"); if (s) s.value = pl; }
      dlg.close ? dlg.close() : dlg.removeAttribute("open");
    }); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
  }

  /* ---------- step form ---------- */
  if (bf && $(".sf-step", bf)) {
    var steps = $$(".sf-step", bf), cur = 0, back = $("#sfBack"), bar = $("#sfBar"), cnt = $("#sfCount");
    function go(i) {
      cur = Math.max(0, Math.min(steps.length - 1, i));
      steps.forEach(function (s, k) { s.classList.toggle("is-on", k === cur); s.classList.toggle("is-done", k < cur); });
      bar.style.width = ((cur + 1) / steps.length * 100) + "%";
      cnt.textContent = "Step " + (cur + 1) + " of " + steps.length;
      back.hidden = cur === 0;
      if (cur === steps.length - 1) {
        var d = new FormData(bf), pains = d.getAll("pain").length;
        $("#sfSum").textContent = [d.get("trade"), d.get("revenue"), pains ? pains + (pains > 1 ? " problems" : " problem") + " to fix" : ""].filter(Boolean).join(" · ") + ". Last step, then pick a time.";
      }
      var f = $("input:not([type=hidden]):not(.hp), button", steps[cur]);
      if (f && cur > 0) setTimeout(function () { try { f.focus({ preventScroll: true }); } catch (e) {} }, 350);
    }
    $$('input[type="radio"]', bf).forEach(function (r) {
      r.addEventListener("change", function () { var at = cur; setTimeout(function () { if (cur === at) go(cur + 1); }, 260); });
    });
    $$("[data-next]", bf).forEach(function (b) { b.addEventListener("click", function () { go(cur + 1); }); });
    back.addEventListener("click", function () { go(cur - 1); });
    go(0);
  }

  /* ================= v3 ================= */
  var CAL_URL = "https://calendly.com/hassambilal299/30min";
  fetch("form.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) { if (j && /^https:\/\/calendly\.com\//.test(j.calendly || "")) { CAL_URL = j.calendly; var dl = $("#calDirect"); if (dl) dl.href = CAL_URL; } }).catch(function () {});

  function openDlg(d) { if (!d) return; if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute("open", ""); onScroll(); }
  function closeDlg(d) { if (!d) return; if (d.close) d.close(); else d.removeAttribute("open"); onScroll(); }
  $$(".modal").forEach(function (m) {
    m.addEventListener("click", function (e) { if (e.target === m) closeDlg(m); });
    $$("[data-mclose]", m).forEach(function (x) { x.addEventListener("click", function () { closeDlg(m); }); });
    m.addEventListener("close", onScroll);
  });

  /* Book a call: Calendly in a modal */
  var calM = $("#calModal"), calF = $("#calFrame");
  function openCal(plan) {
    var u = CAL_URL + (CAL_URL.indexOf("?") < 0 ? "?" : "&") + "embed_domain=" + encodeURIComponent(location.hostname || "intivist.com") +
      "&embed_type=Inline&hide_gdpr_banner=1&hide_landing_page_details=1&background_color=ffffff&text_color=0a0c12&primary_color=003ad3" + (plan ? "&a1=" + encodeURIComponent("Interested in: " + plan) : "");
    if (calF.getAttribute("src") !== u) calF.setAttribute("src", u);
    closeDlg($("#mailModal"));
    openDlg(calM);
  }
  $$("[data-cal]").forEach(function (b) {
    b.addEventListener("click", function (e) {
      e.preventDefault();
      var plan = b.getAttribute("data-plan") || (b.id === "pdCta" ? ($("#pdTitle").textContent || "").replace(" Growth Program", "") : "");
      closeDock(); closeNav && closeNav();
      openCal(plan);
    });
  });

  /* Email us: auto-send modal (Web3Forms -> our inbox) */
  var mailM = $("#mailModal"), mf = $("#mailForm"), mOut = $("#mailOut"), mBtn = $("#mailBtn");
  function openMail(topic) {
    if (topic) { var r = $('input[name="topic"][value="' + topic + '"]', mf); if (r) r.checked = true; }
    mOut.hidden = true; closeDlg(calM); openDlg(mailM);
    setTimeout(function () { var n = $("#mName"); if (n && !n.value) try { n.focus(); } catch (e) {} }, 80);
  }
  $$("[data-email]").forEach(function (b) {
    b.addEventListener("click", function (e) { e.preventDefault(); closeDock(); closeNav && closeNav(); openMail(b.getAttribute("data-topic")); });
  });
  function msay(state, html) { mOut.hidden = false; mOut.setAttribute("data-state", state); mOut.innerHTML = html; }
  if (mf) mf.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(mf), bad = [];
    [["name", function (v) { return v.length > 1; }], ["email", okEmail], ["message", function (v) { return v.length > 3; }]].forEach(function (f) {
      var el = mf.elements[f[0]], v = (d.get(f[0]) || "").toString().trim(), ok = f[1](v);
      el.classList.toggle("bad", !ok); if (!ok) bad.push(el);
    });
    if (bad.length) { msay("err", "Please add your name, a valid email and a short message."); bad[0].focus(); return; }
    if (d.get("botcheck")) return;
    if (!KEY) { msay("err", 'The form is offline right now. Please email <a href="mailto:info@intivist.com">info@intivist.com</a> directly.'); return; }
    mBtn.disabled = true; mBtn.textContent = "Sending...";
    var p = new FormData();
    p.append("access_key", KEY);
    p.append("subject", "New email from intivist.com: " + d.get("topic") + " (" + d.get("name") + ")");
    p.append("from_name", "Intivist website");
    p.append("replyto", d.get("email"));
    ["topic", "name", "email", "company", "phone", "message"].forEach(function (n) { p.append(n, (d.get(n) || "").toString()); });
    fetch("https://api.web3forms.com/submit", { method: "POST", body: p })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (j && j.success) { mf.reset(); msay("ok", "Sent. It&rsquo;s in our inbox now, and we&rsquo;ll reply to " + esc(d.get("email")) + " within one business day."); }
        else msay("err", 'Something went wrong. Please email <a href="mailto:info@intivist.com">info@intivist.com</a> directly.');
      })
      .catch(function () { msay("err", 'Couldn&rsquo;t send. Check your connection, or email <a href="mailto:info@intivist.com">info@intivist.com</a>.'); })
      .then(function () { mBtn.disabled = false; mBtn.innerHTML = 'Send email <span class="arr">&rarr;</span>'; });
  });

  /* floating dock */
  var dockBtn = $("#dockBtn"), dockMenu = $("#dockMenu");
  function closeDock() { if (!dockMenu) return; dockMenu.hidden = true; dockBtn.setAttribute("aria-expanded", "false"); }
  if (dockBtn) {
    dockBtn.addEventListener("click", function (e) { e.stopPropagation(); var o = dockMenu.hidden; dockMenu.hidden = !o; dockBtn.setAttribute("aria-expanded", String(o)); });
    document.addEventListener("click", function (e) { if (!$("#dock").contains(e.target)) closeDock(); });
    $$("a", dockMenu).forEach(function (a) { a.addEventListener("click", closeDock); });
  }

  /* announcement bar */
  var tb = $("#topbar");
  try { if (sessionStorage.getItem("tbx")) tb.classList.add("gone"); } catch (e) {}
  if ($("#topbarX")) $("#topbarX").addEventListener("click", function () { tb.classList.add("gone"); try { sessionStorage.setItem("tbx", 1); } catch (e) {} });


  /* split headline */
  $$(".split").forEach(function (h) {
    var i = 0;
    (function wrapW(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var f = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (t) {
            if (!t) return;
            if (/^\s+$/.test(t)) { f.appendChild(document.createTextNode(" ")); return; }
            var o = document.createElement("span"); o.className = "sw";
            var s = document.createElement("span"); s.textContent = t; s.style.setProperty("--i", i++);
            o.appendChild(s); f.appendChild(o);
          });
          n.parentNode.replaceChild(f, n);
        } else if (n.nodeType === 1) wrapW(n);
      });
    })(h);
    requestAnimationFrame(function () { requestAnimationFrame(function () { h.classList.add("go"); }); });
  });

  var fine = window.matchMedia && matchMedia("(hover:hover) and (pointer:fine)").matches;

  /* tilt + spotlight cards */
  if (fine && !reduced) $$(".tilt").forEach(function (c) {
    var lift = c.classList.contains("pop") && window.innerWidth > 1100 ? -16 : -6;
    c.addEventListener("mousemove", function (e) {
      var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      c.style.setProperty("--mx", (x * 100) + "%"); c.style.setProperty("--my", (y * 100) + "%");
      c.style.transition = "transform .15s ease-out, box-shadow .3s, border-color .3s, background .3s";
      c.style.transform = "perspective(900px) rotateX(" + ((0.5 - y) * 6).toFixed(2) + "deg) rotateY(" + ((x - 0.5) * 8).toFixed(2) + "deg) translateY(" + lift + "px)";
    });
    c.addEventListener("mouseleave", function () { c.style.transition = "transform .6s var(--ease), box-shadow .3s, border-color .3s, background .3s"; c.style.transform = ""; });
  });

  /* magnetic buttons */
  if (fine && !reduced) $$(".btn-mag").forEach(function (b) {
    b.addEventListener("mousemove", function (e) {
      var r = b.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
      b.style.transform = "translate(" + (x * 0.18).toFixed(1) + "px," + (y * 0.3).toFixed(1) + "px)";
    });
    b.addEventListener("mouseleave", function () { b.style.transform = ""; });
  });

  /* click ripple on every button */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".btn"); if (!b || reduced) return;
    var r = b.getBoundingClientRect(), s = Math.max(r.width, r.height), rip = document.createElement("span");
    rip.className = "rip"; rip.style.width = rip.style.height = s + "px";
    rip.style.left = (e.clientX - r.left - s / 2) + "px"; rip.style.top = (e.clientY - r.top - s / 2) + "px";
    b.appendChild(rip); setTimeout(function () { rip.remove(); }, 650);
  });

  /* hero mouse parallax */
  var hv = $("#heroVis");
  if (hv && fine && !reduced) {
    hero.addEventListener("mousemove", function (e) {
      var x = e.clientX / window.innerWidth - 0.5, y = e.clientY / window.innerHeight - 0.5;
      $$("[data-depth]", hv).forEach(function (el) { var d = +el.getAttribute("data-depth"); el.style.translate = (-x * d).toFixed(1) + "px " + (-y * d).toFixed(1) + "px"; });
    });
  }

  /* spotlight on dark sections */
  if (fine && !reduced) $$(".spot-dark").forEach(function (s) {
    s.addEventListener("mousemove", function (e) { var r = s.getBoundingClientRect(); s.style.setProperty("--sx", (e.clientX - r.left) + "px"); s.style.setProperty("--sy", (e.clientY - r.top) + "px"); s.style.setProperty("--so", 1); });
    s.addEventListener("mouseleave", function () { s.style.setProperty("--so", 0); });
  });

  /* lazy videos: play in view, pause out of view */
  var vids = $$("video[data-src]");
  if ("IntersectionObserver" in window) {
    var vio2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) {
          if (!v.getAttribute("src")) { v.src = v.getAttribute("data-src"); }
          if (!reduced) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
        } else if (!v.paused) v.pause();
      });
    }, { rootMargin: "200px 0px", threshold: 0.15 });
    vids.forEach(function (v) { vio2.observe(v); });
  }

  /* cinematic frame grows to full width; big marquee moves with scroll */
  var cf = $("#cineFrame"), bm = $("#bigmq"), bmX = 0, bmLast = window.scrollY;
  function cine() {
    if (cf && !reduced) {
      var r = cf.getBoundingClientRect(), vh = window.innerHeight;
      var p = Math.min(1, Math.max(0, (vh - r.top) / (vh * 0.9)));
      cf.style.setProperty("--cs", (0.88 + 0.12 * p).toFixed(4));
      cf.style.setProperty("--cr", (32 - 20 * p).toFixed(1) + "px");
    }
  }
  window.addEventListener("scroll", cine, { passive: true }); cine();
  if (bm && !reduced) {
    var half = 0, bmVis = false;
    function measure() { half = bm.scrollWidth / 2; }
    measure(); window.addEventListener("resize", measure); window.addEventListener("load", measure);
    new IntersectionObserver(function (es) { bmVis = es[0].isIntersecting; }).observe(bm);
    (function loop() {
      var y = window.scrollY, dy = y - bmLast; bmLast = y;
      if (bmVis && half) { bmX = (bmX + 0.6 + Math.abs(dy) * 0.5) % half; bm.style.transform = "translate3d(" + (-bmX) + "px,0,0)"; }
      requestAnimationFrame(loop);
    })();
  }

  /* terminal call log types in */
  var tl = $("#termLog");
  if (tl) {
    var lis = $$("li", tl);
    if (reduced || !("IntersectionObserver" in window)) lis.forEach(function (l) { l.classList.add("on"); });
    else new IntersectionObserver(function (es, ob) {
      if (!es[0].isIntersecting) return; ob.disconnect();
      lis.forEach(function (l, i) { setTimeout(function () { l.classList.add("on"); }, 300 + i * 650); });
    }, { threshold: 0.4 }).observe(tl);
  }

  /* stacking cards shrink as the next one covers them */
  var sts = $$(".st");
  if (sts.length && !reduced) {
    function stack() {
      sts.forEach(function (s, i) {
        var n = sts[i + 1]; if (!n) return;
        var a = s.getBoundingClientRect(), b = n.getBoundingClientRect();
        var p = Math.min(1, Math.max(0, 1 - (b.top - a.top) / a.height));
        s.style.transform = "scale(" + (1 - p * 0.05).toFixed(4) + ")";
        s.style.filter = p > 0.02 ? "brightness(" + (1 - p * 0.12).toFixed(3) + ")" : "";
      });
    }
    window.addEventListener("scroll", stack, { passive: true }); stack();
  }

})();
