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
  var PAUSE_MS = 2500;                        // once something is heard: this long with nothing new, and the farmer has finished
  var MAX_LISTEN_MS = 20000;                  // one sentence is never listened to for longer than this
  var SPEAKING_MS = 12000;                    // speech has begun, but the browser has written nothing yet: wait this long
  // The same wait when the app has asked for a short reply (yes or no, a district, a crop). In the voice test
  // of 5 December 2026 Chrome heard a short word begin and then wrote nothing, three times in 51. Each time the
  // page sat silent for 12 seconds. A short reply is over long before that.
  var REPLY_SPEAKING_MS = 5000;
  var $ = function (id) { return document.getElementById(id); };
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var synth = window.speechSynthesis || null;

  // The tag the browser's speech tools use for each language. The server sends the same list.
  // Marathi is not offered on the page (the hackathon page, 12 December 2026): a question in Marathi is answered in
  // Hindi, which is written in the same letters. The server still knows Marathi.
  var SPEECH = { kn: "kn-IN", hi: "hi-IN", ta: "ta-IN", te: "te-IN", ml: "ml-IN", en: "en-IN" };
  var OFFERED = function (code) { return code === "mr" ? "hi" : code; };

  var app = { lang: "kn", session: null, ui: null, services: [], tries: [], last: null, recog: null, timer: null,
              cap: null, done: null, sent: false, busy: false, micState: "idle", notice: null, judge: false, turns: [], shown: -1,
              boxAtSend: "", lastWho: null };

  // The voice service router: one voice engine, many customers. Krishi Voice is the first, with its own
  // conversation at /api/turn. Every other customer is a config, served by /api/route: the demo customers of
  // customers/, and "custom", the one filled in on the setup page. That one is kept in this browser (the only thing
  // the page keeps in a tab) and sent with each turn. ?customer=<id> in the address chooses one.
  var CUSTOM_KEY = "voice-router-customer";
  var customerAsked = /[?&]customer=([a-z0-9_-]+)/.exec(window.location.search);
  // The hackathon page shows Krishi Voice alone: the other customers, the setup page and the tester links are
  // hidden. ?tools=1 brings them back.
  app.tools = /[?&]tools=1(?=&|$)/.test(window.location.search);
  document.body.classList.toggle("tools", app.tools);
  app.customerId = customerAsked && app.tools ? customerAsked[1] : "krishi";
  app.customer = null;                         // the customer's summary, or null for Krishi Voice
  app.customers = [];
  app.keep = null;                             // the router's conversation state, as its last reply gave it
  app.krishi = { services: [], tries: [] };
  // Is the app waiting for a reply to its own question? A said-back question, a question, or an answer that ends
  // with one ("Shall I book a field visit?").
  function awaiting(reply) {
    return !!(reply && (reply.state === "CONFIRM" || reply.state === "ASK" || reply.waits));
  }

  // Opened in a browser tab, the page keeps nothing on the device: no storage, no cookie, no copy of itself.
  // Only when it has been put on a phone's home screen as an app does it remember one thing, the language.
  var installed = !!(window.matchMedia && window.matchMedia("(display-mode: standalone)").matches);
  function stored(key) { try { return installed ? localStorage.getItem(key) : null; } catch (e) { return null; } }
  function store(key, value) { try { if (installed) { localStorage.setItem(key, value); } } catch (e) { /* no storage */ } }

  // The language: ?lang= in the address, else the one chosen last time, else the browser's own
  // language if it is Hindi, Tamil or Kannada, else Kannada. A browser set to English gets Kannada
  // too: English is chosen with its button at the top, or with ?lang=en.
  function firstLanguage() {
    var inAddress = /[?&]lang=([a-z]{2})/.exec(window.location.search);
    if (inAddress && SPEECH[OFFERED(inAddress[1])]) { store("krishi-voice-lang", OFFERED(inAddress[1])); return OFFERED(inAddress[1]); }
    var last = stored("krishi-voice-lang");
    if (last && SPEECH[last]) { return last; }
    var own = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""]);
    for (var i = 0; i < own.length; i++) {
      var code = String(own[i]).slice(0, 2).toLowerCase();
      if (code === "hi" || code === "ta" || code === "kn" || code === "te" || code === "ml" || code === "mr") { return OFFERED(code); }
    }
    return "kn";
  }
  app.lang = firstLanguage();
  var asked = /[?&]judge=([01])/.exec(window.location.search);
  // The farmer's page opens clean. The judge panel shows only when asked for (the button at the foot, or
  // ?judge=1) and is not kept on for the next visit: the page at /analysis is the place to read what happened.
  app.judge = !!asked && asked[1] === "1";
  // The phone page, the default (the server's KRISHI_MIC, see App in server.py): no microphone buttons. The
  // farmer speaks through Wispr Flow's keyboard (or its app on a computer), which types into the box; a globe key
  // in the box points to it. ?mic=flow brings back the big round Wispr Flow button with the browser's own speech
  // recognition as a small mic inside the box, to compare the two; ?mic=both puts the browser's listening
  // behind the round button (the older layout); ?mic=keyboard asks for the phone page.
  var micAsked = /[?&]mic=(flow|both|browser|keyboard)(?=&|$)/.exec(window.location.search);
  app.flowFirst = micAsked ? micAsked[1] === "flow" || micAsked[1] === "keyboard" : true;   // until the server says
  app.keyboard = micAsked ? micAsked[1] === "keyboard" : true;
  app.trials = [];                                                  // spoken questions, for the side-by-side panel
  document.body.classList.toggle("flow-first", app.flowFirst);
  document.body.classList.toggle("keyboard", app.keyboard);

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
  function paintLabels() {
    document.documentElement.lang = app.lang;
    $("lang-pick").value = app.lang;
    if (!app.ui) { return; }
    $("title").textContent = app.customer ? pick(app.customer.name) : t("title");
    $("tagline").textContent = app.customer ? pick(app.customer.kind) : t("tagline");
    var own = app.customerId === "custom";
    $("made-up").hidden = !(app.customer && (app.customer.made_up || own));
    $("made-up").textContent = app.customer ? t(own ? "pf_own_config" : "pf_made_up") : "";
    $("judge-lede").textContent = app.customer ? ROUTER_LEDE : KRISHI_LEDE;
    paintCustomers();
    $("box-label").textContent = t("box_label");
    $("heard").placeholder = t("box_placeholder");
    $("lang-pick-label").textContent = t("lang_auto");
    $("lang-pick").title = t("lang_follows");
    $("lang-follows").textContent = t("lang_follows");
    paintHeardBy();
    $("send").textContent = t("send");
    paintReplay();
    $("restart").textContent = t("start_over");
    $("log-link").textContent = t("test_log");
    $("analysis-link").textContent = t("analysis_link");
    $("near-link").textContent = t("near_link");
    $("near-link").href = "/near?lang=" + app.lang;
    $("near-link").hidden = !!app.customer;                 // sellers nearby is Krishi Voice's own
    $("sell-hint").textContent = t("sell_hint");
    paintStall();
    $("card-share").textContent = t("share");
    $("judge-toggle").textContent = t("how_decided");
    $("prototype-note").textContent = t("prototype_note");
    paintMic();
    paintTries();
  }

  // Which key starts Wispr Flow on this device: Fn on a Mac, Ctrl + Win on Windows, Flow's own button on a phone.
  function flowGo() {
    var agent = navigator.userAgent || "", where = navigator.platform || "";
    if (/Android|iPhone|iPad|iPod/i.test(agent) || (where === "MacIntel" && navigator.maxTouchPoints > 1)) {
      return "flow_go_phone";
    }
    return /Mac/i.test(where) ? "flow_go_mac" : /Win/i.test(where) ? "flow_go_win" : "flow_go_any";
  }

  function paintMic() {
    var mic = $("mic"), small = $("browser-mic");
    // Wispr Flow first: the browser's own listening is the small mic in the box. While it listens, the big
    // Wispr Flow button stays as it is and the small one shows that it is listening.
    var byBrowser = app.flowFirst && !!app.byBrowser;
    small.hidden = !(app.flowFirst && Recognition) || app.keyboard;
    small.dataset.state = byBrowser ? app.micState : "idle";
    $("browser-mic-label").textContent = t(byBrowser && app.micState === "listening" ? "browser_mic_on" : "browser_mic");
    small.setAttribute("aria-label", $("browser-mic-label").textContent);
    mic.dataset.state = byBrowser && app.micState === "listening" ? "idle" : app.micState;
    mic.disabled = false;
    // Wispr Flow first, with no Flow key on the server: the Flow app listens and types into the box. The
    // button puts the cursor there; while it is there, the label says which key starts Flow.
    if (app.flowFirst && !flowReady()) {
      var ready = app.micState === "idle" && !byBrowser && document.activeElement === $("heard");
      mic.dataset.ready = ready ? "1" : "0";
      $("mic-label").textContent = t(app.micState === "thinking" ? "mic_thinking" : ready ? flowGo() : "mic_flow");
      mic.dataset.state = app.micState === "thinking" ? "thinking" : "idle";
      mic.setAttribute("aria-label", t("mic_flow"));
      return;
    }
    mic.dataset.ready = "0";
    if (!Recognition && !flowReady()) {
      mic.disabled = true;
      $("mic-label").textContent = t("mic_idle");
      notice("mic_missing");
      return;
    }
    $("mic-label").textContent = t(app.micState === "listening" && !byBrowser ? "mic_listening"
      : app.micState === "thinking" ? "mic_thinking" : "mic_idle");
    mic.setAttribute("aria-label", $("mic-label").textContent);
  }

  function setMic(state) { app.micState = state; paintMic(); }

  // Who wrote the last question down: Wispr Flow (its API, or the Flow app typing into the box), the
  // browser's own speech recognition, or the farmer's own typing.
  function paintHeardBy() {
    var line = $("heard-by");
    line.hidden = !app.lastWho;
    line.textContent = app.lastWho ? t("heard_" + app.lastWho) : "";
    line.dataset.who = app.lastWho || "";
    var byFlow = app.lastWho === "dictation" || app.lastWho === "flow_api";
    line.classList.toggle("flow-mark", byFlow);                     // the Wispr Flow mark where Flow wrote the words
    $("card-heard").classList.toggle("flow-mark", byFlow);
    // Under the round button: what listens. Wispr Flow's API when the server holds a Flow key; Wispr Flow only
    // (its app, typing into the box) on the demo page; else the browser's own speech recognition, said
    // plainly so the two are never confused.
    var ears = app.flowEars ? "wispr_on" : app.flowFirst ? (Recognition ? "wispr_big" : "wispr_only") : "wispr_off";
    $("ears").textContent = t(ears);
    $("ears").dataset.on = ears === "wispr_off" ? "0" : "1";
    $("ears").classList.toggle("flow-mark", ears !== "wispr_off");
    // Above the box: how to dictate with the Wispr Flow app, or, once a voice keyboard has, that it did. The page
    // cannot tell Wispr Flow from another voice keyboard, and says so.
    var dictated = app.lastWho === "dictation" && !app.flowEars;
    $("flow-chip").dataset.used = dictated ? "1" : "0";
    // The way to speak, said the same on every device: press the globe key (Fn on a Mac, the globe on a phone's
    // keyboard), and Wispr Flow writes the question into the box.
    $("flow-hint").textContent = t(app.flowEars ? "flow_ears" : dictated ? "wispr_in_use" : "flow_globe");
  }

  function notice(key) {
    var box = $("notice");
    app.notice = key || null;
    box.hidden = !key;
    box.textContent = key ? t(key).replace("{why}", app.customBad || "") : "";
  }

  // ---------------------------------------------------------------- who is answering
  // A line of a config: text in each language, or one text for all of them (as the setup page writes it).
  function asLine(value) {
    if (typeof value === "string") { return { kn: value, hi: value, ta: value, te: value, ml: value, mr: value, en: value }; }
    var line = {}, first = value && (value.en || value.kn || value.hi || value.ta || value.te || value.ml || value.mr) || "";
    ["kn", "hi", "ta", "te", "ml", "mr", "en"].forEach(function (l) { line[l] = (value && value[l]) || first; });
    return line;
  }
  function customConfig() {
    try { var raw = localStorage.getItem(CUSTOM_KEY); return raw ? JSON.parse(raw) : null; } catch (e) { return null; }
  }
  function addressFor(id) {
    var keep = window.location.search.replace(/^\?/, "").split("&").filter(function (part) {
      return part && part.indexOf("customer=") !== 0;
    });
    if (id !== "krishi") { keep.push("customer=" + id); }
    return window.location.pathname + (keep.length ? "?" + keep.join("&") : "") + window.location.hash;
  }
  function paintCustomers() {
    var row = $("customers"), list = $("customer-list");
    row.hidden = !app.customers.length;
    if (row.hidden || !app.ui) { return; }
    $("customers-label").textContent = t("pf_engine");
    $("setup-link").textContent = t("pf_setup");
    list.textContent = "";
    var all = app.customers.slice(), own = customConfig();
    if (own && own.name) { all.push({ id: "custom", name: asLine(own.name), made_up: false }); }
    all.forEach(function (c) {
      var b = el("button", pick(c.name), "customer" + (c.id === "krishi" ? " first" : ""));
      b.type = "button";
      b.dataset.customer = c.id;
      b.setAttribute("aria-pressed", String(c.id === app.customerId));
      if (c.kind) { b.title = pick(c.kind); }
      b.addEventListener("click", function () { if (c.id !== app.customerId) { useCustomer(c.id, true); } });
      list.appendChild(b);
    });
  }
  // Choose who answers. greet: start the conversation over with that customer's greeting.
  function useCustomer(id, greet) {
    var ready;
    if (id === "custom") {
      var config = customConfig();
      ready = !config ? Promise.resolve(null).then(function () { notice("pf_no_custom"); return null; })
        : fetch("/api/customer/check", { method: "POST", headers: { "Content-Type": "application/json" },
                                         body: JSON.stringify({ config: config }) })
          .then(function (r) { return r.json(); })
          .then(function (out) {
            if (!out.ok) { app.customBad = out.error; notice("pf_custom_bad"); return null; }
            app.config = config;
            return out.summary;
          });
    } else {
      ready = Promise.resolve(app.customers.filter(function (c) { return c.id === id && id !== "krishi"; })[0] || null);
    }
    return ready.catch(function () { return null; }).then(function (summary) {
      app.customerId = summary ? id : "krishi";
      app.customer = summary;
      app.keep = null;
      if (app.customerId !== "custom") { app.config = null; }
      app.services = summary ? summary.services : app.krishi.services;
      app.tries = summary ? summary.try : app.krishi.tries;
      // A customer set up in one language is answered in it, whatever the page was showing.
      if (summary && summary.language && SPEECH[summary.language]) { app.lang = summary.language; }
      document.body.dataset.customer = app.customerId;
      try { window.history.replaceState(null, "", addressFor(app.customerId)); } catch (e) { /* not allowed here */ }
      paintLabels();
      if (greet) {
        stopListening();
        hush();
        app.last = null;
        app.turns = [];
        app.shown = -1;
        app.trials = [];
        paintCompare();
        paintJudge();
        $("heard").value = "";
        $("card").hidden = true;
        turn({ kind: "start" });
      }
    });
  }

  // ---------------------------------------------------------------- talking to the server
  // Wispr Flow's phone keyboard stops recording when other sound plays (Wispr's help: "Calls and other audio
  // interruptions stop recording"). So after a question that came through a voice keyboard the page does not read
  // the reply aloud by itself: the Play button does, when the farmer wants it. ?read=always reads every reply.
  var READ_ALWAYS = /[?&]read=always(?=&|$)/.test(window.location.search);
  // The speaker: Play (Play the answer when it has not been read yet), and Stop while it reads.
  function paintReplay() {
    var button = $("replay"), on = document.body.classList.contains("speaking");
    $("replay-label").textContent = t(on ? "stop_reading" : app.unread ? "play_answer" : "play_again");
    button.classList.toggle("unread", !on && !!app.unread);
    button.classList.toggle("stop", on);
  }

  function turn(body) {
    if (app.busy) { return; }
    if (body.kind === "utterance" && videoCommand(body.text)) { return; }   // "stop", "next video": the page's own
    // Nothing said after "Do you have another question?": the answer stays on the screen, and nothing is read.
    if (body.kind === "silence" && app.last && app.last.more) { setMic("idle"); return; }
    app.busy = true;
    clearTimeout(app.flowWait);
    // For the side-by-side panel: was this a new spoken question, and who wrote it down?
    var spoken = body.kind === "utterance" && body.source === "mic" && !body.simulated;
    var how = spoken ? (body.heard_by === "flow_api" || body.heard_by === "dictation" ? "flow" : "browser") : null;
    var replying = awaiting(app.last);
    app.boxAtSend = $("heard").value;                    // see show(): has the farmer typed on since?
    if (body.kind === "utterance") {
      app.dictationMode = body.heard_by === "dictation";
      followLanguage(body.text);                         // answer in the language the farmer used
      app.lastWho = body.heard_by === "flow_api" ? "flow_api" : body.heard_by === "dictation" ? "dictation"
        : body.simulated ? null : body.source === "mic" ? "browser" : "typed";
      paintHeardBy();
    }
    setMic("thinking");
    body.session_id = app.session;
    if (app.judge && $("judge-down").checked) { body.forecast_down = true; }
    if (app.judge && $("judge-alone").checked) { body.alone = true; }   // hand nothing on from earlier turns
    // The place goes only with a reply to a seller's offer, which is the one time the app has asked for it.
    var ready = app.wantsPlace && app.placeWait && body.kind !== "start" ? app.placeWait : Promise.resolve();
    ready.then(function () {
      if (app.wantsPlace && app.place && body.kind !== "start") { body.place = app.place; }
      var url = "/api/turn";
      if (app.customer) {                                // the voice service router: the same page, another config
        url = "/api/route";
        body.customer = app.customerId;
        if (app.keep) { body.keep = app.keep; }
        if (app.customerId === "custom") { body.config = app.config; }
      }
      return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" },
                          body: JSON.stringify(body) });
    })
      .then(function (r) { if (!r.ok) { throw new Error("status " + r.status); } return r.json(); })
      .then(function (reply) {
        app.session = reply.session_id;
        app.last = reply;
        if (app.customer) { app.keep = reply.keep || null; }
        noteTrial(body, reply, how, replying);
        app.wantsPlace = !!reply.wants_place;
        if (reply.card && reply.card.share) { watchStall(); }      // a listing was made: watch for buyers
        if (reply.ask_answered) {                                  // this turn's own words said it: not read twice
          app.stallSaid = app.stallSaid || {};
          app.stallSaid[reply.ask_answered.code + ":" + reply.ask_answered.state] = true;
          askStall();
        }
        if (app.wantsPlace) { askPlace(); } else { app.place = app.placeWait = null; }
        if (reply.explain) { app.turns.push(reply.explain); app.shown = app.turns.length - 1; }
        if (app.notice === "server_down") { notice(null); }
        // The answer that follows a video keeps that video on the page, so the farmer can play it again.
        if (body.kind === "after_video" && !reply.videos) { reply.videos = app.shownVideos; }
        app.shownVideos = reply.videos || null;
        app.afterVideo = body.kind === "after_video" ? null : reply.after_video || null;
        show(reply);
        paintJudge();
        if (body.kind !== "start") {
          if (app.judge && $("judge-quiet").checked) { hush(); }
          else if (body.kind !== "after_video" && toTheVideo(reply)) {
            // Straight to the answer: the video starts at the part that answers the question, and nothing is
            // read out first. The reply's words stay on the screen, and the replay button still reads them.
            hush(); app.unread = false; paintReplay(); startAnswer();
          }
          else if (body.heard_by === "dictation" && !READ_ALWAYS) { hush(); app.unread = true; paintReplay(); }
          else {
            app.unread = false;
            paintReplay();
            speak(reply.say, replyExpected(reply, body) ? function () { listenForReply(reply); } : null);
          }
          reveal($("talk"));
        }
        if (body.heard_by === "dictation") {             // a voice keyboard is in use: keep the cursor where it types
          $("heard").focus();
          selectBox();
        }
      })
      .catch(function () { notice("server_down"); })
      .then(function () { app.busy = false; setMic("idle"); });
  }

  // ---------------------------------------------------------------- Wispr Flow and the browser, side by side
  // Each spoken question is kept with who wrote it down (Wispr Flow, or the browser's own speech recognition),
  // the words, and how far the app got with it: said back in full, had to ask for more, or not understood. A
  // later "no" to the said-back question marks it as misheard. Once both have been used, the panel under the
  // box shows them side by side. It is in English, like "How it decided": it is for the jury and testers.
  var RESULTS = { understood: "Understood the first time", misheard: "Said back, but the farmer said no",
                  asked: "The app had to ask for more", missed: "Not understood" };
  function noteTrial(body, reply, how, replying) {
    var open = app.trials.length ? app.trials[app.trials.length - 1] : null;
    var outcome = reply.explain ? reply.explain.outcome : "";
    if (open && open.waiting && replying) {              // the farmer's answer to the app's check
      open.waiting = false;
      if (outcome === "said no") { open.result = "misheard"; }
    }
    if (how && !replying) {
      var said = reply.message && reply.message.en ? reply.message.en : "";
      app.trials.push({ how: how, words: body.text, waiting: reply.state === "CONFIRM",
                        said: said.replace(/\s*Is that right\?.*$/, ""),
                        result: reply.state === "CONFIRM" ? "understood" : reply.state === "ASK" ? "asked" : "missed" });
    }
    paintCompare();
  }

  function paintCompare() {
    var box = $("compare");
    var flow = app.trials.filter(function (x) { return x.how === "flow"; });
    var browser = app.trials.filter(function (x) { return x.how === "browser"; });
    box.hidden = !(flow.length && browser.length);
    if (box.hidden) { box.textContent = ""; return; }
    box.textContent = "";
    box.appendChild(el("h2", "Wispr Flow and the browser mic, side by side"));
    var tally = el("ul", null, "tally");
    [[flow, "flow", "Wispr Flow"], [browser, "browser", "Browser mic"]].forEach(function (row) {
      var first = row[0].filter(function (x) { return x.result === "understood"; }).length;
      var li = el("li");
      li.appendChild(el("span", row[2], "who who-" + row[1]));
      li.appendChild(document.createTextNode(" " + first + " of " + row[0].length + " spoken question" +
        (row[0].length === 1 ? "" : "s") + " understood the first time"));
      tally.appendChild(li);
    });
    box.appendChild(tally);
    var list = el("ol", null, "tries");
    app.trials.forEach(function (x) {
      var li = el("li");
      li.appendChild(el("span", x.how === "flow" ? "Wispr Flow" : "Browser mic", "who who-" + x.how));
      li.appendChild(document.createTextNode(" wrote: "));
      li.appendChild(el("span", "\u201c" + x.words + "\u201d", "words"));
      li.appendChild(el("br"));
      li.appendChild(document.createTextNode("The app: " + (x.said || "-") + " "));
      li.appendChild(el("span", RESULTS[x.result], "result"));
      list.appendChild(li);
    });
    box.appendChild(list);
    box.appendChild(el("p", "Wispr Flow types into the box with the Wispr Flow app (the big button); the browser " +
      "mic is Chrome's own speech recognition (the small mic in the box). Same page, same rules: only the " +
      "ears differ.", "why"));
  }

  // Where the phone is, asked for only after the app has said a seller's offer back ("Shall I show this to
  // buyers nearby, with the place where you are now?"). The turn that carries the yes waits for it.
  function askPlace() {
    app.place = null;
    if (!navigator.geolocation) { app.placeWait = null; return; }
    app.placeWait = new Promise(function (done) {
      navigator.geolocation.getCurrentPosition(function (found) {
        app.place = { lat: found.coords.latitude, lon: found.coords.longitude, accuracy: found.coords.accuracy };
        done();
      }, function () { done(); }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 });
    });
  }

  // The seller's side of a pickup. While this conversation holds a listing, the page asks the server who has
  // asked for it. A request is read aloud once, with how much the buyer wants, and waits for the seller's yes
  // or no, said or tapped. The four-digit code is shown and read only after the yes. Nothing else is known
  // about the buyer. What became of a request is read aloud once too.
  var STALL_MS = 8000;
  function paintStall() {
    var asks = app.stallAsks || [];
    var list = $("stall-asks-list");
    list.textContent = "";
    $("stall-asks").hidden = !asks.length;
    $("stall-asks-title").textContent = t("stall_asks");
    asks.forEach(function (ask) {
      var li = el("li");
      var waiting = ask.state === "asked" && !ask.outcome;
      var agreed = ask.state === "agreed";
      var code = el("span", agreed ? ask.code : "?");
      code.className = "code";
      li.appendChild(code);
      var what = el("span", pick(ask.say) + (agreed && ask.wants && !ask.outcome ? " " + pick(ask.wants) + "." : "")
                    + (ask.away && !ask.outcome && ask.state !== "declined" ? " " + pick(ask.away) + "." : ""));
      what.className = "what";
      li.appendChild(what);
      if (waiting) {                                       // the same answer as saying yes or no
        li.className = "waiting";
        var answer = el("span");
        answer.className = "answer";
        ["yes", "no"].forEach(function (word) {
          var b = el("button", pick(word === "yes" ? app.stallYes : app.stallNo));
          b.type = "button";
          b.className = word;
          b.addEventListener("click", function () {
            stopListening();
            turn({ kind: "button", choice: "ask:" + word + ":" + ask.code });
          });
          answer.appendChild(b);
        });
        li.appendChild(answer);
      }
      if (ask.outcome || ask.state === "declined") { li.className = "settled"; }
      list.appendChild(li);
    });
  }
  function askStall() {
    if (!app.session) { return; }
    fetch("/api/stall", { method: "POST", headers: { "Content-Type": "application/json" },
                          body: JSON.stringify({ session_id: app.session }) })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (!data) { return; }
        app.stallAsks = data.listings ? data.asks || [] : [];
        app.stallYes = data.yes;
        app.stallNo = data.no;
        paintStall();
        if (!data.listings) { clearInterval(app.stallTimer); app.stallTimer = null; return; }
        var quiet = app.judge && $("judge-quiet").checked;
        var free = !app.busy && !app.recog && !app.rec && app.micState === "idle"
          && !document.body.classList.contains("speaking");
        var mark = function (ask) { return ask.code + ":" + (ask.outcome || ask.state || "asked"); };
        var fresh = app.stallAsks.filter(function (ask) {
          return !app.stallSaid[mark(ask)] && (ask.outcome || ask.state !== "declined");   // a no is the seller's own
        });
        if (fresh.length && free) {
          app.stallSaid[mark(fresh[0])] = true;
          if (!quiet) { speak(fresh[0].say); }
        }
      })
      .catch(function () { /* the next round asks again */ });
  }
  function watchStall() {
    app.stallSaid = app.stallSaid || {};
    if (app.stallTimer) { return; }
    app.stallTimer = setInterval(askStall, STALL_MS);
    askStall();
  }

  // Send the listing to a group of buyers: the phone's own share sheet, or the clipboard where there is none.
  function shareListing() {
    var card = app.last && app.last.card;
    if (!card || !card.share) { return; }
    var words = pick(card.share);
    var copied = function () { $("card-share").textContent = t("share_copied"); };
    if (navigator.share) { navigator.share({ text: words }).catch(function () { /* closed without sending */ }); }
    else if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(words).then(copied, function () {}); }
  }

  // Bring the reply into view, unless all of it is already on screen (as it is on a wide screen).
  function reveal(node) {
    var box = node.getBoundingClientRect();
    var height = window.innerHeight || document.documentElement.clientHeight;
    if (box.top < 0 || box.bottom > height) { node.scrollIntoView({ block: "start", behavior: "auto" }); }
  }

  // Send a sentence that was typed, dictated, or tapped in the judge-mode list.
  // Words a voice keyboard put in the box are spoken words: they go as the microphone's do, so the app says
  // the question back before it answers.
  function sendText(text, fromList) {
    var body = { kind: "utterance", source: "typed", text: text };
    var as = app.judge ? sendAs() : "typed";
    if (app.dictated && !fromList) { body.source = "mic"; body.confidence = null; body.heard_by = "dictation"; }
    app.dictated = false;
    clearTimeout(app.dictTimer);
    if (as !== "typed") {                              // a stand-in for the microphone
      body.source = "mic";
      body.simulated = true;
      body.confidence = as === "none" ? null : parseFloat(as);
    }
    if (fromList) { body.new_question = true; }
    stopListening();
    turn(body);
  }

  // ---------------------------------------------------------------- the box and the next question
  // After a turn the box holds the last question. While the cursor is in the box those words are kept
  // selected, the way a browser's address bar does it, so the next question replaces them whether it is
  // typed, pasted or dictated with a voice keyboard. Before this, the new words were added to the old
  // ones and the two questions were read as one. A second tap or click puts the cursor in the words.
  function selectBox() {
    var box = $("heard");
    if (!box.value || document.activeElement !== box) { return; }
    box.select();
    try { box.setSelectionRange(0, box.value.length); } catch (e) { /* select() was enough */ }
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

  // ---------------------------------------------------------------- farm videos on Instagram
  // The posts come from the server (data/videos.json, hand-picked by the owner). Each is drawn with Instagram's
  // own embed markup and its script, so the video plays in Instagram's player with the creator's name and link.
  // Until the script has run (or if it cannot load) the farmer sees a plain link to the post.
  var INSTAGRAM_EMBED = "https://www.instagram.com/embed.js";
  function instagramEmbeds() {
    if (window.instgrm && window.instgrm.Embeds) { window.instgrm.Embeds.process(); return; }
    if (app.embedLoading) { return; }
    app.embedLoading = true;
    var script = document.createElement("script");
    script.async = true;
    script.src = INSTAGRAM_EMBED;
    script.onload = function () { if (window.instgrm && window.instgrm.Embeds) { window.instgrm.Embeds.process(); } };
    script.onerror = function () { app.embedLoading = false; };   // the plain links stay; the next reply tries again
    document.body.appendChild(script);
  }
  function paintVideos(videos) {
    videos = videos || [];
    $("videos").hidden = !videos.length;
    $("videos-title").textContent = videos.length ? t("videos_title") : "";
    var key = videos.map(function (v) { return v.link; }).join(" ");
    if (key === app.videoKey) { newAnswer(videos); paintVideoNotes(); return; }  // keep the players, redo the notes
    app.videoKey = key;
    stopVoiceover();
    var list = $("video-list");
    list.textContent = "";
    videos.forEach(function (v) {
      var item = el("div", null, "video");
      item.tabIndex = -1;                                  // the page takes the focus back here after a tap on the video
      item.dataset.kind = v.kind || "instagram";
      var tag = el("p", t(v.source === "found" ? "videos_found_tag" : v.source === "farmer" ? "videos_farmer"
                         : "videos_official"), "video-source");
      tag.dataset.source = v.source;
      item.appendChild(tag);
      // The owner's translation of what is said, read along with the video, one line at a time. It sits above the
      // video, so it is in sight on a phone.
      var play = el("button", null, "video-listen");
      play.type = "button";
      play.voiceover = v.voiceover || null;
      play.parts = v.play && v.play.length ? v.play : null;   // only these parts of the video answer the question
      play.kind = item.dataset.kind;
      var line = el("p", null, "video-line");
      line.setAttribute("aria-live", "polite");
      item.appendChild(play);
      item.appendChild(el("p", null, "video-listen-how"));
      item.appendChild(line);
      var words = (v.title ? pick(v.title) + ". " : "") + (v.by ? v.by + ". " : "");
      if (v.kind === "youtube") {
        play.voiceOn = true;
        play.said = -2;
        play.addEventListener("click", function () { toggleVoice(play, line); });
        youtubePlayer(item, v, play, line);
        var cc = el("p", null, "video-captions");
        cc.hidden = true;
        item.appendChild(cc);
        var open = el("a", words + t("videos_open_youtube"), "video-open");
        open.href = v.link;
        open.target = "_blank";
        open.rel = "noopener";
        item.appendChild(open);
      } else {
        var quote = el("blockquote", null, "instagram-media");
        quote.setAttribute("data-instgrm-permalink", v.link + "?utm_source=ig_embed&utm_campaign=loading");
        quote.setAttribute("data-instgrm-version", "14");
        var a = el("a", (v.title ? pick(v.title) + ". " : "") + t("videos_open") + (v.by ? " (" + v.by + ")" : ""),
                   "video-open");
        a.href = v.link;
        a.target = "_blank";
        a.rel = "noopener";
        quote.appendChild(a);
        play.addEventListener("click", function () { toggleVoiceover(play, line); });
        item.appendChild(quote);
        app.hasInstagram = true;
      }
      // A video in another language than the page's: the owner's summary of it, in the page's language.
      var note = el("p", null, "video-said");
      note.dataset.spoken = v.spoken || "";
      note.summary = v.summary || null;
      item.appendChild(note);
      list.appendChild(item);
    });
    paintVideoNotes();
    if (videos.some(function (v) { return v.kind !== "youtube"; })) { instagramEmbeds(); }
  }

  /* Videos on YouTube: the translated voice follows the video itself.

     YouTube's player tells the page when the video plays, pauses or ends, and where it is. While it plays, the page
     looks four times a second at the time in the video and reads the line that starts there, in the farmer's
     language, so the voice stays with the video through a pause, a jump forward or back, or a replay. While the
     translated voice is on, the video plays muted from start to end, so the farmer hears only the voice in their
     own language. The sound comes back when the voice is turned off or the video ends. Muting also keeps an iPhone
     from pausing the video when the page speaks.

     The voice and the video stay in step without stops. Before the first play with the voice on, the video is held
     at its start, muted, until the first BUFFER_AHEAD seconds have loaded, or YouTube stops loading a held video
     with at least BUFFER_LEAST seconds in hand, or BUFFER_WAIT_MS has passed, with a
     note saying the video is getting ready; then it starts from the beginning, or from the start of the
     answer when the owner has marked the parts that answer the question (see keepToParts). If the video still has to load
     part way through, the voice waits with it and goes on when the video does. Each line is read at a speed that
     fits before the next line is due; the page measures how fast this phone's voice really reads and uses that. */
  var BUFFER_AHEAD = 25;                                 // seconds of video loaded before the voice and video start
  var BUFFER_LEAST = 10;                                 // seconds: enough to start when YouTube will load no more
  var BUFFER_WAIT_MS = 8000;                             // on a slow connection, start anyway after this long
  // A translated line is shorter than the farmer's own words, so after it the muted video ran on in silence until
  // the next line. The owner asked for fewer pauses (12 Dec): when the next line is more than GAP_SKIP seconds away,
  // the video moves on to just before it, so one line follows the other.
  var GAP_SKIP = 2.5;
  var GAP_LEAD = 0.6;
  var YOUTUBE_API = "https://www.youtube.com/iframe_api";
  function youtubeReady(go) {
    if (window.YT && window.YT.Player) { go(); return; }
    app.youtubeWait = app.youtubeWait || [];
    app.youtubeWait.push(go);
    if (app.youtubeLoading) { return; }
    app.youtubeLoading = true;
    var before = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = function () {
      if (before) { before(); }
      app.youtubeWait.splice(0).forEach(function (f) { f(); });
    };
    var script = document.createElement("script");
    script.async = true;
    script.src = YOUTUBE_API;
    script.onerror = function () { app.youtubeLoading = false; };   // the link to the video stays on the page
    document.body.appendChild(script);
  }
  function youtubePlayer(item, v, button, line) {
    var frame = el("div", null, "video-frame");
    var spot = el("div");
    frame.appendChild(spot);
    item.appendChild(frame);
    youtubeReady(function () {
      if (!spot.isConnected) { return; }                 // another reply came first
      button.player = new window.YT.Player(spot, {
        videoId: v.youtube_id, width: "100%", height: "100%",
        // YouTube's own subtitles, in the farmer's language: cc_lang_pref picks a track in that language when the
        // video has one, and captionsTo (below) asks YouTube to translate the video's track when it has not.
        playerVars: { playsinline: 1, rel: 0, modestbranding: 1, cc_load_policy: 1, cc_lang_pref: app.lang,
                      hl: app.lang },
        events: { onReady: function () {
                    button.ready = true;
                    try { button.player.loadModule("captions"); } catch (e) { /* no subtitles */ }
                    if (button.autoStart) { playAnswer(button); }
                  },
                  onApiChange: function () { captionsTo(button); },
                  onStateChange: function (e) {
                    if (e.data === window.YT.PlayerState.PLAYING) { captionsTo(button); }
                    followVideo(button, line, e.data);
                  } }
      });
    });
  }
  /* Subtitles in the farmer's language, for a video found on YouTube (one the owner picked has its own translated
     voice instead). YouTube's player lists the video's subtitle tracks once its subtitles have loaded. A track in
     the farmer's language is used as it is; otherwise the video's own track (the one its maker wrote first, else
     YouTube's automatic one) is shown translated by YouTube into the farmer's language. Nothing is read from the
     subtitles: the page only asks the player to show them. A video with no subtitles at all gets none. */
  function captionsTo(button) {
    var player = button.player;
    if (!player || !player.getOption || voiceLines(button) || button.voiceover && button.voiceover[app.lang]) { return; }
    if (button.captions === app.lang) { return; }
    try {
      var tracks = player.getOption("captions", "tracklist") || [];
      if (!tracks.length) { return; }
      var own = tracks.filter(function (tr) { return String(tr.languageCode || "").indexOf(app.lang) === 0; })[0];
      var made = tracks.filter(function (tr) { return tr.kind !== "asr"; })[0];
      var from = own || made || tracks[0];
      var track = { languageCode: from.languageCode };
      if (from.kind) { track.kind = from.kind; }
      if (!own) { track.translationLanguage = { languageCode: app.lang }; }
      player.setOption("captions", "track", track);
      button.captions = app.lang;
      paintCaptions(button);
    } catch (e) { /* this player cannot show subtitles */ }
  }
  function paintCaptions(button) {
    var cc = button.parentNode && button.parentNode.querySelector(".video-captions");
    if (!cc) { return; }
    cc.hidden = button.captions !== app.lang;
    cc.textContent = cc.hidden ? "" : t("videos_captions").replace("{language}", t("videos_lang_" + app.lang));
  }
  // A reply with a YouTube video goes straight to the answer: the first video starts on its own, at the first
  // part that answers the question. A browser starts a video with sound only after a tap; when it will not, the
  // video starts muted (the translated voice is read either way).
  function toTheVideo(reply) {
    return !!(reply.videos && reply.videos.length && reply.videos[0].kind === "youtube");
  }
  function startAnswer() {
    var b = document.querySelector("#video-list .video-listen");
    if (!b || b.kind !== "youtube") { return; }
    if (b.ready && b.player && b.player.playVideo) { playAnswer(b); } else { b.autoStart = true; }
  }
  function playAnswer(b) {
    b.autoStart = false;
    try {
      if (voiceLines(b)) { quietVideo(b, true); }
      b.player.playVideo();
    } catch (e) { return; }
    setTimeout(function () {
      try {
        var st = b.player.getPlayerState();
        if (st === -1 || st === 5) { quietVideo(b, true); b.player.playVideo(); }   // not started: try it muted
      } catch (e) { /* gone */ }
    }, 1500);
  }
  function quietVideo(button, on) {
    var player = button.player;
    if (!player || button.quiet === on) { return; }
    button.quiet = on;
    try {
      if (on) { player.mute(); } else { player.unMute(); }
    } catch (e) { /* the player is gone */ }
  }
  function voiceLines(button) {
    return button.voiceOn && button.voiceover ? button.voiceover[app.lang] || null : null;
  }
  function followVideo(button, line, state) {
    var YTS = window.YT.PlayerState;
    if (state === YTS.PLAYING && voiceLines(button) && !button.primed) { getReady(button, line); return; }
    if (button.priming) { return; }                     // held at the start while the video loads
    if (state === YTS.PLAYING) { button.partsDone = false; }
    if (state === YTS.BUFFERING) {
      // The video stopped to load more: the voice waits with it, so neither runs ahead of the other.
      if (app.voiceButton === button && synth && synth.speaking) { synth.pause(); button.held = true; button.heldWhile = true; }
      return;
    }
    if (state === YTS.PLAYING && button.held) {
      button.held = false;
      if (synth && synth.paused) { synth.resume(); }
    }
    if (state === YTS.PLAYING) {
      Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-listen"), function (b) {
        if (b !== button && b.player && b.ticker) { try { b.player.pauseVideo(); } catch (e) { /* gone */ } }
      });
      app.voiceButton = button;
      clearInterval(button.ticker);
      button.ticker = setInterval(function () { if (!keepToParts(button, line)) { followLine(button, line); } }, 250);
      if (!keepToParts(button, line)) { followLine(button, line); }
    } else if (state === YTS.PAUSED) {
      // An iPhone pauses a video with sound when the page starts to speak. A pause that comes just as a line
      // starts is that, not the farmer: the video is played again, without its sound.
      if (button.spokeAt && Date.now() - button.spokeAt < 1500 && voiceLines(button) && !button.partsDone) {
        quietVideo(button, true);
        try { button.player.playVideo(); } catch (e) { /* gone */ }
        return;
      }
      clearInterval(button.ticker);
      button.ticker = null;
      if (app.voiceButton === button) { hush(); }
    } else if (state === YTS.ENDED) {
      clearInterval(button.ticker);
      button.ticker = null;
      quietVideo(button, false);
      if (app.voiceButton === button) { app.voiceButton = null; }
      afterVideo();
    }
  }
  /* Only the answer: when the owner has marked the parts of a video that answer the farmer's question, the page
     plays those parts, in order, and jumps over everything between them (a greeting, a request to subscribe).
     After the last part the video stops as if it had ended, and goes back to the start of the first part, so
     the next play gives the answer again. A part ends a quarter of a second early, so its next words are not
     heard. */
  // The same video again, for another question (first fertiliser, then cost): its player stays, and the next play
  // gives the parts that answer the new question, from the first of them.
  function newAnswer(videos) {
    Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-listen"), function (b, i) {
      var v = videos[i] || {};
      var parts = v.play && v.play.length ? v.play : null;
      if (JSON.stringify(parts) === JSON.stringify(b.parts)) { return; }
      b.parts = parts;
      b.partsDone = false;
      b.said = -2;
      if (!b.player || !b.player.seekTo) { return; }
      try {
        if (b.ticker) { clearInterval(b.ticker); b.ticker = null; b.player.pauseVideo(); hush(); }
        b.player.seekTo(parts ? parts[0].from : 0, true);
        b.player.pauseVideo();
      } catch (e) { /* gone */ }
    });
  }
  function partAt(parts, now) {
    for (var i = 0; i < parts.length; i++) { if (now < parts[i].to - 0.25) { return i; } }
    return -1;
  }
  function keepToParts(button, line) {                  // true: the page moved the video, so no line is read now
    var parts = button.parts, player = button.player;
    if (!parts || !player || !player.getCurrentTime || button.priming || button.partsDone) { return false; }
    var now = player.getCurrentTime();
    var i = partAt(parts, now);
    if (i < 0) { partsDone(button, line); return true; }
    if (now < parts[i].from - 0.5) {
      try { player.seekTo(parts[i].from, true); } catch (e) { /* gone */ }
      button.said = -2;
      return true;
    }
    return false;
  }
  function partsDone(button, line) {
    button.partsDone = true;
    clearInterval(button.ticker);
    button.ticker = null;
    if (app.voiceButton === button) { app.voiceButton = null; }   // the last line is read to its end
    try { button.player.pauseVideo(); button.player.seekTo(button.parts[0].from, true); } catch (e) { /* gone */ }
    quietVideo(button, false);
    afterVideo();
  }
  // The sentence that asked for the videos also asked for a price or the weather: once a video has played to
  // the end, and its last translated line has been read, the app answers that question in the same language.
  // The farmer does not ask again.
  function afterVideo(waited) {
    if (!app.afterVideo || app.customer) { return; }
    waited = waited || 0;
    if ((app.busy || (synth && synth.speaking)) && waited < 8000) {
      setTimeout(function () { afterVideo(waited + 300); }, 300);
      return;
    }
    var spoken = app.lastWho === "browser" || app.lastWho === "flow_api";
    app.afterVideo = null;
    turn({ kind: "after_video", spoken: spoken });
  }
  // Hold the video at its start, muted, until enough of it has loaded to play through with the voice.
  function getReady(button, line) {
    var player = button.player;
    button.priming = true;
    quietVideo(button, true);
    try { player.pauseVideo(); } catch (e) { /* gone */ }
    line.hidden = false;
    line.textContent = t("videos_getting_ready");
    var began = Date.now();
    var last = -1, still = 0;                            // YouTube stops loading a paused video after a while
    var start = button.parts ? button.parts[0].from : 0;  // the answer's first part, or the start
    var from = start;
    try {
      var now = player.getCurrentTime();
      from = now < start + 1.5 ? start : now;
      if (button.parts && partAt(button.parts, from) >= 0 && from < button.parts[partAt(button.parts, from)].from) {
        from = button.parts[partAt(button.parts, from)].from;
      }
      if (from > 0.5) { player.seekTo(from, true); player.pauseVideo(); }   // load from where it will start
    } catch (e) { from = start; }
    (function look() {
      if (!button.priming) { return; }
      var loaded = 0, length = 0;
      try { length = player.getDuration() || 0; loaded = (player.getVideoLoadedFraction() || 0) * length; } catch (e) { /* gone */ }
      if (loaded < from) { loaded += from; }            // counted from where the video was moved to
      var want = length ? Math.min(length, from + BUFFER_AHEAD) : from + BUFFER_AHEAD;
      // Loaded enough, or as much as YouTube will load while the video is held (no more for a second and a half,
      // with at least BUFFER_LEAST seconds in hand), or waited long enough: start.
      still = loaded > last + 0.05 ? 0 : still + 250;
      last = Math.max(last, loaded);
      var held = still >= 1500 && loaded >= from + BUFFER_LEAST;
      if (loaded + 0.5 < want && !held && Date.now() - began < BUFFER_WAIT_MS) { setTimeout(look, 250); return; }
      button.priming = false;
      button.primed = true;
      button.said = -2;
      line.hidden = true;
      try { player.seekTo(from, true); player.playVideo(); } catch (e) { /* gone */ }
    })();
  }
  // How fast this phone's voice reads each language, measured from lines it read to the end.
  function readSpeed(lang) { return (app.readSpeed && app.readSpeed[lang]) || READ_PER_SECOND[lang] || 12; }
  function measured(lang, chars, seconds, rate) {
    if (!(seconds > 0.6) || !(chars > 8)) { return; }
    var heard = chars / (seconds * (rate || 1));
    if (heard < 5 || heard > 30) { return; }
    app.readSpeed = app.readSpeed || {};
    app.readSpeed[lang] = app.readSpeed[lang] ? 0.6 * app.readSpeed[lang] + 0.4 * heard : heard;
  }
  function followLine(button, line) {
    var lines = voiceLines(button);
    if (!lines || !button.player || !button.player.getCurrentTime) { quietVideo(button, false); return; }
    var now = button.player.getCurrentTime();
    var at = -1;
    lines.forEach(function (l, i) { if (l.at <= now + 0.2) { at = i; } });
    if (at === button.said) { return; }
    button.said = at;
    quietVideo(button, true);                             // the voice is on: the video stays muted throughout
    if (at < 0) { line.hidden = true; return; }
    var l = lines[at], next = lines[at + 1];
    var room = (next ? next.at : l.at + 12) - now - 0.4;
    if (room < 1.5) { return; }                           // too late for this line: the next one is nearly due
    var lang = app.lang;
    var rate = 1;                                         // the owner's choice (11 Dec): always normal 1x speed
    line.hidden = false;
    line.textContent = l.text;
    quietVideo(button, true);
    var say = {};
    say[lang] = l.text;
    var began = button.spokeAt = Date.now();
    speak(say, function () {
      // Read to the end, not cut short by the next line and not held while the video loaded: a true measure.
      if (button.said === at && !button.heldWhile) { measured(lang, l.text.length, (Date.now() - began) / 1000, rate); }
      button.heldWhile = false;
      if (button.said === at) { skipGap(button, next); }
    }, rate);
  }
  // After a translated line has been read: move the muted video on to just before the next line, so the farmer does
  // not sit through a silent stretch. Not after the last line, not while the video is held or paused by the farmer,
  // and not when the voice is off.
  function skipGap(button, next) {
    var player = button.player;
    if (!next || !voiceLines(button) || button.partsDone || button.priming || app.voiceButton !== button) { return; }
    try {
      if (player.getPlayerState() !== window.YT.PlayerState.PLAYING) { return; }
      var now = player.getCurrentTime();
      if (next.at - now > GAP_SKIP) { player.seekTo(next.at - GAP_LEAD, true); }
    } catch (e) { /* the player is gone */ }
  }
  /* Spoken commands for the videos on the screen, written down by Wispr Flow (its API, its keyboard or its app)
     or by the browser: play, stop, the next video, the translated voice on or off, in any of the page's
     languages or in English. The page does them itself; nothing is sent to the server. */
  function videoButtons() {
    return Array.prototype.filter.call(document.querySelectorAll("#video-list .video-listen"),
                                       function (b) { return b.player && b.player.playVideo; });
  }
  function commandFor(text) {
    var said = String(text || "").toLowerCase().replace(/[.,!?।॥"'“”]/g, " ").replace(/\s+/g, " ").trim();
    if (!said || said.length > 40) { return null; }
    var found = null;
    Object.keys(app.videoCommands || {}).forEach(function (lang) {
      var table = app.videoCommands[lang];
      Object.keys(table).forEach(function (what) {
        if (!found && table[what].some(function (w) { return w.toLowerCase() === said; })) { found = what; }
      });
    });
    return found;
  }
  function videoCommand(text) {
    var buttons = videoButtons();
    if (!buttons.length) { return false; }
    var what = commandFor(text);
    if (!what) { return false; }
    var now = app.voiceButton && buttons.indexOf(app.voiceButton) >= 0 ? app.voiceButton : buttons[0];
    var line = function (b) { return b.parentNode.querySelector(".video-line"); };
    try {
      if (what === "play") { now.player.playVideo(); }
      else if (what === "stop") { now.player.pauseVideo(); hush(); }
      else if (what === "next") {
        var next = buttons[(buttons.indexOf(now) + 1) % buttons.length];
        if (next !== now) { now.player.pauseVideo(); hush(); }
        next.parentNode.scrollIntoView({ block: "start", behavior: "auto" });
        next.player.playVideo();
      } else if ((what === "voice_on") !== !!now.voiceOn) { toggleVoice(now, line(now)); }
    } catch (e) { return false; }
    $("heard").value = "";
    return true;
  }
  function toggleVoice(button, line) {
    button.voiceOn = !button.voiceOn;
    button.said = -2;
    button.classList.toggle("on", button.voiceOn);
    button.textContent = t(button.voiceOn ? "videos_voice_on" : "videos_voice_off");
    if (!button.voiceOn) { hush(); quietVideo(button, false); line.hidden = true; }
    else if (button.ticker) { followLine(button, line); }
  }

  /* The translated lines of a video, read along with it.

     Instagram's player is another site's frame: the page cannot see when it plays, pauses or seeks. What the page
     can see is a tap into that frame, because the page loses focus to it. So the first tap on a video (play)
     starts its lines from 0:00, the next tap (pause) stops them and keeps the place, and the next one (play)
     goes on from there. After each tap the page takes the focus back, so that it sees the next one. The button
     above the video does the same by hand. Each line is read a little faster when it is long for the time it
     has, and a line still being read when the next one is due is cut, so the voice never falls behind. */
  var READ_PER_SECOND = { en: 15, hi: 13, mr: 12, kn: 11, ta: 11, te: 11, ml: 10 };   // characters read in a second at the normal speed
  // On an iPhone, the page's own voice pauses any video that is playing, Instagram's too. Safari's audio session
  // "transient" asks for the opposite: the page's voice plays on top and the video goes on, only quieter. Safari
  // 16.4 and later know it; elsewhere nothing changes. It is set while the lines of a video are read, then put back.
  function overVideo(on) {
    try { if (navigator.audioSession) { navigator.audioSession.type = on ? "transient" : "auto"; } } catch (e) { /* not this browser */ }
  }
  function stopVoiceover() {                            // a new video, a new language: start over
    (app.voiceTimers || []).forEach(clearTimeout);
    app.voiceTimers = [];
    if (app.voiceButton) {
      app.voiceButton.playing = false;
      app.voiceButton.place = 0;
      app.voiceButton.classList.remove("on");
      app.voiceButton.textContent = t("videos_listen");
      app.voiceButton = null;
      hush();
      overVideo(false);
    }
    Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-listen"), function (b) {
      b.playing = false;
      b.place = 0;
      clearInterval(b.ticker);
      b.ticker = null;
    });
    Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-line"), function (p) {
      p.textContent = "";
      p.hidden = true;
    });
  }
  function pauseVoiceover(button) {                     // the video paused: keep the place
    (app.voiceTimers || []).forEach(clearTimeout);
    app.voiceTimers = [];
    button.place = (Date.now() - button.since) / 1000;
    button.playing = false;
    button.classList.remove("on");
    button.textContent = t("videos_listen");
    if (app.voiceButton === button) { app.voiceButton = null; hush(); overVideo(false); }
  }
  function startVoiceover(button, holder) {
    var lines = button.voiceover && button.voiceover[app.lang];
    if (!lines) { return; }
    var from = button.place || 0;
    app.voiceButton = button;
    overVideo(true);
    button.playing = true;
    button.since = Date.now() - from * 1000;
    button.classList.add("on");
    button.textContent = t("videos_listen_stop");
    lines.forEach(function (l, i) {
      var next = lines[i + 1];
      if (next && next.at <= from) { return; }            // already over when the video went on
      var room = (next ? next.at : l.at + 10) - l.at - 0.4;
      var rate = 1;                                       // always normal 1x speed, as the owner asked
      app.voiceTimers.push(setTimeout(function () {
        holder.hidden = false;
        holder.textContent = l.text;
        var say = {};
        say[app.lang] = l.text;
        speak(say, null, rate);
      }, Math.max(0, l.at - from) * 1000));
    });
  }
  function toggleVoiceover(button, holder) {
    if (button.playing) { pauseVoiceover(button); return; }
    if (app.voiceButton && app.voiceButton !== button) { pauseVoiceover(app.voiceButton); }
    startVoiceover(button, holder);
  }
  window.addEventListener("blur", function () {
    setTimeout(function () {
      var frame = document.activeElement;
      if (!frame || frame.tagName !== "IFRAME") { return; }
      var item = frame.closest ? frame.closest("#video-list .video") : null;
      if (!item || item.dataset.kind !== "instagram") { return; }   // YouTube's player says itself when it plays
      var button = item.querySelector(".video-listen");
      if (button && !button.hidden) { toggleVoiceover(button, item.querySelector(".video-line")); }
      setTimeout(function () { item.focus({ preventScroll: true }); }, 200);   // see the next tap too
    }, 0);
  });
  function paintVideoNotes() {
    var going = app.voiceButton;                       // a language switch: the video goes on, in the new language
    if (going && going.kind === "youtube") { going = null; }   // YouTube's lines follow the player (below)
    if (going) { pauseVoiceover(going); }
    Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-listen"), function (b) {
      var has = !!(b.voiceover && b.voiceover[app.lang]);
      b.hidden = !has;
      b.nextSibling.hidden = !has;
      if (b.kind === "youtube") {                      // the voice follows the video: say the line now in the new language
        b.textContent = t(b.voiceOn ? "videos_voice_on" : "videos_voice_off");
        b.classList.toggle("on", !!b.voiceOn);
        b.nextSibling.textContent = has ? t("videos_voice_how") : "";
        b.said = -2;
        if (!has) { quietVideo(b, false); b.parentNode.querySelector(".video-line").hidden = true; }
        else if (b.ticker) { followLine(b, b.parentNode.querySelector(".video-line")); }
        return;
      }
      b.textContent = t("videos_listen");
      b.nextSibling.textContent = has ? t("videos_listen_how") : "";
    });
    if (going && !going.hidden) { startVoiceover(going, going.parentNode.querySelector(".video-line")); }
    Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-listen"), function (b) {
      if (b.kind !== "youtube") { return; }
      if (b.captions && b.captions !== app.lang) { b.captions = null; captionsTo(b); }   // the farmer's new language
      paintCaptions(b);
    });
    Array.prototype.forEach.call(document.querySelectorAll("#video-list .video-said"), function (note) {
      var spoken = note.dataset.spoken;
      var said = spoken && spoken !== app.lang && note.summary ? note.summary[app.lang] : "";
      note.hidden = !said;
      note.textContent = said ? t("videos_in").replace("{language}", t("videos_lang_" + spoken)) + " " + said : "";
    });
  }

  function show(reply) {
    var card = reply.card;
    $("card").hidden = !card;
    if (card) {
      // After a tap on a service button the "sentence" is that button's name: show it in the page's language.
      var tapped = app.services.filter(function (s) { return s.name.en === reply.heard; })[0];
      var said = tapped ? pick(tapped.name) : reply.heard;
      // An answer the owner's farm model wrote is marked as AI, above everything else on the card.
      var ai = !!(reply.explain && reply.explain.source && reply.explain.source.kind === "model");
      $("card-ai").hidden = !ai;
      $("card-ai").textContent = ai ? t("ai_answer") : "";
      $("card-service").textContent = pick(card.service);
      $("card-heard").textContent = said ? t("you_said") + ": " + said : "";
      paintTrace(card.trace);
      $("card-answer").textContent = pick(card.answer);
      paintRows(card.rows);
      $("card-source").textContent = pick(card.source);
      $("card-share").hidden = !card.share;
      $("card-share").textContent = t("share");
    }
    $("message").textContent = pick(reply.message);
    chips($("options"), reply.options);
    paintVideos(reply.videos);
    chips($("buttons"), reply.buttons.map(function (b) { return { id: b.id, label: b.label }; }));
    var help = $("helpline");
    help.hidden = !reply.helpline;
    if (reply.helpline) {
      help.href = "tel:" + reply.helpline.replace(/[^0-9+]/g, "");
      help.textContent = t("call_helpline") + " " + unbroken(reply.helpline);
    }
    $("replay").hidden = false;
    // The box shows what was heard or typed. A tap on a button is neither, so it leaves the box alone.
    // So does a reply that arrives after the farmer has started on the next question: those new
    // words are not overwritten.
    var byTap = reply.explain && reply.explain.input === "button";
    var box = $("heard");
    if (!byTap && reply.heard !== null && reply.heard !== undefined && reply.heard !== "" && box.value === app.boxAtSend) {
      box.value = reply.heard;
      app.boxAtSend = reply.heard;
      selectBox();
    }

    // What the app remembers of this conversation, so the farmer can see what a follow-up will lean on.
    var kept = (reply.remembered || []).map(pick);
    $("remembered").hidden = !kept.length;
    $("remembered").textContent = kept.length ? t("remembered") + ": " + kept.join(", ") : "";

    // On the greeting only: what can be asked about.
    var greeting = reply.state === "GREET";
    $("can-ask").hidden = !greeting || !app.services.length;
    $("can-ask").textContent = greeting
      ? t("can_ask") + ": " + app.services.map(function (s) { return pick(s.name); }).join(", ") + "." : "";
    $("sell-hint").hidden = !greeting || !app.stall || !!app.customer;

    var log = "/log?session=" + encodeURIComponent(reply.session_id);
    $("analysis-link").href = "/analysis?session=" + encodeURIComponent(reply.session_id);
    $("log-link").href = log;
    $("judge-log").href = log;
  }

  // ---------------------------------------------------------------- reading aloud
  // The reading voice: a young Indian woman's voice wherever the device has one. Browsers do not tell a voice's
  // age or sex, so the page goes by the names of voices known to be women's: Soumya (Kannada), Vani (Tamil),
  // Lekha (Hindi) and Veena (English, India) on Apple devices; Heera and Kalpana on Windows; Sapna, Pallavi,
  // Swara, Neerja, Aashi, Ananya and Kavya, the natural voices in Edge; Google's Hindi voice in Chrome. Natural
  // and enhanced voices come first, then voices on the device itself, because Chrome's Google network voices
  // stop reading after about 15 seconds. English is read only by an English voice, an Indian English one
  // first: a Hindi voice reading an English answer says its numbers in Hindi, so a price asked in English was
  // heard in Hindi. The pitch is a little higher than the voice's own.
  // The owner asked for a woman's voice in every language (11 Dec): Geeta (Telugu) on Apple devices, and Shruti
  // (Telugu), Sobhini (Malayalam) and Aarohi (Marathi), the natural voices in Edge, are women's too. For English,
  // where no Indian woman's voice is on the device, another English woman's voice comes before an Indian man's.
  var WOMEN = new RegExp("Soumya|Vani|Lekha|Veena|Geeta|Heera|Kalpana|Sapna|Pallavi|Swara|Neerja|Aashi|Ananya|" +
    "Kavya|Shruti|Sobhini|Aarohi|Samantha|Karen|Moira|Tessa|Fiona|Victoria|Zira|Susan|Hazel|Google हिन्दी|female", "i");
  var MEN = /Rishi|Ravi|Hemant|Valluvar|Prabhat|Madhur|Gagan|Aarav|Kunal|Mohan|Midhun|Manohar|Daniel|Alex|Fred|David|Mark|George|\bmale\b/i;
  var YOUNG_PITCH = 1.08;
  function langOf(v) { return String(v.lang || "").replace("_", "-").toLowerCase(); }
  function isWoman(v) { return WOMEN.test(v.name || "") && !MEN.test(v.name || ""); }
  function best(list) {
    var rank = function (v) {
      return /Natural|Neural|Enhanced|Premium/i.test(v.name || "") ? 0 : v.localService !== false ? 1
        : /Google/i.test(v.name || "") ? 3 : 2;
    };
    return list.slice().sort(function (a, b) { return rank(a) - rank(b); })[0] || null;
  }
  // Each language is read by a voice of that language, so Kannada is read by a Kannada voice, Hindi by a Hindi
  // voice and Tamil by a Tamil voice: an Indian woman's voice of that language first (xx-IN), then a woman's voice
  // of that language from elsewhere (Tamil in Sri Lanka or Singapore), then any voice of it that is not a man's.
  function voiceFor(lang, voices) {
    var fits = voices.filter(function (v) { return langOf(v).indexOf(lang) === 0; });
    var indian = fits.filter(function (v) { return langOf(v) === lang + "-in"; });
    var notMan = function (v) { return !MEN.test(v.name || ""); };
    return best(indian.filter(isWoman)) || best(fits.filter(isWoman)) || best(indian.filter(notMan))
      || best(fits.filter(notMan)) || best(indian) || best(fits);
  }
  // Marathi is written in Devanagari, like Hindi. Where the device has no Marathi voice (Apple devices have none),
  // a Hindi woman's voice reads the Marathi words, which a Marathi farmer follows, in place of an English answer.
  var SAME_SCRIPT = { mr: "hi" };
  function readerFor(lang, voices) {
    return voiceFor(lang, voices) || (SAME_SCRIPT[lang] ? voiceFor(SAME_SCRIPT[lang], voices) : null);
  }
  // For a tester: which voice the page would read each language with on this device.
  window.krishiVoices = function () {
    var all = synth ? synth.getVoices() || [] : [], out = {};
    Object.keys(SPEECH).forEach(function (l) { var v = readerFor(l, all); out[l] = v ? v.name + " (" + v.lang + ")" : null; });
    return out;
  };

  function speaking(on) { document.body.classList.toggle("speaking", !!on); paintReplay(); }

  function hush() {
    if (synth) { synth.cancel(); }
    speaking(false);
  }

  // The route the answer took, under the question: what was found in the words, the service chosen, the source,
  // then the answer itself. Anything handed on from an earlier turn says so.
  function paintTrace(trace) {
    var list = $("card-trace");
    list.textContent = "";
    list.hidden = !trace;
    if (!trace) { return; }
    list.setAttribute("aria-label", t("trace_title"));
    function step(label, fill) {
      var li = el("li", null, "step");
      li.appendChild(el("span", t(label), "label"));
      var what = el("span", null, "what");
      fill(what);
      li.appendChild(what);
      list.appendChild(li);
    }
    function chip(holder, text, earlier, kind) {
      var c = el("span", text, "chip" + (kind ? " " + kind : ""));
      if (earlier) { c.appendChild(el("span", " \u00b7 " + t("trace_earlier"), "earlier")); }
      holder.appendChild(c);
    }
    step("trace_found", function (what) {
      trace.found.forEach(function (f) {
        var name = pick(f.name);                         // English crop names are kept lower case for sentences
        chip(what, name.charAt(0).toUpperCase() + name.slice(1), f.earlier, f.kind);
      });
      trace.words.forEach(function (w) { chip(what, "\u201c" + w + "\u201d", false, "word"); });
      if (!trace.found.length && !trace.words.length) { what.appendChild(el("span", "-", "none")); }
    });
    step("trace_service", function (what) { chip(what, pick(trace.service), trace.service_earlier, "picked"); });
    step("trace_source", function (what) { chip(what, pick(trace.source), false, "from"); });
    step("trace_answer", function () {});
  }

  // The mandi reports behind a price answer, in the source's own words.
  function paintRows(rows) {
    var holder = $("card-rows");
    holder.textContent = "";
    holder.hidden = !(rows && rows.length);
    if (holder.hidden) { return; }
    var table = el("table"), head = el("tr");
    table.appendChild(el("caption", t("rows_unit")));
    ["rows_market", "rows_variety", "rows_low", "rows_high", "rows_usual"].forEach(function (key, i) {
      head.appendChild(el("th", t(key), i > 1 ? "num" : ""));
    });
    table.appendChild(head);
    rows.forEach(function (r) {
      var line = el("tr");
      var kind = r.variety && r.variety !== r.commodity ? r.commodity + ", " + r.variety : r.commodity;
      [r.market, kind, r.low, r.high, r.modal].forEach(function (cell, i) {
        line.appendChild(el("td", cell, i > 1 ? "num" : ""));
      });
      table.appendChild(line);
    });
    holder.appendChild(table);
  }

  function speak(say, then, rate) {
    if (!say) { return; }
    if (!synth || typeof SpeechSynthesisUtterance === "undefined") { notice("no_voice"); return; }
    hush();
    var voices = synth.getVoices() || [];
    var lang = app.lang, text = say[lang], speech = SPEECH[lang];
    var voice = readerFor(lang, voices);
    if (voice && langOf(voice).indexOf(lang) !== 0) {     // Marathi read by a Hindi voice: same script, Marathi words
      speech = voice.lang;
    }
    if (lang !== "en" && !voice && voices.length && say.en) { // no voice reads this language: the English answer
      lang = "en";
      text = say.en;
      speech = SPEECH.en;
      voice = voiceFor("en", voices);
      notice("no_own_voice");
    } else if (app.notice === "no_own_voice") {
      notice(null);
    }
    var u = new SpeechSynthesisUtterance(text);
    u.lang = speech;
    if (voice) { u.voice = voice; }
    u.rate = rate || 1;                                  // normal speed: slower sounded like lag
    if (voice && isWoman(voice)) { u.pitch = YOUNG_PITCH; }
    u.onstart = function () { speaking(true); };
    u.onerror = function () { speaking(false); };
    u.onend = function () { speaking(false); if (then) { then(); } };
    synth.speak(u);
  }

  // ---------------------------------------------------------------- listening
  function stopListening() {
    clearTimeout(app.timer);
    clearTimeout(app.cap);
    if (app.recog) { app.sent = true; try { app.recog.abort(); } catch (e) { /* already stopped */ } app.recog = null; }
    if (app.rec) { app.rec.over = true; if (app.rec.close) { app.rec.close(); } app.rec = null; }
    app.done = null;
    app.byBrowser = false;
    if (app.micState === "listening") { setMic("idle"); } else { paintMic(); }
  }

  /* One sentence from the microphone.

     The browser is asked to keep listening through pauses (continuous). A farmer who stops for a moment in
     the middle of a sentence is not cut off: in a test with Kannada speech, listening that ended at the
     first pause lost the rest of the sentence after a pause of half a second. The page decides when the
     sentence is over: nothing new for PAUSE_MS after something was heard, or a second press of the button.
     Then it asks the browser for its final words and sends all of them as one sentence.

     Known weak spot: Chrome writes words down only when it finds a pause, so "nothing new" is measured from
     the last pause, not from the last word. After a pause, a stretch of more than PAUSE_MS said in one breath
     can still be cut. A check of the microphone's own sound level would close this; it is not built yet. */
  function listen() {
    if (flowReady()) { return listenWithFlow(); }
    if (app.flowFirst) { return useFlowApp(); }
    return listenWithBrowser();
  }

  // The browser's own speech recognition: behind the round button in the older layout (KRISHI_MIC=both), and
  // behind the small mic in the box when Wispr Flow comes first.
  function listenWithBrowser() {
    if (!Recognition || app.busy) { return; }
    if (app.recog) { if (app.done) { app.done(); } return; }   // a second press: "I have finished"
    clearTimeout(app.flowWait);
    app.byBrowser = true;
    hush();                                              // do not let the app hear itself
    if (app.notice !== "no_own_voice") { notice(null); }
    var r = new Recognition();
    app.recog = r;
    app.sent = false;
    r.lang = SPEECH[app.lang];
    r.interimResults = true;
    // A reply to the app's own question is a word or two: let the browser end at the first pause. In the voice
    // test of 5 December that was as accurate for short replies and came back in 2 to 3 seconds, not 5 to 13.
    r.continuous = !awaiting(app.last);
    r.maxAlternatives = 1;
    var heard = { text: "", confidence: null };          // all that was heard so far
    var stopping = false;

    function finish(body) {
      if (app.sent) { return; }
      app.sent = true;
      clearTimeout(app.timer);
      clearTimeout(app.cap);
      app.recog = null;
      app.done = null;
      try { r.abort(); } catch (e) { /* already stopped */ }
      setMic("idle");
      app.byBrowser = false;
      if (body) { turn(body); } else { paintMic(); }
    }
    function send() {                                    // what was heard, or a silence
      finish(heard.text ? { kind: "utterance", source: "mic", text: heard.text, confidence: heard.confidence }
        : { kind: "silence" });
    }
    function stop() {                                    // the sentence is over: get the final words, then send
      if (stopping) { return; }
      stopping = true;
      clearTimeout(app.timer);
      app.timer = setTimeout(send, 1500);                // in case the browser does not answer
      try { r.stop(); } catch (e) { send(); }
    }
    app.done = function () { if (heard.text) { stop(); } else { stopListening(); } };

    r.onresult = function (event) {
      var text = "", lowest = null, known = true;
      for (var i = 0; i < event.results.length; i++) {
        var alt = event.results[i][0];
        text += alt.transcript + " ";
        if (event.results[i].isFinal) {
          // Some browsers report 0 when they give no confidence; the server takes that as "not given".
          if (alt.confidence > 0) { lowest = lowest === null ? alt.confidence : Math.min(lowest, alt.confidence); }
          else { known = false; }
        }
      }
      heard.text = text.replace(/\s+/g, " ").trim();
      heard.confidence = known ? lowest : null;          // the least sure part decides
      $("heard").value = heard.text;
      if (!stopping) {
        clearTimeout(app.timer);
        app.timer = setTimeout(stop, PAUSE_MS);
      }
    };
    r.onspeechstart = function () {
      // While it keeps listening, Chrome writes words down only at a pause. A sentence said in one breath shows
      // nothing until it is over, so once speech has begun the silence clock is given more time.
      if (!heard.text && !stopping) {
        var asked = awaiting(app.last);
        clearTimeout(app.timer);
        app.timer = setTimeout(function () { finish({ kind: "silence" }); }, asked ? REPLY_SPEAKING_MS : SPEAKING_MS);
      }
    };
    r.onerror = function (event) {
      if (event.error === "no-speech") { send(); return; }
      if (event.error === "aborted") { return; }
      finish(null);
      notice(event.error === "not-allowed" || event.error === "service-not-allowed" ? "mic_blocked"
        : event.error === "network" ? "mic_network" : "mic_missing");
    };
    r.onend = send;                                      // the browser stopped: send what there is

    setMic("listening");
    app.timer = setTimeout(function () { finish({ kind: "silence" }); }, SILENCE_MS);
    app.cap = setTimeout(stop, MAX_LISTEN_MS);
    try { r.start(); } catch (e) { finish(null); notice("mic_missing"); }
  }

  // ---------------------------------------------------------------- the reply to the app's own question
  // After the app has asked a question aloud, it listens for the reply by itself, once. The farmer does not
  // have to find the button again. If nothing is heard, it does not start again on its own: the round button
  // and the Yes and No buttons are still there.
  function replyExpected(reply, body) {
    if (body.kind === "after_video") { return awaiting(reply) && !!body.spoken; }   // e.g. it asks for the district
    // A Yes tapped on the screen after a spoken question: the answer that follows still listens for the next one.
    if (body.kind === "button") {
      return awaiting(reply) && !!reply.more && (app.lastWho === "browser" || app.lastWho === "flow_api");
    }
    return awaiting(reply) && body.kind === "utterance"
      && body.source === "mic" && !body.simulated && body.heard_by !== "dictation";
  }
  // Wispr Flow only, and no Flow key on the server: the Wispr Flow app is what listens. The round button puts
  // the cursor in the box, where Flow types; the old words are selected, so the next dictation replaces them.
  // The browser's own speech recognition is never started.
  var FLOW_WAIT_MS = 7000;                     // pressed, and nothing from Wispr Flow for this long: say what to check
  function useFlowApp() {
    var box = $("heard");
    box.focus();
    if (box.value) { selectBox(); }
    paintMic();
    var pressed = Date.now();
    clearTimeout(app.flowWait);
    app.flowWait = setTimeout(function () {
      if ((app.typedAt || 0) < pressed && !app.busy && !app.recog) { notice("flow_wait"); }
    }, FLOW_WAIT_MS);
  }
  $("heard").addEventListener("focus", function () {
    paintMic();                                          // the line above the box keeps saying: press the globe key
  });
  $("heard").addEventListener("blur", function () { if (app.keyboard) { paintHeardBy(); } paintMic(); });

  function listenForReply(reply) {
    if (app.last !== reply || app.busy || app.recog || app.rec || app.micState !== "idle") { return; }
    if (app.flowFirst && app.lastWho === "browser") { return listenWithBrowser(); }   // reply the way it was asked
    listen();
  }

  // ---------------------------------------------------------------- listening through Wispr Flow
  // When the server holds a Wispr Flow API key, the round button records the farmer and the server sends the
  // sound to Flow, with the names the farmer is likely to say (see krishi_voice/flow.py). The page itself
  // hears when the farmer has stopped, from the microphone's own sound level, so no words are cut at a pause.
  var FLOW_RATE = 16000;                      // Flow takes 16 kHz sound
  var FLOW_END_MS = 1200;                     // a voice, then this long without one: the farmer has finished
  var FLOW_REPLY_END_MS = 800;                // the same, for a short reply to the app's own question
  var FLOW_VOICE = 0.012;                     // sound level (0 to 1) that counts as a voice in a quiet room
  var FLOW_ROOM = 0.02;                       // the loudest the room itself is taken to be
  var AudioCtx = window.AudioContext || window.webkitAudioContext;

  function flowReady() {
    return !!(app.flowEars && AudioCtx && navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
  }

  function resample(samples, from, to) {
    if (from === to) { return samples; }
    var out = new Float32Array(Math.floor(samples.length * to / from));
    for (var i = 0; i < out.length; i++) {
      var at = i * from / to, low = Math.floor(at), high = Math.min(low + 1, samples.length - 1);
      out[i] = samples[low] + (samples[high] - samples[low]) * (at - low);
    }
    return out;
  }

  // 16 kHz, 16-bit, one channel WAV, as base64.
  function wavBase64(chunks, rate) {
    var length = 0, at = 0, i;
    chunks.forEach(function (c) { length += c.length; });
    var all = new Float32Array(length);
    chunks.forEach(function (c) { all.set(c, at); at += c.length; });
    var samples = resample(all, rate, FLOW_RATE);
    var view = new DataView(new ArrayBuffer(44 + samples.length * 2));
    function word(offset, text) { for (var k = 0; k < text.length; k++) { view.setUint8(offset + k, text.charCodeAt(k)); } }
    word(0, "RIFF"); view.setUint32(4, 36 + samples.length * 2, true); word(8, "WAVE"); word(12, "fmt ");
    view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
    view.setUint32(24, FLOW_RATE, true); view.setUint32(28, FLOW_RATE * 2, true);
    view.setUint16(32, 2, true); view.setUint16(34, 16, true); word(36, "data");
    view.setUint32(40, samples.length * 2, true);
    for (i = 0; i < samples.length; i++) {
      var x = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(44 + i * 2, x < 0 ? x * 0x8000 : x * 0x7FFF, true);
    }
    var bytes = new Uint8Array(view.buffer), text = "";
    for (i = 0; i < bytes.length; i += 0x8000) { text += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000)); }
    return window.btoa(text);
  }

  function listenWithFlow() {
    if (app.busy) { return; }
    if (app.rec) { if (app.done) { app.done(); } return; }     // a second press: "I have finished"
    hush();                                              // do not let the app hear itself
    if (app.notice !== "no_own_voice") { notice(null); }
    var asked = awaiting(app.last);
    var rec = { chunks: [], spoke: false, first: 0, quiet: 0, floor: null, over: false, began: Date.now(), rate: FLOW_RATE };
    app.rec = rec;
    setMic("listening");

    function finish(voice) {
      if (rec.over) { return; }
      rec.over = true;
      if (rec.close) { rec.close(); }
      app.rec = null;
      app.done = null;
      if (voice === null) { setMic("idle"); return; }      // given up before any voice
      if (!voice) { setMic("idle"); turn({ kind: "silence" }); return; }
      app.busy = true;
      setMic("thinking");
      var said = app.last ? pick(app.last.message) || "" : "";
      var sound = wavBase64(rec.chunks.slice(Math.max(0, rec.first - 3)), rec.rate);
      fetch("/api/listen", { method: "POST", headers: { "Content-Type": "application/json" },
                             body: JSON.stringify({ audio: sound, lang: app.lang, session_id: app.session,
                                                    asked: asked ? said : "",
                                                    showing: videoButtons().length ? "videos" : "" }) })
        .then(function (r) { if (!r.ok) { throw new Error("status " + r.status); } return r.json(); })
        .then(function (heard) {
          app.busy = false;
          if (!heard.ok) {
            // Fall back to the browser's listening, or on the Wispr Flow-only page to the Flow app and the box.
            if (heard.reason !== "busy") { app.flowEars = false; paintLabels(); }
            setMic("idle");
            notice(app.flowFirst ? "flow_down_app" : "flow_down");
            if (app.flowFirst) { $("heard").focus(); }
            return;
          }
          app.flowHeard = heard;
          if (!heard.text) { turn({ kind: "silence" }); return; }
          $("heard").value = heard.text;
          followLanguage(heard.text, heard.language);       // Flow's own word on the language spoken
          turn({ kind: "utterance", source: "mic", text: heard.text, confidence: null, heard_by: "flow_api" });
        })
        .catch(function () { app.busy = false; setMic("idle"); notice("server_down"); });
    }
    app.done = function () { finish(rec.spoke ? true : null); };

    navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true } })
      .then(function (stream) {
        var ctx;
        try { ctx = new AudioCtx({ sampleRate: FLOW_RATE }); } catch (e) { ctx = new AudioCtx(); }
        var source = ctx.createMediaStreamSource(stream);
        var node = ctx.createScriptProcessor(2048, 1, 1);
        rec.rate = ctx.sampleRate;
        rec.close = function () {
          node.onaudioprocess = null;
          try { source.disconnect(); node.disconnect(); } catch (e) { /* already apart */ }
          stream.getTracks().forEach(function (track) { track.stop(); });
          try { ctx.close(); } catch (e) { /* already closed */ }
        };
        if (rec.over) { rec.close(); return; }
        if (ctx.state === "suspended" && ctx.resume) { ctx.resume(); }
        node.onaudioprocess = function (event) {
          if (rec.over) { return; }
          var data = event.inputBuffer.getChannelData(0), sum = 0, now = Date.now();
          for (var i = 0; i < data.length; i++) { sum += data[i] * data[i]; }
          var level = Math.sqrt(sum / data.length);
          rec.chunks.push(new Float32Array(data));
          // The quietest recent moment is the room. A voice is well above the room.
          rec.floor = rec.floor === null ? level : Math.min(level, rec.floor * 1.03 + 0.00005);
          // The room is never taken to be louder than FLOW_ROOM, so a farmer who starts speaking at once,
          // before any quiet moment was heard, is still heard as a voice.
          if (level > Math.max(FLOW_VOICE, Math.min(rec.floor, FLOW_ROOM) * 4)) {
            if (!rec.spoke) { rec.spoke = true; rec.first = rec.chunks.length - 1; }
            rec.quiet = 0;
          } else if (rec.spoke && !rec.quiet) {
            rec.quiet = now;
          }
          if (rec.spoke && rec.quiet && now - rec.quiet >= (asked ? FLOW_REPLY_END_MS : FLOW_END_MS)) { finish(true); }
          else if (!rec.spoke && now - rec.began >= SILENCE_MS) { finish(false); }
          else if (now - rec.began >= MAX_LISTEN_MS) { finish(rec.spoke); }
        };
        source.connect(node);
        node.connect(ctx.destination);
      })
      .catch(function () { finish(null); notice("mic_blocked"); });
  }

  // ---------------------------------------------------------------- words from a voice keyboard (Wispr Flow)
  // The Wispr Flow app types what was said into whichever box holds the cursor: on a computer as one paste,
  // on a phone as its keyboard. Words that arrive many at once were not typed by hand. They are sent on their
  // own after a short rest, with no button to find, and they go as spoken words.
  var DICTATED_CHARS = 8;                     // this many characters in one step did not come from single keys
  var DICTATION_REST_MS = 1300;               // nothing more for this long: the dictation is over
  function sendDictated() {
    var text = $("heard").value.trim();
    if (!text || app.busy || !app.dictated) { return; }
    sendText(text, false);
  }
  $("heard").addEventListener("compositionend", function () { app.composed = 0; });
  // How many characters were in the box before this edit, not counting the selected words it replaces: a voice
  // tool that puts its words in without saying what they were (event.data empty) is still seen by how much the
  // box grew in one step.
  $("heard").addEventListener("beforeinput", function (event) {
    app.lenBefore = this.value.length - Math.max(0, (this.selectionEnd || 0) - (this.selectionStart || 0));
    note("beforeinput", event.inputType, (event.data || "").length);
  });
  ["keydown", "paste", "focus", "blur"].forEach(function (kind) {
    $("heard").addEventListener(kind, function (event) { note(kind, kind === "keydown" ? event.key.length > 1 ? event.key : "char" : "", 0); });
  });
  // The last 40 things that happened in the box, for finding out what a voice tool does there: what kind of
  // event, its input type and how many characters. The words themselves are not kept. Read it with
  // window.krishiBox() in the browser's console.
  var boxLog = [];
  function note(kind, type, chars) {
    boxLog.push({ at: new Date().toISOString().slice(11, 23), kind: kind, type: type || "", chars: chars,
                  length: $("heard").value.length });
    if (boxLog.length > 40) { boxLog.shift(); }
    paintDebug();
  }
  window.krishiBox = function () { return boxLog.slice(); };
  // ?debug=1 shows the same list under the box, with the voices the page would read with: on a phone there is
  // no console, and a screenshot of this shows what the voice keyboard did. The words themselves are not shown.
  var DEBUG = /[?&]debug=1(?=&|$)/.test(window.location.search);
  function paintDebug() {
    if (!DEBUG) { return; }
    var box = $("debug-box");
    box.hidden = false;
    var voices = window.krishiVoices ? window.krishiVoices() : {};
    box.textContent = "page " + app.lang + " | dictated " + !!app.dictated + " | flow first " + !!app.flowFirst +
      " | voices " + JSON.stringify(voices) + "\n" + boxLog.slice(-12).map(function (e) {
        return e.at + " " + e.kind + " " + e.type + " +" + e.chars + " =" + e.length;
      }).join("\n");
  }
  $("heard").addEventListener("input", function (event) {
    var kind = event.inputType || "", data = event.data || "", step = data.length;
    if (kind === "insertCompositionText") { step = data.length - (app.composed || 0); app.composed = data.length; }
    else if (typeof app.lenBefore === "number") { step = Math.max(step, this.value.length - app.lenBefore); }
    app.lenBefore = null;
    note("input", kind, step);
    if (document.body.classList.contains("speaking")) { hush(); }   // new words in the box: stop reading aloud
    // A reply to the app's question is short ("Yes", "Kolar"). Once the question itself was dictated, any
    // reply that arrives as more than one character in a step is taken as dictated too.
    // The same holds while a buyer waits for the seller's yes or no: the page has just read the request out.
    var asked = (app.stallAsks || []).some(function (ask) { return ask.state === "asked" && !ask.outcome; });
    var replying = asked || (app.dictationMode && awaiting(app.last));
    var burst = kind === "insertFromPaste" || kind === "insertFromDrop" || kind === "insertFromDictation"
      || step >= (replying ? 2 : DICTATED_CHARS);
    app.typedAt = Date.now();
    if (app.notice === "flow_wait") { notice(null); }
    clearTimeout(app.dictTimer);
    if (!this.value.trim()) { app.dictated = false; return; }
    if (burst) {
      app.dictated = true;
      app.dictTimer = setTimeout(sendDictated, DICTATION_REST_MS);
    }
  });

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
      if (x.heard_by && x.heard_by.indexOf("Wispr Flow") === 0) { return "By microphone, written down by " + x.heard_by; }
      if (x.heard_by && x.heard_by.indexOf("a voice keyboard") === 0) { return "Spoken to " + x.heard_by; }
      return (stand ? "A stand-in for the microphone, sent from judge mode, " : "By microphone, ") + conf;
    }
    if (x.input.indexOf("silence") === 0) {
      return stand ? "A silence sent from judge mode" : "Silence: the microphone heard nothing";
    }
    if (x.input === "typed") { return "Typed into the box"; }
    if (x.input === "button") { return "A tap on the button “" + x.arrived + "”"; }
    return "The page opened, or Start over was pressed";
  }

  // A 0 to 1 scale with the limit the rules use, and a pin where this turn's confidence fell.
  function scale(conf, limits) {
    var low = limits.say_again_below;
    var words = "Below " + low.toFixed(2) + " the app asks to say it again. From " + low.toFixed(2) +
                " it reads the sentence. Whatever the confidence, a spoken question is said back as the app " +
                "understood it, and is answered only after a yes.";
    var box = el("div", null, "scale");
    var track = el("div", null, "scale-track");
    track.setAttribute("role", "img");
    track.setAttribute("aria-label", "Confidence " + conf.toFixed(2) + " on a scale from 0 to 1.");
    [[low, "zone-low"], [1 - low, "zone-sure"]].forEach(function (zone) {
      var part = el("span", null, "zone " + zone[1]);
      part.style.width = (zone[0] * 100) + "%";
      track.appendChild(part);
    });
    var pin = el("span", null, "scale-pin");
    pin.style.left = (Math.max(0, Math.min(1, conf)) * 100) + "%";
    track.appendChild(pin);
    box.appendChild(track);
    var ends = el("div", null, "scale-ends");
    [["0", 0], [low.toFixed(1), low], ["1", 1]].forEach(function (mark) {
      var label = el("span", mark[0]);
      label.style.left = (mark[1] * 100) + "%";
      ends.appendChild(label);
    });
    box.appendChild(ends);
    box.appendChild(el("p", words, "scale-words"));
    return box;
  }

  // One row of the slip. wide: the value needs the full width (a table), so it goes under its label.
  function fact(list, label, value, wide) {
    var dd = el("dd", null, wide ? "wide" : "");
    if (typeof value === "string") { dd.textContent = value; } else { dd.appendChild(value); }
    list.appendChild(el("dt", label, wide ? "wide" : ""));
    list.appendChild(dd);
  }

  function resultWords(x) {
    if (x.state === "ANSWER") { return "Answered by " + x.service + "."; }
    if (x.state === "CONFIRM" || x.state === "ASK") { return "The app asked a question and now waits for " + x.waiting_for + "."; }
    if (x.state === "BUTTONS") { return "No answer. The four buttons and the helpline are on screen."; }
    if (x.state === "GREET") { return "The greeting."; }
    return "No answer. The app listens again.";
  }

  // The routing rules in a few words, for the list of turns. The full wording comes from the server.
  var ROUTE_SHORT = { clear: "clear match", carried: "carried over from the last question",
                      backed: "weak match backed by the last question", safety: "safety rule",
                      tap: "chosen by a tap", yes: "chosen by the farmer's yes", picked: "chosen by the farmer",
                      tie: "two services fit, so the app asked which", weak: "weak hint, so the app asked first",
                      one_word: "one word only, so the app asked first",
                      not_covered: "a topic no service covers",
                      no_topic: "a follow-up with nothing it can be carried over to", short: "too short to route",
                      no_source: "no checked source for this crop question",
                      none: "nothing fits", article: "an article of the customer's knowledge base",
                      request: "a request filled in by voice" };
  // The lede of the judge panel: Krishi Voice's own, as written in the page, or the router's.
  var KRISHI_LEDE = $("judge-lede").textContent.replace(/\s+/g, " ").trim();
  var ROUTER_LEDE = "For testers and judges. This customer is a config, not code: the same rules as every customer " +
    "read the sentence against its services and its knowledge base, in any of the four languages. Every answer is " +
    "the customer's own text, and no language model writes or chooses it. For every turn you can see the ranking of " +
    "its services and articles, the routing rule that was used, and the evidence the answer rests on.";

  // All six services for the sentence, best first: points from its words, points from the conversation.
  function rankingTable(x) {
    var k = x.ranking;
    var box = el("div");
    if (k.turn !== x.turn) {
      box.appendChild(el("p", "This is the ranking of the sentence of turn " + k.turn + ", which this turn completes."));
    }
    var table = el("table", null, "rank");
    var head = el("tr");
    ["Service", "Words", "Conversation", "Total"].forEach(function (name, i) {
      var th = el("th", name);
      th.scope = "col";
      if (i) { th.className = "num"; }
      head.appendChild(th);
    });
    table.appendChild(head);
    k.rows.forEach(function (row, i) {
      var tr = el("tr", null, row.total ? (i === 0 ? "rank-top" : "") : "rank-zero");
      var name = el("td");
      name.appendChild(el("span", (i + 1) + ". " + row.name, "scored-name"));
      row.matched.forEach(function (w) { name.appendChild(el("span", w.word + " +" + w.weight, "word")); });
      if (row.why) { name.appendChild(el("span", row.why, "rank-why")); }
      tr.appendChild(name);
      tr.appendChild(el("td", String(row.words), "num"));
      tr.appendChild(el("td", row.conversation ? "+" + row.conversation : "0", "num"));
      tr.appendChild(el("td", String(row.total), "num"));
      table.appendChild(tr);
    });
    box.appendChild(table);
    box.appendChild(el("p", "A service needs " + k.needs + " points to answer without the app asking first. " +
                            "When two services have the same points the conversation does not choose between " +
                            "them: the app asks which.", "scale-words"));
    return box;
  }

  function evidenceList(x) {
    var list = el("ul", null, "evidence");
    x.evidence.forEach(function (e) {
      var item = el("li");
      item.appendChild(el("span", e.fact + ": " + e.value, "evidence-fact"));
      item.appendChild(el("span", e.origin, "evidence-origin"));
      if (e.handed_on) { item.appendChild(el("span", "handed on from an earlier turn", "tag")); }
      list.appendChild(item);
    });
    return list;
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
      if (!x.ranking) { fact(list, "Words that counted", words); }   // the ranking below shows the same words

      var also = [];
      if (r.district) { also.push("district " + r.district); }
      if (r.district_choices.length) { also.push("two possible districts, " + r.district_choices.join(" and ")); }
      if (r.crop) { also.push("crop " + r.crop); }
      if (r.yes_no) { also.push("a " + r.yes_no); }
      r.flags.forEach(function (f) { also.push("the sentence " + f); });
      if (also.length) { fact(list, "Also read", also.join("; ") + "."); }
    }

    if (x.ranking) { fact(list, "Ranking", rankingTable(x), true); }
    if (x.route) {
      var routed = x.route.label + (x.route.service ? " Service: " + x.route.service + "." : "");
      if (x.route.turn !== x.turn) {
        routed += " Decided in turn " + x.route.turn + "; this turn gave what was still missing.";
      }
      fact(list, "Routing", routed);
    }
    if (x.evidence.length) { fact(list, "Evidence", evidenceList(x)); }

    var steps = el("ol", null, "steps");
    x.steps.forEach(function (s) { steps.appendChild(el("li", s)); });
    fact(list, "Steps", steps);

    fact(list, "Result", resultWords(x));
    if (x.source) {
      fact(list, "Answer taken from", x.source.kind === "none"
        ? "Nothing: " + x.source.how + "."
        : x.source.name + ": " + x.source.how + ". Time on the card: " + x.source.time + ".");
    }
    var kept = x.record.map(function (item) {
      var how = item.how && item.how !== "answered" ? ", " + item.how : "";
      return item.fact + ": " + item.value + " (turn " + item.turn + how + ")";
    });
    fact(list, "Conversation record", (x.alone ? "This sentence was read on its own: the record was emptied first. " : "") +
                                      (kept.length ? "After this turn: " + kept.join("; ") + "." : "Empty after this turn."));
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

  // What a turn took from the turns before it, for the list of turns.
  function historyDetail(x) {
    var parts = [];
    if (x.route) { parts.push("Routing: " + ROUTE_SHORT[x.route.rule] + "."); }
    var handed = x.evidence.filter(function (e) { return e.handed_on; })
                           .map(function (e) { return e.fact.toLowerCase() + " (" + e.value + ")"; });
    if (handed.length) { parts.push("From earlier turns: " + handed.join(", ") + "."); }
    if (x.alone) { parts.push("Read on its own."); }
    return parts.join(" ");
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
      var said = turnExplained.input === "button" ? "Tap: " + turnExplained.arrived
               : turnExplained.arrived ? "“" + turnExplained.arrived + "”" : "";
      var go = el("button", null, "history-go");
      go.type = "button";
      if (said) { go.appendChild(el("span", said, "history-said")); }
      go.appendChild(el("span", historyLine(turnExplained), "history-did"));
      var detail = historyDetail(turnExplained);
      if (detail) { go.appendChild(el("span", detail, "history-took")); }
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
    paintJudge();
    if (on) { reveal($("judge")); }
  }

  // ---------------------------------------------------------------- wiring
  $("mic").addEventListener("click", listen);
  $("browser-mic").addEventListener("click", listenWithBrowser);
  $("ask").addEventListener("submit", function (event) {
    event.preventDefault();
    var text = $("heard").value.trim();
    if (!text) { return; }
    sendText(text, false);
    selectBox();                                         // the next words typed replace this question
  });
  $("heard").addEventListener("keydown", function (event) {
    if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); $("ask").requestSubmit(); }
  });
  // Coming into the box selects what is in it. The short wait lets the tap or click that brought the
  // cursor finish first; otherwise that same tap would put the cursor down and undo the selection.
  // If words were typed during that wait, nothing is selected: they must not be replaced.
  $("heard").addEventListener("focus", function () {
    var box = this, was = box.value;
    window.setTimeout(function () { if (box.value === was) { selectBox(); } }, 0);
  });
  $("replay").addEventListener("click", function () {
    if (document.body.classList.contains("speaking")) { hush(); return; }   // Stop
    app.unread = false;
    paintReplay();
    if (app.last) { speak(app.last.say); }
  });
  $("card-share").addEventListener("click", shareListing);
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
  // The language the words are written in, told from their letters. Wispr Flow writes each language in its
  // own script, so a farmer who switches from Kannada to Tamil in the middle of a conversation is answered in
  // Tamil without touching a button. Latin letters are English or Hindi written in Latin letters (Hinglish): the
  // common words tell them apart. Two words of one and fewer of the other decide; a single word, such as a yes or
  // a place name, decides nothing. Before this, a question in English on the Kannada or Hindi page was answered
  // in that page's language.
  var LETTERS = { kn: /[\u0C80-\u0CFF]/g, hi: /[\u0900-\u097F]/g, ta: /[\u0B80-\u0BFF]/g, te: /[\u0C00-\u0C7F]/g, ml: /[\u0D00-\u0D7F]/g };
  var ENGLISH_WORDS = new RegExp("\\b(what|whats|is|are|was|the|of|in|on|at|for|to|from|how|when|where|which|who|will|" +
    "can|could|should|do|does|did|my|our|your|i|we|today|tomorrow|yesterday|price|prices|rate|rates|cost|weather|" +
    "rain|raining|market|sell|selling|buy|insurance|scheme|schemes|pest|pests|disease|crop|crops|tomato|tomatoes|" +
    "onion|onions|potato|potatoes|carrot|carrots|beans|cabbage|leaves|much|many|please|tell|there|this|that|and|" +
    "or|with|have|has|need|want|order|malt|powder|pickup|payment|paid|loan)\\b", "gi");
  var HINGLISH_WORDS = new RegExp("\\b(kya|kyaa|hai|hain|ka|ki|ke|ko|mein|kitna|kitne|kitni|bhav|bhaav|daam|kaise|" +
    "kab|kahan|kahaan|nahi|nahin|aaj|kal|mera|meri|mere|batao|bataiye|bataye|chahiye|tamatar|pyaz|pyaaz|aloo|" +
    "gehun|baarish|barish|mausam|kisan|fasal|yojana|paisa|paise|haan|accha|achha|bechna|bechni|kharidna)\\b", "gi");
  // Hindi and Marathi share Devanagari: the small words around the names tell them apart. The same lists as
  // krishi_voice/languages.py (tests/test_languages.py holds the two to each other).
  var MARATHI_WORDS = ["आहे", "आहेत", "नाही", "नाहीत", "माझा", "माझी", "माझे", "माझ्या", "मला", "आम्हाला", "तुम्ही", "कसा", "कशी", "कसे", "काय", "किती", "कोणता", "कोणती", "कोणते", "होईल", "होणार", "पाहिजे", "हवा", "हवी", "हवे", "आणि", "सांगा", "दाखवा", "पाऊस", "पावसाचा", "उद्या", "शेतकरी", "बाजारभाव", "करू", "करा", "द्या", "कधी", "केव्हा", "येईल", "मिळेल", "पडेल", "झाला", "झाली", "झाले", "आली", "आला", "लागली", "मध्ये", "साठी", "होय", "नको", "कांदा", "बटाटा", "शेती", "पीक", "पिकाचा", "पिकावर", "जिल्हा", "जिल्ह्यात", "कीड", "विमा", "हप्ता", "विकत", "विकतो", "विकते", "रुपयांना", "व्हिडिओ", "लागवड"];
  var HINDI_WORDS = ["है", "हैं", "था", "थी", "क्या", "का", "की", "के", "में", "नहीं", "मेरा", "मेरी", "मेरे", "मुझे", "हमें", "आप", "कैसे", "कैसा", "कितना", "कितनी", "कितने", "कौन", "कौनसा", "होगा", "होगी", "चाहिए", "और", "बताओ", "बताइए", "बताइये", "दिखाओ", "दिखाइए", "बारिश", "कल", "मंडी", "को", "से", "पर", "हाँ", "हां", "जी", "प्याज", "आलू", "खेती", "फसल", "ज़िला", "जिला", "बीमा", "किस्त", "बेच", "बेचना", "रहा", "रही", "रहे", "करें", "दो", "दीजिए"];
  var MARATHI_ENDINGS = ["मध्ये", "साठी", "च्या", "ाचा", "ाची", "ाचे", "ांचा", "ांची", "ांचे", "ावर", "ातील", "ाला"];
  var NOT_MARATHI_ENDING = ["काला", "ताला", "नाला", "पाला", "बाला", "मसाला", "माला", "वाला", "वाली", "वाले"];
  function devanagariLanguage(text) {
    var marathi = 0, hindi = 0, words = String(text || "").match(/[\u0900-\u0963\u0966-\u097F]+/g) || [];
    words.forEach(function (word) {
      word = word.replace(/\u093C/g, "");
      if (MARATHI_WORDS.indexOf(word) >= 0) { marathi += 1; return; }
      if (HINDI_WORDS.indexOf(word) >= 0) { hindi += 1; return; }
      if (NOT_MARATHI_ENDING.indexOf(word) < 0 && word.length > 3 &&
          MARATHI_ENDINGS.some(function (end) { return word.slice(-end.length) === end; })) { marathi += 1; return; }
      if (word.indexOf("\u0933") >= 0 || word.indexOf("\u0945") >= 0) { marathi += 1; }
    });
    return marathi > hindi ? "mr" : "hi";
  }
  window.krishiDevanagariLanguage = devanagariLanguage;  // for the page checks
  function languageOf(text) {
    var best = null, most = 1, s = String(text || "");
    Object.keys(LETTERS).forEach(function (code) {
      var count = (s.match(LETTERS[code]) || []).length;
      if (count > most) { most = count; best = code; }
    });
    if (best === "hi") { return devanagariLanguage(s); }
    if (best) { return best; }
    var en = (s.match(ENGLISH_WORDS) || []).length, hi = (s.match(HINGLISH_WORDS) || []).length;
    if (hi >= 2 && hi > en) { return "hi"; }
    if (en >= 2 && en > hi) { return "en"; }
    return null;
  }
  window.krishiLanguageOf = languageOf;                  // for the page checks
  // told: the language Wispr Flow says it heard, when the words came through Flow's API. It decides only when
  // the letters cannot: a question in plain English on the Kannada page is then answered in English.
  function followLanguage(text, told) {
    var code = String(told || "").slice(0, 2).toLowerCase();
    var spoken = OFFERED(languageOf(text) || (LETTERS[code] || code === "mr" || code === "en" ? code : null));
    if (!spoken || spoken === app.lang || !SPEECH[spoken]) { return; }
    app.lang = spoken;
    store("krishi-voice-lang", spoken);
    paintLabels();
  }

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
  $("lang-pick").addEventListener("change", function () { setLang(this.value); });
  if (synth && typeof synth.addEventListener === "function") {
    synth.addEventListener("voiceschanged", function () { /* voices are read again at each speak() */ });
  }

  paintLabels();
  paintJudge();
  fetch("/api/ui").then(function (r) { return r.json(); }).then(function (data) {
    app.ui = data.ui;
    (data.languages || []).forEach(function (l) { if (SPEECH[l.code]) { SPEECH[l.code] = l.speech; } });
    app.services = data.services || [];
    app.tries = data.try || [];
    app.krishi = { services: app.services, tries: app.tries };
    app.customers = data.customers || [];
    app.flowEars = !!(data.flow && data.flow.ears);
    app.videoCommands = data.video_commands || {};
    if (!micAsked) { app.flowFirst = data.mic !== "both"; app.keyboard = data.mic === "keyboard"; }
    document.body.classList.toggle("flow-first", app.flowFirst);
    document.body.classList.toggle("keyboard", app.keyboard);
    if (data.flow_logo) {                                // Wispr Flow's own logo, added by the owner to static/
      document.documentElement.style.setProperty("--flow-logo", "url('" + data.flow_logo + "')");
      document.querySelector("#mic .flow-logo-img").src = data.flow_logo;
      document.body.classList.add("has-flow-logo");
    }
    app.stall = !!(data.stall && data.stall.on);
    paintLabels();
    useCustomer(app.customerId, false).then(function () {
      turn({ kind: "start" });
      if (app.flowFirst) { $("heard").focus(); }     // Wispr Flow types where the cursor is: put it in the box
    });
  }).catch(function () {
    $("message").textContent = "ಆ್ಯಪ್ ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಹೊತ್ತಿನ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. / ऐप से अभी " +
      "संपर्क नहीं हो पा रहा है। कृपया थोड़ी देर में दोबारा कोशिश कीजिए। / ஆப் இப்போது கிடைக்கவில்லை. தயவுசெய்து " +
      "சிறிது நேரத்தில் மீண்டும் முயற்சிக்கவும். / The app is not reachable just now. Please try again in a moment.";
  });
})();
