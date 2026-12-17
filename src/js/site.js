(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduced = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia && matchMedia("(pointer: fine)").matches;

  $$("[data-yr]").forEach(function (e) { e.textContent = new Date().getFullYear(); });

  /* ---------- config: form key + calendar ---------- */
  var CFG = { key: null, cal: null };
  var cfgReady = fetch("/form.json", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) {
      if (j && j.key && j.key.charAt(0) !== "_") CFG.key = j.key;
      if (j && /^https:\/\/calendly\.com\//.test(j.calendly || "")) CFG.cal = j.calendly;
      return CFG;
    }).catch(function () { return CFG; });

  /* ---------- header, progress, mobile bar ---------- */
  var hdr = $(".hdr"), prog = $("#progress"), mbar = $("#mbar"), hero = $(".hero"), ftr = $(".ftr");
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
    hdr.classList.toggle("scrolled", y > 8);
    if (prog) prog.style.transform = "scaleX(" + (h > 0 ? Math.min(1, y / h) : 0) + ")";
    if (mbar) {
      var past = y > (hero ? hero.offsetHeight - 80 : 400);
      var nearEnd = ftr && ftr.getBoundingClientRect().top < window.innerHeight;
      mbar.classList.toggle("show", past && !nearEnd && !document.body.classList.contains("no-mbar"));
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------- mobile nav ---------- */
  var burger = $("#burger"), mnav = $("#mnav");
  function setNav(open) {
    mnav.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    document.documentElement.style.overflow = open ? "hidden" : "";
  }
  if (burger) {
    burger.addEventListener("click", function () { setNav(!mnav.classList.contains("open")); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") setNav(false); });
    $$("a", mnav).forEach(function (a) { a.addEventListener("click", function () { setNav(false); }); });
  }
  /* desktop dropdowns: close on Escape, keyboard friendly */
  $$(".nav-i").forEach(function (li) {
    li.addEventListener("keydown", function (e) { if (e.key === "Escape") { var a = $(".nav-a", li); a.blur(); } });
  });

  /* ---------- split headline ---------- */
  $$(".split").forEach(function (h) {
    if (reduced) { h.classList.add("in"); return; }
    var walk = function (node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var w = document.createElement("span"); w.className = "w";
            var i = document.createElement("span"); i.textContent = part; w.appendChild(i); frag.appendChild(w);
          });
          n.parentNode.replaceChild(frag, n);
        } else if (n.nodeType === 1 && n.tagName !== "BR") walk(n);
      });
    };
    walk(h);
    $$(".w>span", h).forEach(function (s, k) { s.style.transitionDelay = (k * 0.05) + "s"; });
    requestAnimationFrame(function () { setTimeout(function () { h.classList.add("in"); }, 120); });
  });

  /* ---------- reveal ---------- */
  var rv = $$(".rv,.rv-l");
  if ("IntersectionObserver" in window && !reduced) {
    var groups = new Map();
    rv.forEach(function (el) {
      var p = el.parentElement, i = groups.get(p) || 0;
      el.style.transitionDelay = Math.min(i * 0.07, 0.35) + "s";
      groups.set(p, i + 1);
    });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add("in"); });

  /* ---------- lazy videos: play in view ---------- */
  var vids = $$("video[data-lazy]");
  if ("IntersectionObserver" in window) {
    var vio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) {
          if (!v.src && v.dataset.src) { v.src = v.dataset.src; }
          if (!reduced) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
        } else if (!v.paused) v.pause();
      });
    }, { rootMargin: "200px 0px" });
    vids.forEach(function (v) { vio.observe(v); });
  }

  /* ---------- pointer effects ---------- */
  if (fine && !reduced) {
    $$(".sc,.agent,.way").forEach(function (c) {
      c.addEventListener("pointermove", function (e) {
        var r = c.getBoundingClientRect();
        c.style.setProperty("--mx", (e.clientX - r.left) + "px");
        c.style.setProperty("--my", (e.clientY - r.top) + "px");
      });
    });
    $$(".tilt").forEach(function (c) {
      c.addEventListener("pointermove", function (e) {
        var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        c.style.transform = "perspective(900px) rotateY(" + (x * 6) + "deg) rotateX(" + (-y * 6) + "deg) translateY(-6px)";
      });
      c.addEventListener("pointerleave", function () { c.style.transform = ""; });
    });
    var iv = $(".ivis");
    if (iv) {
      var parts = $$("[data-depth]", iv);
      iv.closest(".hero").addEventListener("pointermove", function (e) {
        var x = e.clientX / window.innerWidth - .5, y = e.clientY / window.innerHeight - .5;
        parts.forEach(function (p) { var d = +p.dataset.depth; p.style.translate = (x * d) + "px " + (y * d) + "px"; });
      });
    }
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".btn");
    if (!b || reduced) return;
    var r = b.getBoundingClientRect(), s = Math.max(r.width, r.height), d = document.createElement("span");
    d.className = "ripple"; d.style.width = d.style.height = s + "px";
    d.style.left = (e.clientX - r.left - s / 2) + "px"; d.style.top = (e.clientY - r.top - s / 2) + "px";
    b.appendChild(d); setTimeout(function () { d.remove(); }, 650);
  });

  /* ---------- missed-call calculator ---------- */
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

  /* ---------- shared form helpers ---------- */
  function okEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); }
  function say(out, state, text) { out.hidden = false; out.setAttribute("data-state", state); out.textContent = text; }
  function send(fields) {
    return cfgReady.then(function () {
      if (!CFG.key) throw new Error("nokey");
      var p = new FormData();
      p.append("access_key", CFG.key);
      p.append("from_name", "Intivist website");
      Object.keys(fields).forEach(function (k) { p.append(k, fields[k] == null ? "" : String(fields[k])); });
      return fetch("https://api.web3forms.com/submit", { method: "POST", body: p }).then(function (r) { return r.json(); })
        .then(function (j) { if (!j || !j.success) throw new Error("fail"); return j; });
    });
  }

  /* ---------- AI receptionist demo ---------- */
  if ($("#talkLog")) (function () {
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
  })();

  /* ---------- step form + calendar (book page) ---------- */
  var bf = $("#bookForm");
  if (bf) {
    var steps = $$(".sf-step", bf), cur = 0, back = $("#sfBack"), bar = $("#sfBar"), cnt = $("#sfCount");
    var stage = $("#calStage"), frameUrl = "", calFrame = null;
    var qs = new URLSearchParams(location.search), plan = qs.get("plan");
    var PLANS = { "full-board": "Full Board", "fleet-builder": "Fleet Builder", "market-leader": "Market Leader", "territory-owner": "Territory Owner", "founding": "Founding partner offer" };
    if (plan && PLANS[plan]) {
      $("#fPlan").value = PLANS[plan];
      var pc = $("#planChip"); if (pc) { pc.hidden = false; $("b", pc).textContent = PLANS[plan]; }
    }
    function stepValid(i) {
      var s = steps[i];
      if ($$("input[type=radio]", s).length) {
        var name = $("input[type=radio]", s).name;
        if (!bf.querySelector("input[name='" + name + "']:checked")) { flash(s, "Pick one to continue."); return false; }
      }
      if (s.dataset.need === "pain") {
        var any = $$("input[name=pain]:checked", s).length;
        var oth = $("#painOther"), ot = $("#painOtherText");
        if (!any) { flash(s, "Pick at least one, or choose Other and tell us."); return false; }
        if (oth.checked && !ot.value.trim()) { ot.classList.add("bad"); ot.focus(); flash(s, "Tell us a little about the problem."); return false; }
      }
      return true;
    }
    function flash(s, t) {
      var o = $(".sf-err", s); if (!o) { o = document.createElement("p"); o.className = "form-out sf-err"; o.setAttribute("role", "alert"); s.appendChild(o); }
      o.setAttribute("data-state", "err"); o.textContent = t; o.hidden = false;
    }
    function go(i) {
      cur = Math.max(0, Math.min(steps.length - 1, i));
      steps.forEach(function (s, k) { s.classList.toggle("on", k === cur); var e = $(".sf-err", s); if (e) e.hidden = true; });
      bar.style.width = ((cur + 1) / steps.length * 100) + "%";
      cnt.textContent = "Step " + (cur + 1) + " of " + steps.length;
      back.hidden = cur === 0;
      var f = $("input:not([type=hidden]):not(.hp)", steps[cur]);
      if (f && cur > 0 && fine) setTimeout(function () { try { f.focus({ preventScroll: true }); } catch (e) {} }, 300);
    }
    $$("input[type=radio]", bf).forEach(function (r) {
      r.addEventListener("change", function () { var at = cur; setTimeout(function () { if (cur === at) go(cur + 1); }, 240); });
    });
    $$("[data-next]", bf).forEach(function (b) { b.addEventListener("click", function () { if (stepValid(cur)) go(cur + 1); }); });
    back.addEventListener("click", function () { go(cur - 1); });
    var oth = $("#painOther"), otWrap = $("#painOtherWrap");
    oth.addEventListener("change", function () { otWrap.hidden = !oth.checked; if (oth.checked) $("#painOtherText").focus(); });
    $("#painOtherText").addEventListener("input", function () { this.classList.remove("bad"); });
    go(0);

    function details() {
      var d = new FormData(bf);
      var pains = d.getAll("pain").filter(function (p) { return p !== "Other"; });
      var other = (d.get("pain_other") || "").toString().trim();
      if (other) pains.push("Other: " + other);
      return { d: d, pains: pains };
    }
    function buildUrl(d) {
      if (!CFG.cal) return "";
      return CFG.cal + (CFG.cal.indexOf("?") < 0 ? "?" : "&") +
        "embed_domain=" + encodeURIComponent(location.hostname || "intivist.com") +
        "&embed_type=Inline&hide_gdpr_banner=1&hide_landing_page_details=1&background_color=ffffff&text_color=0a0c12&primary_color=003ad3" +
        "&name=" + encodeURIComponent((d.get("name") || "").toString().trim()) +
        "&email=" + encodeURIComponent((d.get("email") || "").toString().trim()) +
        "&a1=" + encodeURIComponent([(d.get("company") || "").toString().trim(), d.get("trade"), d.get("revenue")].filter(Boolean).join(" · "));
    }
    /* load the calendar in the background while they type, so it's ready the moment they submit */
    var pre;
    function preload() {
      clearTimeout(pre);
      pre = setTimeout(function () {
        cfgReady.then(function () {
          var d = new FormData(bf);
          if (!(d.get("name") || "").toString().trim() || !okEmail((d.get("email") || "").toString().trim())) return;
          var u = buildUrl(d); if (!u || u === frameUrl) return;
          frameUrl = u;
          if (!calFrame) {
            calFrame = document.createElement("iframe");
            calFrame.title = "Pick a time for your strategy call";
            $("#calFrameWrap").appendChild(calFrame);
          }
          calFrame.src = u;
          calFrame.addEventListener("load", function () { var sk = $(".cal-sk", stage); if (sk) sk.remove(); }, { once: true });
        });
      }, 700);
    }
    ["name", "email", "company"].forEach(function (n) { bf.elements[n].addEventListener("input", preload); });

    var out = $("#formOut"), btn = $("#bookBtn");
    bf.addEventListener("submit", function (e) {
      e.preventDefault();
      if (cur !== steps.length - 1) { if (stepValid(cur)) go(cur + 1); return; }
      var x = details(), d = x.d, bad = [];
      ["name", "company", "phone", "email"].forEach(function (n) {
        var el = bf.elements[n], v = (d.get(n) || "").toString().trim();
        var invalid = !v || (n === "email" && !okEmail(v)) || (n === "phone" && v.replace(/\D/g, "").length < 10);
        el.classList.toggle("bad", invalid); if (invalid) bad.push(el);
      });
      if (bad.length) { say(out, "err", "Please check the highlighted fields. We need a working phone number and email."); bad[0].focus(); return; }
      if (d.get("botcheck")) return;
      btn.disabled = true; btn.firstChild.textContent = "Sending ";
      send({
        subject: "New strategy call request: " + d.get("company") + " (" + d.get("trade") + ", " + d.get("revenue") + ")",
        name: d.get("name"), company: d.get("company"), phone: d.get("phone"), email: d.get("email"), replyto: d.get("email"),
        website: d.get("website"), trade: d.get("trade"), revenue: d.get("revenue"), program_interest: d.get("plan"),
        problems: x.pains.join("; ") || "None picked", notes: d.get("message"), page: location.pathname + location.search
      }).then(function () {
        out.hidden = true;
        $("#sfWrap").hidden = true;
        var first = (d.get("name") || "").toString().trim().split(/\s+/)[0].replace(/[<>&"]/g, "");
        $("#calHi").textContent = "Thanks, " + first + ". Now pick a time.";
        if (!CFG.cal) { $("#calHi").textContent = "Thanks, " + first + ". We have your details."; $("#calSub").textContent = "We'll call you within one business day to set up your strategy call."; stage.classList.add("live"); stage.querySelector(".cal-wrap").hidden = true; return; }
        var u = buildUrl(d);
        if (!calFrame) { frameUrl = ""; } 
        if (u !== frameUrl) {
          if (!calFrame) { calFrame = document.createElement("iframe"); calFrame.title = "Pick a time for your strategy call"; $("#calFrameWrap").appendChild(calFrame); }
          calFrame.addEventListener("load", function () { var sk = $(".cal-sk", stage); if (sk) sk.remove(); }, { once: true });
          calFrame.src = u; frameUrl = u;
        }
        stage.classList.add("live");
        document.body.classList.add("no-mbar");
        stage.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
      }).catch(function (err) {
        say(out, "err", err && err.message === "nokey" ? "The form isn't connected right now. Please email info@intivist.com and we'll set up your call." : "Something went wrong sending your details. Please try again in a moment.");
      }).then(function () { btn.disabled = false; btn.firstChild.textContent = "Pick a time "; });
    });
    /* Calendly tells the page when a meeting is booked */
    window.addEventListener("message", function (e) {
      if (!/calendly\.com$/.test((e.origin || "").replace(/^https?:\/\//, "").split(":")[0])) return;
      if (e.data && e.data.event === "calendly.event_scheduled") {
        $("#calDone").hidden = false;
        $("#calDone").scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" });
      }
    });
  }

  /* ---------- message form (contact page) ---------- */
  var mf = $("#msgForm");
  if (mf) mf.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(mf), out = $("#msgOut"), b = $("button[type=submit]", mf), bad = [];
    ["name", "email", "message"].forEach(function (n) {
      var el = mf.elements[n], v = (d.get(n) || "").toString().trim();
      var invalid = !v || (n === "email" && !okEmail(v));
      el.classList.toggle("bad", invalid); if (invalid) bad.push(el);
    });
    if (bad.length) { say(out, "err", "Please add your name, a valid email and a short message."); bad[0].focus(); return; }
    if (d.get("botcheck")) return;
    b.disabled = true;
    send({ subject: "Website message from " + d.get("name") + (d.get("company") ? " (" + d.get("company") + ")" : ""), name: d.get("name"), email: d.get("email"), replyto: d.get("email"), company: d.get("company"), phone: d.get("phone"), message: d.get("message"), page: location.pathname })
      .then(function () { mf.reset(); say(out, "ok", "Sent. We'll reply within one business day. Want to move faster? Book a call any time."); })
      .catch(function () { say(out, "err", "Couldn't send right now. Please email info@intivist.com directly."); })
      .then(function () { b.disabled = false; });
  });

  /* ---------- newsletter ---------- */
  $$(".nl-f").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var em = f.elements.email, v = em.value.trim(), out = f.parentNode.querySelector(".form-out"), b = $("button", f);
      if (!okEmail(v)) { em.classList.add("bad"); say(out, "err", "Please enter a valid email."); em.focus(); return; }
      if (f.elements.botcheck && f.elements.botcheck.value) return;
      em.classList.remove("bad"); b.disabled = true;
      send({ subject: "Newsletter signup: " + v, email: v, replyto: v, list: "The Full Board Brief", page: location.pathname })
        .then(function () { f.reset(); say(out, "ok", "You're on the list. First issue lands at the start of next month."); })
        .catch(function () { say(out, "err", "Couldn't sign you up right now. Please try again later."); })
        .then(function () { b.disabled = false; });
    });
  });
})();

/* education video slots: click to play with sound and controls */
document.querySelectorAll("[data-edu]").forEach(function (w) {
  var v = w.querySelector("video"), b = w.querySelector(".edu-play");
  if (!v || !b) return;
  b.addEventListener("click", function () { v.controls = true; v.play(); });
  v.addEventListener("play", function () { w.classList.add("playing"); });
  v.addEventListener("ended", function () { w.classList.remove("playing"); });
});
