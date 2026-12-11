/* The listening check. For each of the five test sentences: listen once with the browser's
   speech recognition, show what it wrote down and how sure it was, and ask the server how
   the app would read that text (/api/read, which touches no conversation). The result is
   also written out as plain text, so the owner can keep a dated record of a real device. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var state = { five: [], results: {}, busy: null };
  var LANGS = { kn: ["Kannada", "kn-IN"], hi: ["Hindi", "hi-IN"], ta: ["Tamil", "ta-IN"], te: ["Telugu", "te-IN"], ml: ["Malayalam", "ml-IN"], mr: ["Marathi", "mr-IN"], en: ["Indian English", "en-IN"] };

  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) { node.textContent = text; }
    if (cls) { node.className = cls; }
    return node;
  }
  function lang() {
    var picked = document.querySelector('input[name="check-lang"]:checked');
    return picked && LANGS[picked.value] ? picked.value : "kn";
  }
  function notice(text) { $("check-notice").hidden = !text; $("check-notice").textContent = text || ""; }

  function expected(item) {
    var parts = ["service: " + item.service];
    if (item.district) { parts.push("district: " + item.district); }
    if (item.crop) { parts.push("crop: " + item.crop); }
    return parts.join(", ");
  }

  function build() {
    var list = $("check-list");
    list.textContent = "";
    state.five.forEach(function (item) {
      var row = el("li", null, "check-item");
      row.appendChild(el("p", item[lang()], "check-say"));
      if (lang() !== "en") { row.appendChild(el("p", "In English: " + item.en, "check-gloss")); }
      row.appendChild(el("p", "Should be read as " + expected(item) + ".", "check-expect"));
      var line = el("div", null, "check-row");
      var go = el("button", "Listen", "check-go");
      go.type = "button";
      go.disabled = !Recognition;
      var out = el("div", null, "check-result");
      out.setAttribute("aria-live", "polite");
      go.addEventListener("click", function () { listen(item, go, out); });
      line.appendChild(go);
      line.appendChild(out);
      row.appendChild(line);
      list.appendChild(row);
      if (state.results[lang() + ":" + item.id]) { paint(item, out); }
    });
    summary();
  }

  function listen(item, go, out) {
    if (state.busy) { return; }
    var r = new Recognition();
    var done = false;
    state.busy = r;
    r.lang = LANGS[lang()][1];
    r.interimResults = false;
    r.continuous = false;
    r.maxAlternatives = 1;
    go.dataset.state = "listening";
    go.textContent = "Listening";
    notice("");

    function finish(note) {
      if (done) { return; }
      done = true;
      state.busy = null;
      go.dataset.state = "idle";
      go.textContent = "Listen again";
      if (note) { out.textContent = note; }
    }
    r.onresult = function (event) {
      var alt = event.results[0][0];
      var heard = (alt.transcript || "").trim();
      var confidence = alt.confidence > 0 ? alt.confidence : null;
      finish("");
      fetch("/api/read", { method: "POST", headers: { "Content-Type": "application/json" },
                           body: JSON.stringify({ text: heard }) })
        .then(function (reply) { if (!reply.ok) { throw new Error("status " + reply.status); } return reply.json(); })
        .then(function (read) {
          var got = read.reading;
          var service = read.tie ? "two services tie" : (read.service || "none");
          var ok = service === item.service && (!item.district || got.district === item.district) &&
                   (!item.crop || got.crop === item.crop);
          state.results[lang() + ":" + item.id] = { heard: heard, confidence: confidence, service: service,
            district: got.district, crop: got.crop, ok: ok, when: new Date() };
          paint(item, out);
          summary();
        })
        .catch(function () { out.textContent = "The app could not be reached. Is it still running?"; });
    };
    r.onerror = function (event) {
      if (event.error === "not-allowed" || event.error === "service-not-allowed") {
        notice("The microphone is blocked. Allow it for this page in the browser, then press Listen again.");
        finish("Microphone blocked.");
      } else if (event.error === "network") {
        notice("Listening needs the internet: the browser sends the sound to its own speech service.");
        finish("No connection to the browser's speech service.");
      } else if (event.error === "no-speech") {
        finish("Nothing was heard. Press Listen again and speak after the button changes.");
      } else if (event.error !== "aborted") {
        finish("Listening failed: " + event.error + ".");
      }
    };
    r.onend = function () { finish("Nothing was heard. Press Listen again and speak after the button changes."); };
    try { r.start(); } catch (e) { finish("Listening could not start."); }
  }

  function paint(item, out) {
    var res = state.results[lang() + ":" + item.id];
    out.textContent = "";
    var facts = el("dl");
    function fact(label, value) { facts.appendChild(el("dt", label)); facts.appendChild(el("dd", value)); }
    fact("Heard", res.heard || "(nothing)");
    fact("Confidence", res.confidence === null ? "none given by the browser" : res.confidence.toFixed(2));
    fact("Read as", "service: " + res.service + (res.district ? ", district: " + res.district : "") +
                    (res.crop ? ", crop: " + res.crop : ""));
    out.appendChild(facts);
    out.appendChild(el("span", res.ok ? "Read as it should be" : "Differs from what it should be",
                       "verdict " + (res.ok ? "as-expected" : "differs")));
  }

  function summary() {
    var done = 0, good = 0, lines = [];
    state.five.forEach(function (item, i) {
      var res = state.results[lang() + ":" + item.id];
      lines.push((i + 1) + ". Sentence: " + item[lang()]);
      lines.push("   Should be read as " + expected(item));
      if (!res) { lines.push("   Not tried yet"); return; }
      done += 1;
      good += res.ok ? 1 : 0;
      lines.push("   Heard: " + (res.heard || "(nothing)"));
      lines.push("   Confidence: " + (res.confidence === null ? "none given" : res.confidence.toFixed(2)));
      lines.push("   Read as service: " + res.service + (res.district ? ", district: " + res.district : "") +
                 (res.crop ? ", crop: " + res.crop : ""));
      lines.push("   " + (res.ok ? "Read as it should be" : "DIFFERS"));
    });
    $("check-sum").textContent = !Recognition ? ""
      : done ? good + " of " + done + " tried so far were read as they should be (" + state.five.length + " sentences in all)."
             : "No sentence tried yet.";
    var head = ["Krishi Voice listening check", "When: " + new Date().toString(),
                "Language: " + LANGS[lang()][0] + " (" + LANGS[lang()][1] + ")",
                "Browser: " + navigator.userAgent,
                "Result: " + good + " of " + done + " tried were read as they should be; " +
                  (state.five.length - done) + " not tried", ""];
    $("check-report").value = head.concat(lines).join("\n");
  }

  $("check-copy").addEventListener("click", function () {
    var box = $("check-report");
    function said(text) { $("check-copied").textContent = text; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(box.value).then(function () { said("Copied."); },
                                                    function () { box.select(); said("Select all and copy."); });
    } else { box.select(); said("Select all and copy."); }
  });
  Array.prototype.forEach.call(document.querySelectorAll('input[name="check-lang"]'), function (radio) {
    radio.addEventListener("change", build);
  });

  if (!Recognition) {
    notice("This browser cannot listen (it has no speech recognition). Open this page in Chrome.");
  }
  // /check?lang=hi opens the check in that language.
  var asked = /[?&]lang=([a-z]{2})/.exec(window.location.search);
  if (asked && LANGS[asked[1]]) {
    document.querySelector('input[name="check-lang"][value="' + asked[1] + '"]').checked = true;
  }
  fetch("/api/ui").then(function (r) { return r.json(); }).then(function (data) {
    state.five = data.five || [];
    build();
  }).catch(function () { notice("The app could not be reached."); });
})();
