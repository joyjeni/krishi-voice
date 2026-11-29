/* Krishi Voice, the page. It listens (browser speech recognition), sends what it heard to
   /api/turn, shows the reply and reads it aloud (browser speech synthesis). All wording
   comes from the server, so the page holds no answers of its own.

   Judge mode ("How it decided", or ?judge=1 in the address) shows, for every turn, what
   arrived, the words that counted, the steps of the decision and the source of the answer.
   It also offers test sentences and stand-ins for the microphone. It is in English only.

   The page works in four languages: Kannada, Hindi, Tamil and English. The language chosen at
   the top decides what the round button listens for, which wording is shown, and which voice
   reads the reply. */
(function () {
  "use strict";

  var SILENCE_MS = 6000;                      // nothing heard for this long counts as silence
  var $ = function (id) { return document.getElementById(id); };
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var synth = window.speechSynthesis || null;

  // The tag the browser's speech tools use for each language. The server sends the same list.
  var SPEECH = { kn: "kn-IN", hi: "hi-IN", ta: "ta-IN", en: "en-IN" };

  var app = { lang: "kn", session: null, ui: null, services: [], tries: [], last: null, recog: null, timer: null,
              sent: false, busy: false, micState: "idle", notice: null, judge: false, turns: [], shown: -1 };

  function stored(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function store(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* no storage */ } }

  // The language: ?lang= in the address, else the one chosen last time, else the browser's own
  // language if it is Hindi, Tamil or Kannada, else Kannada. A browser set to English gets Kannada
  // too: English is chosen with its button at the top, or with ?lang=en.
  function firstLanguage() {
    var inAddress = /[?&]lang=([a-z]{2})/.exec(window.location.search);
    if (inAddress && SPEECH[inAddress[1]]) { store("krishi-voice-lang", inAddress[1]); return inAddress[1]; }
    var last = stored("krishi-voice-lang");
    if (last && SPEECH[last]) { return last; }
    var own = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""]);
    for (var i = 0; i < own.length; i++) {
      var code = String(own[i]).slice(0, 2).toLowerCase();
      if (code === "hi" || code === "ta" || code === "kn") { return code; }
    }
    return "kn";
  }
  app.lang = firstLanguage();
  var asked = /[?&]judge=([01])/.exec(window.location.search);
  app.judge = asked ? asked[1] === "1" : stored("krishi-voice-judge") === "1";
  if (asked) { store("krishi-voice-judge", asked[1]); }

  function t(key) { return app.ui && app.ui[key] ? app.ui[key][app.lang] : ""; }
  // On screen, keep a phone number on one line (a hyphen that does not break).
  function unbroken(text) { return text.replace(/(\d)-(?=\d)/g, "$1‑"); }
  function pick(line) { return line ? unbroken(line[app.lang] || "") : ""; }
  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) { node.textContent = text; }
    if (cls) { node.className = cls; }
    return node;
  }

  // ---------------------------------------------------------------- labels
  function langButtons() { return Array.prototype.slice.call(document.querySelectorAll(".lang button")); }

  function paintLabels() {
    document.documentElement.lang = app.lang;
    langButtons().forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.lang === app.lang)); });
    if (!app.ui) { return; }
    $("title").textContent = t("title");
    $("tagline").textContent = t("tagline");
    $("box-label").textContent = t("box_label");
    $("send").textContent = t("send");
    $("replay-label").textContent = t("play_again");
    $("restart").textContent = t("start_over");
    $("log-link").textContent = t("test_log");
    $("judge-toggle").textContent = t("how_decided");
    $("prototype-note").textContent = t("prototype_note");
    paintMic();
    paintTries();
  }

  function paintMic() {
    var mic = $("mic");
    mic.dataset.state = app.micState;
    if (!Recognition) {
      mic.disabled = true;
      $("mic-label").textContent = t("mic_idle");
      notice("mic_missing");
      return;
    }
    $("mic-label").textContent = t(app.micState === "listening" ? "mic_listening"
      : app.micState === "thinking" ? "mic_thinking" : "mic_idle");
    mic.setAttribute("aria-label", $("mic-label").textContent);
  }

  function setMic(state) { app.micState = state; paintMic(); }

  function notice(key) {
    var box = $("notice");
    app.notice = key || null;
    box.hidden = !key;
    box.textContent = key ? t(key) : "";
  }

  // ---------------------------------------------------------------- talking to the server
  function turn(body) {
    if (app.busy) { return; }
    app.busy = true;
    setMic("thinking");
    body.session_id = app.session;
    if (app.judge && $("judge-down").checked) { body.forecast_down = true; }
    fetch("/api/turn", { method: "POST", headers: { "Content-Type": "application/json" },
                         body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) { throw new Error("status " + r.status); } return r.json(); })
      .then(function (reply) {
        app.session = reply.session_id;
        app.last = reply;
        if (reply.explain) { app.turns.push(reply.explain); app.shown = app.turns.length - 1; }
        if (app.notice === "server_down") { notice(null); }
        show(reply);
        paintJudge();
        if (body.kind !== "start") {
          if (app.judge && $("judge-quiet").checked) { hush(); } else { speak(reply.say); }
          reveal($("talk"));
        }
      })
      .catch(function () { notice("server_down"); })
      .then(function () { app.busy = false; setMic("idle"); });
  }

  // Bring the reply into view, unless all of it is already on screen (as it is on a wide screen).
  function reveal(node) {
    var box = node.getBoundingClientRect();
    var height = window.innerHeight || document.documentElement.clientHeight;
    if (box.top < 0 || box.bottom > height) { node.scrollIntoView({ block: "start", behavior: "auto" }); }
  }

  // Send a sentence that was typed, dictated, or tapped in the judge-mode list.
  function sendText(text, fromList) {
    var body = { kind: "utterance", source: "typed", text: text };
    var as = app.judge ? sendAs() : "typed";
    if (as !== "typed") {                              // a stand-in for the microphone
      body.source = "mic";
      body.simulated = true;
      body.confidence = as === "none" ? null : parseFloat(as);
    }
    if (fromList) { body.new_question = true; }
    stopListening();
    turn(body);
  }

  // ---------------------------------------------------------------- showing a reply
  function chips(holder, items) {
    holder.textContent = "";
    (items || []).forEach(function (item) {
      var b = el("button", pick(item.label));
      b.type = "button";
      b.addEventListener("click", function () { stopListening(); turn({ kind: "button", choice: item.id }); });
      holder.appendChild(b);
    });
  }

  function show(reply) {
    var card = reply.card;
    $("card").hidden = !card;
    if (card) {
      // After a tap on a service button the "sentence" is that button's name: show it in the page's language.
      var tapped = app.services.filter(function (s) { return s.name.en === reply.heard; })[0];
      var said = tapped ? pick(tapped.name) : reply.heard;
      $("card-service").textContent = pick(card.service);
      $("card-heard").textContent = said ? t("you_said") + ": " + said : "";
      $("card-answer").textContent = pick(card.answer);
      $("card-source").textContent = pick(card.source);
    }
    $("message").textContent = pick(reply.message);
    chips($("options"), reply.options);
    chips($("buttons"), reply.buttons.map(function (b) { return { id: b.id, label: b.label }; }));
    var help = $("helpline");
    help.hidden = !reply.helpline;
    if (reply.helpline) {
      help.href = "tel:" + reply.helpline.replace(/[^0-9+]/g, "");
      help.textContent = t("call_helpline") + " " + unbroken(reply.helpline);
    }
    $("replay").hidden = false;
    // The box shows what was heard or typed. A tap on a button is neither, so it leaves the box alone.
    var byTap = reply.explain && reply.explain.input === "button";
    if (!byTap && reply.heard !== null && reply.heard !== undefined && reply.heard !== "") { $("heard").value = reply.heard; }

    // What the app remembers of this conversation, so the farmer can see what a follow-up will lean on.
    var kept = (reply.remembered || []).map(pick);
    $("remembered").hidden = !kept.length;
    $("remembered").textContent = kept.length ? t("remembered") + ": " + kept.join(", ") : "";

    // On the greeting only: what can be asked about.
    var greeting = reply.state === "GREET";
    $("can-ask").hidden = !greeting || !app.services.length;
    $("can-ask").textContent = greeting
      ? t("can_ask") + ": " + app.services.map(function (s) { return pick(s.name); }).join(", ") + "." : "";

    var log = "/log?session=" + encodeURIComponent(reply.session_id);
    $("log-link").href = log;
    $("judge-log").href = log;
  }

  // ---------------------------------------------------------------- reading aloud
  function voiceFor(lang, voices) {
    var fits = voices.filter(function (v) { return v.lang.replace("_", "-").toLowerCase().indexOf(lang) === 0; });
    if (lang === "en") {
      var indian = fits.filter(function (v) { return /en-in/i.test(v.lang.replace("_", "-")); });
      if (indian.length) { return indian[0]; }
    }
    return fits[0] || null;
  }

  function speaking(on) { document.body.classList.toggle("speaking", !!on); }

  function hush() {
    if (synth) { synth.cancel(); }
    speaking(false);
  }

  function speak(say) {
    if (!say) { return; }
    if (!synth || typeof SpeechSynthesisUtterance === "undefined") { notice("no_voice"); return; }
    hush();
    var voices = synth.getVoices() || [];
    var lang = app.lang;
    var voice = voiceFor(lang, voices);
    if (lang !== "en" && !voice && voices.length) {      // the device lists its voices and none is in this language
      lang = "en";
      voice = voiceFor("en", voices);
      notice("no_own_voice");
    } else if (app.notice === "no_own_voice") {
      notice(null);
    }
    var u = new SpeechSynthesisUtterance(say[lang]);
    u.lang = SPEECH[lang];
    if (voice) { u.voice = voice; }
    u.rate = 0.95;
    u.onstart = function () { speaking(true); };
    u.onend = u.onerror = function () { speaking(false); };
    synth.speak(u);
  }

  // ---------------------------------------------------------------- listening
  function stopListening() {
    clearTimeout(app.timer);
    if (app.recog) { app.sent = true; try { app.recog.abort(); } catch (e) { /* already stopped */ } app.recog = null; }
    if (app.micState === "listening") { setMic("idle"); }
  }

  function listen() {
    if (!Recognition || app.busy) { return; }
    if (app.recog) { stopListening(); return; }          // a second press stops listening
    hush();                                              // do not let the app hear itself
    if (app.notice !== "no_own_voice") { notice(null); }
    var r = new Recognition();
    app.recog = r;
    app.sent = false;
    r.lang = SPEECH[app.lang];
    r.interimResults = true;
    r.continuous = false;
    r.maxAlternatives = 1;

    function finish(body) {
      if (app.sent) { return; }
      app.sent = true;
      clearTimeout(app.timer);
      app.recog = null;
      try { r.abort(); } catch (e) { /* already stopped */ }
      setMic("idle");
      if (body) { turn(body); }
    }
    function silenceClock() {
      clearTimeout(app.timer);
      app.timer = setTimeout(function () { finish({ kind: "silence" }); }, SILENCE_MS);
    }

    r.onresult = function (event) {
      silenceClock();
      var text = "", confidence = null, final = false;
      for (var i = 0; i < event.results.length; i++) {
        var alt = event.results[i][0];
        text += alt.transcript;
        if (event.results[i].isFinal) { final = true; confidence = alt.confidence; }
      }
      $("heard").value = text.trim();
      if (final) {
        // Some browsers report 0 when they give no confidence; the server then repeats the sentence back.
        finish({ kind: "utterance", source: "mic", text: text.trim(),
                 confidence: confidence > 0 ? confidence : null });
      }
    };
    r.onerror = function (event) {
      if (event.error === "no-speech") { finish({ kind: "silence" }); return; }
      if (event.error === "aborted") { return; }
      finish(null);
      notice(event.error === "not-allowed" || event.error === "service-not-allowed" ? "mic_blocked"
        : event.error === "network" ? "mic_network" : "mic_missing");
    };
    r.onend = function () { finish({ kind: "silence" }); };   // ended with nothing final

    setMic("listening");
    silenceClock();
    try { r.start(); } catch (e) { finish(null); notice("mic_missing"); }
  }

  // ---------------------------------------------------------------- judge mode: how it decided
  function sendAs() {
    var picked = document.querySelector('input[name="send-as"]:checked');
    return picked ? picked.value : "typed";
  }

  function arrivedWords(x) {
    var stand = x.input.indexOf("simulated") >= 0;
    var conf = typeof x.confidence === "number" ? "confidence " + x.confidence.toFixed(2)
                                                : "the browser gave no confidence";
    if (x.input.indexOf("mic") === 0) {
      return (stand ? "A stand-in for the microphone, sent from judge mode, " : "By microphone, ") + conf;
    }
    if (x.input.indexOf("silence") === 0) {
      return stand ? "A silence sent from judge mode" : "Silence: the microphone heard nothing";
    }
    if (x.input === "typed") { return "Typed or dictated into the box"; }
    if (x.input === "button") { return "A tap on the button “" + x.arrived + "”"; }
    return "The page opened, or Start over was pressed";
  }

  // A 0 to 1 scale with the two limits the rules use, and a pin where this turn's confidence fell.
  function scale(conf, limits) {
    var low = limits.say_again_below, sure = limits.repeat_back_below;
    var words = "Below " + low.toFixed(2) + " the app asks to say it again. Below " + sure.toFixed(2) +
                " it repeats the sentence back. From " + sure.toFixed(2) + " it goes on.";
    var box = el("div", null, "scale");
    var track = el("div", null, "scale-track");
    track.setAttribute("role", "img");
    track.setAttribute("aria-label", "Confidence " + conf.toFixed(2) + " on a scale from 0 to 1.");
    [[low, "zone-low"], [sure - low, "zone-mid"], [1 - sure, "zone-sure"]].forEach(function (zone) {
      var part = el("span", null, "zone " + zone[1]);
      part.style.width = (zone[0] * 100) + "%";
      track.appendChild(part);
    });
    var pin = el("span", null, "scale-pin");
    pin.style.left = (Math.max(0, Math.min(1, conf)) * 100) + "%";
    track.appendChild(pin);
    box.appendChild(track);
    var ends = el("div", null, "scale-ends");
    [["0", 0], [low.toFixed(1), low], [sure.toFixed(1), sure], ["1", 1]].forEach(function (mark) {
      var label = el("span", mark[0]);
      label.style.left = (mark[1] * 100) + "%";
      ends.appendChild(label);
    });
    box.appendChild(ends);
    box.appendChild(el("p", words, "scale-words"));
    return box;
  }

  function fact(list, label, value) {
    var dd = el("dd");
    if (typeof value === "string") { dd.textContent = value; } else { dd.appendChild(value); }
    list.appendChild(el("dt", label));
    list.appendChild(dd);
  }

  function resultWords(x) {
    if (x.state === "ANSWER") { return "Answered by " + x.service + "."; }
    if (x.state === "CONFIRM" || x.state === "ASK") { return "The app asked a question and now waits for " + x.waiting_for + "."; }
    if (x.state === "BUTTONS") { return "No answer. The four buttons and the helpline are on screen."; }
    if (x.state === "GREET") { return "The greeting."; }
    return "No answer. The app listens again.";
  }

  function renderTurn(x) {
    var list = $("judge-facts");
    list.textContent = "";
    $("judge-turn-title").textContent = "Turn " + x.turn + ", decided on the server in " + x.server_ms + " ms";

    var arrived = el("div");
    arrived.appendChild(el("p", arrivedWords(x) + "."));
    if (x.input.indexOf("mic") === 0 && typeof x.confidence === "number") { arrived.appendChild(scale(x.confidence, x.limits)); }
    fact(list, "Arrived", arrived);

    if (x.arrived && x.input !== "button") { fact(list, "Heard", x.arrived); }
    if (x.sentence && x.sentence !== x.arrived) { fact(list, "Sentence in question", x.sentence); }

    var r = x.reading;
    if (r) {
      var words = el("div");
      if (!r.services.length) {
        words.appendChild(el("p", "No word in the lists matched."));
      }
      r.services.forEach(function (s) {
        var row = el("p", null, "scored");
        row.appendChild(el("span", s.name, "scored-name"));
        row.appendChild(el("span", "score " + s.score, "scored-total"));
        s.words.forEach(function (w) { row.appendChild(el("span", w.word + " +" + w.weight, "word")); });
        words.appendChild(row);
      });
      fact(list, "Words that counted", words);

      var also = [];
      if (r.district) { also.push("district " + r.district); }
      if (r.district_choices.length) { also.push("two possible districts, " + r.district_choices.join(" and ")); }
      if (r.crop) { also.push("crop " + r.crop); }
      if (r.yes_no) { also.push("a " + r.yes_no); }
      r.flags.forEach(function (f) { also.push("the sentence " + f); });
      if (also.length) { fact(list, "Also read", also.join("; ") + "."); }
    }

    var steps = el("ol", null, "steps");
    x.steps.forEach(function (s) { steps.appendChild(el("li", s)); });
    fact(list, "Steps", steps);

    fact(list, "Result", resultWords(x));
    if (x.source) {
      fact(list, "Answer taken from", x.source.kind === "none"
        ? "Nothing: " + x.source.how + "."
        : x.source.name + ": " + x.source.how + ". Time on the card: " + x.source.time + ".");
    }
    var kept = [];
    if (x.memory.district) { kept.push("district " + x.memory.district); }
    if (x.memory.crop) { kept.push("crop " + x.memory.crop); }
    if (x.memory.last_service) { kept.push("last service " + x.memory.last_service); }
    fact(list, "Remembered now", kept.length ? kept.join(", ") + "." : "Nothing yet.");
    fact(list, "Language model", x.model === "none"
      ? "None. The words of the reply are fixed text, or numbers read from the source named above."
      : x.model);
  }

  function historyLine(x) {
    var how = x.input.indexOf("mic") === 0
      ? "microphone" + (typeof x.confidence === "number" ? " " + x.confidence.toFixed(2) : "")
      : x.input.indexOf("silence") === 0 ? "silence" : x.input;
    if (x.input.indexOf("simulated") >= 0) { how += " (stand-in)"; }
    return how + ": " + x.outcome;
  }

  function paintJudge() {
    $("judge").hidden = !app.judge;
    $("judge-toggle").setAttribute("aria-pressed", String(app.judge));
    document.body.classList.toggle("judging", app.judge);
    if (!app.judge) { return; }

    var x = app.turns[app.shown];
    var blank = !x || (x.input === "start" && app.shown === app.turns.length - 1);
    $("judge-empty").hidden = !blank;
    $("judge-turn").hidden = blank;
    if (!blank) { renderTurn(x); }

    var history = $("judge-history");
    history.textContent = "";
    app.turns.forEach(function (turnExplained, i) {
      var item = el("li");
      var go = el("button", historyLine(turnExplained), "history-go");
      go.type = "button";
      if (i === app.shown) { go.setAttribute("aria-current", "true"); }
      go.addEventListener("click", function () { app.shown = i; paintJudge(); });
      item.appendChild(go);
      history.appendChild(item);
    });
  }

  function paintTries() {
    var list = $("judge-try");
    list.textContent = "";
    app.tries.forEach(function (item) {
      var row = el("li");
      var go = el("button", item[app.lang], "try-go");
      go.type = "button";
      go.addEventListener("click", function () { $("heard").value = item[app.lang]; sendText(item[app.lang], true); });
      row.appendChild(go);
      row.appendChild(el("span", item.shows + ".", "try-shows"));
      list.appendChild(row);
    });
  }

  function setJudge(on) {
    app.judge = on;
    store("krishi-voice-judge", on ? "1" : "0");
    paintJudge();
    if (on) { reveal($("judge")); }
  }

  // ---------------------------------------------------------------- wiring
  $("mic").addEventListener("click", listen);
  $("ask").addEventListener("submit", function (event) {
    event.preventDefault();
    var text = $("heard").value.trim();
    if (!text) { return; }
    sendText(text, false);
  });
  $("heard").addEventListener("keydown", function (event) {
    if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); $("ask").requestSubmit(); }
  });
  $("replay").addEventListener("click", function () { if (app.last) { speak(app.last.say); } });
  $("restart").addEventListener("click", function () {
    stopListening();
    hush();
    $("heard").value = "";
    turn({ kind: "start" });
  });
  $("judge-toggle").addEventListener("click", function () { setJudge(!app.judge); });
  $("judge-silence").addEventListener("click", function () {
    stopListening();
    turn({ kind: "silence", simulated: true });
  });
  function setLang(lang) {
    if (!SPEECH[lang]) { return; }
    app.lang = lang;
    store("krishi-voice-lang", lang);
    stopListening();
    hush();                                              // the voice of the old language stops
    if (app.notice === "no_own_voice") { notice(null); }
    paintLabels();
    if (app.notice) { notice(app.notice); }
    if (app.last) { show(app.last); }
  }
  langButtons().forEach(function (b) { b.addEventListener("click", function () { setLang(b.dataset.lang); }); });
  if (synth && typeof synth.addEventListener === "function") {
    synth.addEventListener("voiceschanged", function () { /* voices are read again at each speak() */ });
  }

  paintLabels();
  paintJudge();
  fetch("/api/ui").then(function (r) { return r.json(); }).then(function (data) {
    app.ui = data.ui;
    (data.languages || []).forEach(function (l) { SPEECH[l.code] = l.speech; });
    app.services = data.services || [];
    app.tries = data.try || [];
    paintLabels();
    turn({ kind: "start" });
  }).catch(function () {
    $("message").textContent = "ಈಗ ಆ್ಯಪ್ ಸಿಗುತ್ತಿಲ್ಲ. / अभी ऐप से संपर्क नहीं हो पा रहा है। / இப்போது ஆப்பை அணுக " +
      "முடியவில்லை. / I cannot reach the app right now.";
  });
})();
