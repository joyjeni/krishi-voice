/* Krishi Voice: the backend-analysis page.

   A second screen for a reviewer. It asks the server every two seconds for what it recorded about one
   conversation (GET /api/analysis?session=<id>) and lays it out. It sends nothing else and changes nothing.
   Everything the farmer said is put on the page as text, never as markup. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var query = new URLSearchParams(window.location.search);
  var session = query.get("session") || query.get("s") || "";
  var state = { data: null, picked: null, timer: null };
  var EVERY_MS = 2000;

  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) { node.textContent = String(text); }
    if (cls) { node.className = cls; }
    return node;
  }
  function clear(node) { while (node.firstChild) { node.removeChild(node.firstChild); } return node; }

  var CAME = { flow_api: "Wispr Flow API", dictation: "Wispr Flow app", browser: "Browser listening",
               stand_in: "Stand-in microphone", typed: "Typed", button: "Button", silence: "Silence",
               start: "Page opened" };
  var DID = { opening: "Greeted", said_back: "Said it back, waits for yes or no", asked: "Asked for what is missing",
              answered: "Answered from a source", refused: "Said it cannot answer, gave the helpline",
              not_understood: "Did not hear or understand, asked again" };

  function did(turn) { return DID[turn.kind] || turn.state; }
  function readAs(turn) {
    if (turn.came === "start" || turn.came === "silence") { return "no sentence"; }
    var parts = [];
    if (turn.read.service) { parts.push(turn.read.service); }
    if (turn.read.district) { parts.push(turn.read.district); }
    if (turn.read.crop) { parts.push(turn.read.crop); }
    if (turn.read.yes_no) { parts.push("a " + turn.read.yes_no); }
    return parts.join(", ") || "nothing it has a rule for";
  }

  function tiles(summary) {
    var holder = clear($("a-tiles"));
    [[summary.turns, "turns handled"], [summary.said_back, "said back before answering"],
     [summary.asked, "asked for a missing fact"], [summary.answered, "answered from a named source"],
     [summary.refused, "understood, and refused by rule"],
     [summary.not_understood, "not heard or not understood"]].forEach(function (pair) {
      var tile = el("div", null, "a-tile");
      tile.appendChild(el("b", pair[0]));
      tile.appendChild(el("span", pair[1]));
      holder.appendChild(tile);
    });
    var came = clear($("a-came"));
    came.appendChild(document.createTextNode("How the turns came in: "));
    var first = true;
    Object.keys(summary.came).forEach(function (key) {
      if (!summary.came[key]) { return; }
      if (!first) { came.appendChild(document.createTextNode(", ")); }
      first = false;
      came.appendChild(document.createTextNode(CAME[key] + " "));
      came.appendChild(el("b", summary.came[key]));
    });
    if (first) { came.appendChild(document.createTextNode("no turn yet.")); }
  }

  function step(title, build) {
    var item = el("li");
    item.appendChild(el("h3", title));
    build(item);
    return item;
  }

  function steps(turn, setup) {
    $("a-step-title").textContent = "Turn " + turn.n + ", step by step";
    var holder = clear($("a-steps"));
    holder.appendChild(step("Came in", function (li) {
      li.appendChild(el("p", CAME[turn.came] || turn.came, "a-big"));
      if (turn.arrived) { li.appendChild(el("p", turn.arrived, "a-quote")); }
      li.appendChild(el("p", setup.came_in[turn.came] || "", "a-small"));
      if (turn.confidence !== null && turn.confidence !== undefined) {
        li.appendChild(el("p", "Confidence the browser gave: " + Number(turn.confidence).toFixed(2), "a-small"));
      }
    }));
    holder.appendChild(step("Read as", function (li) {
      li.appendChild(el("p", readAs(turn), "a-big"));
      if (turn.sentence && turn.sentence !== turn.arrived) {
        li.appendChild(el("p", "About the sentence: " + turn.sentence, "a-small"));
      }
      var top = turn.ranking.reduce(function (m, r) { return Math.max(m, r.total); }, 0);
      if (top > 0) {
        var bars = el("ul", null, "a-bars");
        turn.ranking.forEach(function (r) {
          var row = el("li", null, r.total === top ? "top" : "");
          row.appendChild(el("span", r.name));
          var track = el("i"), fill = el("b");
          fill.style.width = Math.round(100 * r.total / top) + "%";
          track.appendChild(fill);
          row.appendChild(track);
          row.appendChild(el("span", r.total));
          bars.appendChild(row);
        });
        li.appendChild(bars);
        li.appendChild(el("p", "Score of each service for this sentence, from the words it matched.", "a-small"));
      }
      (turn.read.flags || []).forEach(function (flag) { li.appendChild(el("p", "Noted: " + flag, "a-small")); });
    }));
    holder.appendChild(step("Rule that decided", function (li) {
      li.appendChild(el("p", turn.rule || "no routing rule", "a-big"));
      li.appendChild(el("p", turn.rule_label || "This turn was a reply or a button, so no service had to be chosen.", "a-small"));
      turn.evidence.forEach(function (e) {
        li.appendChild(el("p", e.fact + ": " + e.value + " (" + e.origin + ")", "a-small"));
      });
    }));
    holder.appendChild(step("What the app did", function (li) {
      li.appendChild(el("p", did(turn), "a-big"));
      if (turn.outcome) { li.appendChild(el("p", "In the server's words: " + turn.outcome, "a-small")); }
      li.appendChild(el("p", turn.said, "a-quote"));
      if (turn.waiting_for) { li.appendChild(el("p", "Now waiting for: " + turn.waiting_for, "a-small")); }
    }));
    holder.appendChild(step("Source of the answer", function (li) {
      if (!turn.source_kind) {
        li.appendChild(el("p", "None yet", "a-big"));
        li.appendChild(el("p", "No answer has been given in this turn, so no source was read.", "a-small"));
        return;
      }
      li.appendChild(el("p", turn.source_kind === "none" ? "No source, so no answer" : turn.source_name, "a-big"));
      li.appendChild(el("p", turn.source_how, "a-small"));
      if (turn.rows.length) {
        var list = el("ul", null, "a-rows");
        turn.rows.slice(0, 6).forEach(function (r) {
          var kind = r.commodity === r.variety ? r.commodity : r.commodity + ", " + r.variety;
          var line = el("li");
          line.appendChild(el("b", r.market + ", " + kind));
          line.appendChild(document.createTextNode(": lowest " + r.low + ", highest " + r.high + ", usual " + r.modal));
          list.appendChild(line);
        });
        li.appendChild(list);
        li.appendChild(el("p", (turn.rows.length > 6 ? "First 6 of " + turn.rows.length + " rows. " : "")
          + "Rupees per quintal, as the source reports them.", "a-small"));
      }
    }));
    var trail = clear($("a-trail"));
    turn.steps.forEach(function (line) { trail.appendChild(el("li", line)); });
  }

  function table(turns, picked) {
    var body = clear($("a-turns").querySelector("tbody"));
    turns.slice().reverse().forEach(function (turn) {
      var row = el("tr", null, "a-turns-row" + (turn.n === picked ? " picked" : ""));
      row.tabIndex = 0;
      [turn.n, turn.time.slice(11), CAME[turn.came] || turn.came, turn.arrived, readAs(turn), turn.rule,
       did(turn), turn.source_kind && turn.source_kind !== "none" ? turn.source_name : ""].forEach(function (cell, i) {
        row.appendChild(el("td", cell, i < 3 || i === 5 ? "tight" : i === 3 ? "words" : ""));
      });
      row.appendChild(el("td", turn.server_ms, "num"));
      function choose() { state.picked = turn.n; paint(); }
      row.addEventListener("click", choose);
      row.addEventListener("keydown", function (event) { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); choose(); } });
      body.appendChild(row);
    });
  }

  function facts(holder, pairs) {
    clear(holder);
    pairs.forEach(function (pair) { holder.appendChild(el("dt", pair[0])); holder.appendChild(el("dd", pair[1])); });
  }

  function paint() {
    var data = state.data;
    if (!data) { return; }
    var turns = data.turns;
    $("a-session").textContent = data.session ? "Conversation " + data.session : "";
    if (!data.summary.turns) {
      $("a-main").hidden = true;
      $("a-empty").hidden = false;
      $("a-empty").textContent = data.session || data.follow_newest
        ? "No turn yet. Ask a question on the farmer's page and this page fills in by itself."
        : "No conversation chosen. Open this page from the \"Backend analysis\" link at the foot of the farmer's "
          + "page: the link carries the id of that conversation.";
      return;
    }
    $("a-empty").hidden = true;
    $("a-main").hidden = false;
    var newest = turns[turns.length - 1].n;
    var known = turns.some(function (t) { return t.n === state.picked; });
    var picked = known ? state.picked : newest;
    $("a-follow").hidden = !known || picked === newest;
    if (!data.summary.turns) { state.picked = null; }
    tiles(data.summary);
    steps(turns.filter(function (t) { return t.n === picked; })[0], data.setup);
    table(turns, picked);
    var record = turns[turns.length - 1].record;
    facts($("a-record"), record.length
      ? record.map(function (r) { return [r.fact, r.value + (r.turn ? " (turn " + r.turn + ", " + r.how + ")" : "")]; })
      : [["Nothing held", "each sentence is read on its own so far"]]);
    var s = data.setup;
    facts($("a-setup"), [
      ["Language model in the answer path", s.language_model],
      ["Wispr Flow API key", s.flow_api_key ? "set: the round button listens through Flow" : "not set: the browser listens"],
      ["data.gov.in key", s.data_gov_in_key ? "set: prices come only from data.gov.in, read live" :
        "not set: prices come from the dated file"],
      ["Newest price report on file", s.mandi_newest || "none"],
      ["District and crop pairs with a report", s.mandi_pairs],
      ["The app knows", s.services + " services, " + s.districts + " districts, " + s.crops + " crops"],
      ["Version", s.version]
    ]);
  }

  function load() {
    fetch("/api/analysis" + (session ? "?session=" + encodeURIComponent(session) : ""))
      .then(function (r) { if (!r.ok) { throw new Error("status " + r.status); } return r.json(); })
      .then(function (data) {
        state.data = data;
        $("a-live").textContent = "Following live";
        $("a-live").className = "a-live on";
        paint();
      })
      .catch(function () {
        $("a-live").textContent = "The server is not answering";
        $("a-live").className = "a-live";
      });
  }

  $("a-follow").addEventListener("click", function () { state.picked = null; paint(); });
  load();
  state.timer = setInterval(load, EVERY_MS);
}());
