/* The setup page of the voice service router.

   It edits one customer's config, checks it with the server (/api/customer/check), and opens the voice page with it
   (/?customer=custom). The config is kept in this browser's localStorage, under the key the voice page reads, and
   nowhere else: the server reads it with each turn and keeps nothing. "Download the config" gives the same config as
   a file, which becomes a customer for everyone when it is saved in customers/ on the server.

   The page is in English: it is for the customer's own staff. What callers hear can be written in any of the four
   languages. A config started from a demo customer has every line in all four; the form shows one language at a
   time, and an edit changes that language only. */
(function () {
  "use strict";

  var KEY = "voice-router-customer";              // the voice page (static/app.js) reads the same key
  var $ = function (id) { return document.getElementById(id); };
  var lang = "en";                                 // the language the form shows and writes
  var config = null;

  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) { node.textContent = text; }
    if (cls) { node.className = cls; }
    return node;
  }
  function trim(s) { return String(s || "").trim(); }

  function blank() {
    return { name: "", kind: "", greeting: "", language: lang, services: [], knowledge: [], workflows: [], try: [] };
  }
  function stored() {
    try { var raw = localStorage.getItem(KEY); return raw ? JSON.parse(raw) : null; } catch (e) { return null; }
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(config)); } catch (e) { /* no storage here */ } }
  function filled() {
    ["services", "knowledge", "workflows", "try"].forEach(function (key) {
      if (!Array.isArray(config[key])) { config[key] = []; }
    });
  }

  // ---------------------------------------------------------------- a line, and a list of words, in one language
  function multi(value) { return !!value && typeof value === "object" && !Array.isArray(value); }
  function getText(value) {
    if (value === null || value === undefined) { return ""; }
    return typeof value === "string" ? value : (value[lang] || value.en || "");
  }
  function setText(holder, key, text) {
    if (multi(holder[key])) { holder[key][lang] = text; } else { holder[key] = text; }
  }
  function splitWords(text) { return String(text || "").split(",").map(trim).filter(Boolean); }
  function getWords(value) {
    if (!value) { return ""; }
    if (typeof value === "string") { return value; }
    if (Array.isArray(value)) { return value.join(", "); }
    var words = value[lang];
    return Array.isArray(words) ? words.join(", ") : (words || "");
  }
  function setWords(holder, key, text) {
    if (multi(holder[key])) { holder[key][lang] = splitWords(text); } else { holder[key] = splitWords(text); }
  }
  function freshId(prefix, items) {
    var n = 1;
    while (items.some(function (x) { return x.id === prefix + n; })) { n += 1; }
    return prefix + n;
  }

  // What is checked and kept: the config without the services and articles left empty in the form.
  function payload() {
    var copy = JSON.parse(JSON.stringify(config));
    var blankText = function (v) { return !trim(getText(v)); };
    copy.services = (copy.services || []).filter(function (s) { return !(blankText(s.name) && blankText(s.answer)); });
    copy.knowledge = (copy.knowledge || []).filter(function (a) { return !(blankText(a.title) && blankText(a.answer)); });
    var kept = copy.services.map(function (s) { return s.id; });
    copy.knowledge.forEach(function (a) { if (a.service && kept.indexOf(a.service) < 0) { delete a.service; } });
    ["kind", "greeting"].forEach(function (key) { if (blankText(copy[key])) { delete copy[key]; } });
    return copy;
  }

  function changed() {
    $("json").value = JSON.stringify(config, null, 2);
    save();
  }

  // ---------------------------------------------------------------- form parts
  function field(label, control) {
    var l = el("label", label);
    l.appendChild(control);
    return l;
  }
  function input(value, onInput, onChange) {
    var box = document.createElement("input");
    box.value = value;
    box.addEventListener("input", function () { onInput(box.value); });
    if (onChange) { box.addEventListener("change", onChange); }
    return box;
  }
  function area(value, onInput, rows) {
    var box = document.createElement("textarea");
    box.rows = rows || 3;
    box.value = value;
    box.addEventListener("input", function () { onInput(box.value); });
    return box;
  }
  function choice(options, value, onChange) {
    var box = document.createElement("select");
    options.forEach(function (o) {
      var opt = el("option", o[1]);
      opt.value = o[0];
      box.appendChild(opt);
    });
    box.value = value;
    box.addEventListener("change", function () { onChange(box.value); });
    return box;
  }
  function head(title, onRemove) {
    var row = el("div", null, "item-head");
    row.appendChild(el("span", title));
    var remove = el("button", "Remove", "quiet");
    remove.type = "button";
    remove.addEventListener("click", onRemove);
    row.appendChild(remove);
    return row;
  }

  // ---------------------------------------------------------------- the sections
  function renderTop() {
    $("f-name").value = getText(config.name);
    $("f-kind").value = getText(config.kind);
    $("f-greeting").value = getText(config.greeting);
    $("f-language").value = lang;
  }

  function renderServices() {
    var list = $("services");
    list.textContent = "";
    config.services.forEach(function (svc, i) {
      if (!svc.id) { svc.id = freshId("s", config.services); }
      var li = el("li", null, "item");
      li.appendChild(head("Service " + (i + 1), function () {
        config.services.splice(i, 1);
        config.knowledge.forEach(function (a) { if (a.service === svc.id) { delete a.service; } });
        renderAll();
        changed();
      }));
      li.appendChild(field("Name", input(getText(svc.name), function (v) { setText(svc, "name", v); changed(); },
                                         renderArticles)));
      li.appendChild(field("Words callers say about it, separated by commas",
                           input(getWords(svc.words), function (v) { setWords(svc, "words", v); changed(); })));
      li.appendChild(field("Answer", area(getText(svc.answer), function (v) { setText(svc, "answer", v); changed(); })));
      li.appendChild(field("Where the answer comes from (optional, shown on the card)",
                           input(getText(svc.source), function (v) { setText(svc, "source", v); changed(); })));
      var flows = [["", "Nothing"]].concat(config.workflows.map(function (w) { return [w.id, getText(w.name) || w.id]; }));
      li.appendChild(field("After the answer, offer the request", choice(flows, svc.then || "", function (v) {
        if (v) { svc.then = v; } else { delete svc.then; }
        changed();
      })));
      list.appendChild(li);
    });
  }

  function renderArticles() {
    var list = $("articles");
    list.textContent = "";
    // An article that names no service goes under a help desk the app makes, named after the customer.
    var services = [["", "General questions (the help desk)"]].concat(config.services.map(function (s) {
      return [s.id, getText(s.name) || s.id];
    }));
    config.knowledge.forEach(function (art, i) {
      if (!art.id) { art.id = freshId("a", config.knowledge); }
      var li = el("li", null, "item");
      li.appendChild(head("Article " + (i + 1), function () {
        config.knowledge.splice(i, 1);
        renderArticles();
        changed();
      }));
      li.appendChild(field("Question or title", input(getText(art.title), function (v) { setText(art, "title", v); changed(); })));
      li.appendChild(field("Words that point to it, separated by commas",
                           input(getWords(art.words), function (v) { setWords(art, "words", v); changed(); })));
      li.appendChild(field("Context words (optional: 1 point each, never enough on their own)",
                           input(getWords(art.also), function (v) { setWords(art, "also", v); changed(); })));
      li.appendChild(field("Answer", area(getText(art.answer), function (v) { setText(art, "answer", v); changed(); })));
      if (art.service && !services.some(function (s) { return s[0] === art.service; })) { delete art.service; }
      li.appendChild(field("Under the service", choice(services, art.service || "", function (v) {
        if (v) { art.service = v; } else { delete art.service; }
        changed();
      })));
      list.appendChild(li);
    });
  }

  // The first request of the config is in the form; any others stay as they are (edit them in the JSON).
  function renderFlow() {
    var w = config.workflows[0];
    $("w-name").value = w ? getText(w.name) : "";
    $("w-asks").value = w ? (w.asks || []).map(function (a) {
      var ask = typeof a === "string" ? a : getText(a.ask);
      return (a.label ? getText(a.label) : a.id || "Detail") + ": " + ask;
    }).join("\n") : "";
    $("w-done").value = w ? getText(w.done) : "";
    $("w-prefix").value = w ? (w.prefix || "") : "";
  }
  function slugId(label, fallback, used) {
    var key = (label.toLowerCase().match(/[a-z0-9]+/g) || []).join("_").slice(0, 30) || fallback;
    while (used.indexOf(key) >= 0) { key += "_2"; }
    used.push(key);
    return key;
  }
  function editFlow() {
    var name = trim($("w-name").value), lines = $("w-asks").value.split("\n").map(trim).filter(Boolean);
    var w = config.workflows[0];
    if (!name && !lines.length && !trim($("w-done").value)) {
      if (w) {                                     // emptied: the request goes, and so does every offer of it
        config.workflows.splice(0, 1);
        config.services.concat(config.knowledge).forEach(function (t) { if (t.then === w.id) { delete t.then; } });
        renderServices();
      }
      changed();
      return;
    }
    if (!w) {
      w = { id: freshId("w", config.workflows) };
      config.workflows.unshift(w);
      if (config.services.length === 1 && !config.services[0].then) { config.services[0].then = w.id; }
    }
    setText(w, "name", name);
    var used = [];
    var asks = lines.map(function (line, i) {
      var m = /^([^:?]{1,40}):\s*(.+)$/.exec(line);
      var label = m ? trim(m[1]) : "Detail " + (i + 1);
      return { id: slugId(label, "q" + (i + 1), used), label: label, ask: m ? trim(m[2]) : line };
    });
    var before = JSON.stringify((w.asks || []).map(function (a) { return [a.id, getText(a.label), getText(a.ask)]; }));
    if (JSON.stringify(asks.map(function (a) { return [a.id, a.label, a.ask]; })) !== before) {
      w.asks = asks;
      delete w.check;                              // its blanks named the old questions: the app's own line says it back
    }
    var done = trim($("w-done").value);
    if (done) { setText(w, "done", done); } else { delete w.done; }
    var prefix = trim($("w-prefix").value).toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 6);
    if (prefix) { w.prefix = prefix; } else { delete w.prefix; }
    renderServices();
    changed();
  }

  function sayOf(item) { return getText(item && item.say !== undefined ? item.say : item); }
  function renderTry() { $("f-try").value = config.try.map(sayOf).join("\n"); }
  function editTry() {
    var before = config.try;
    config.try = $("f-try").value.split("\n").map(trim).filter(Boolean).map(function (line) {
      return before.filter(function (t) { return sayOf(t) === line; })[0] || { say: line };
    });
    changed();
  }

  function renderAll() {
    filled();
    renderTop();
    renderServices();
    renderArticles();
    renderFlow();
    renderTry();
  }

  // ---------------------------------------------------------------- questions and answers, pasted
  var STOP = {};
  ("what when where which who whom whose why how the and for are can could should would will does did was were have " +
   "has had you your yours our ours this that these those with from about into there their them they get got any " +
   "some much many more most need want please tell know may might shall not but its also than then just only very " +
   "been being my me we us it be or if so as up out do is an of to in on at by i a " +
   "क्या कब कैसे कहाँ कहां कौन है हैं था थी का की के में से को और यह वह मेरा मेरी मेरे आप हम कुछ " +
   "ಏನು ಯಾವಾಗ ಹೇಗೆ ಎಲ್ಲಿ ಯಾರು ಇದೆ ಮತ್ತು ನನ್ನ ನಿಮ್ಮ ಇದು ಅದು ಬೇಕು " +
   "என்ன எப்போது எப்படி எங்கே யார் மற்றும் என் உங்கள் இது அது").split(" ").forEach(function (w) { STOP[w] = true; });
  function wordsOf(question) {
    var out = [];
    (question.toLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu) || []).forEach(function (word) {
      if (word.length >= 3 && !STOP[word] && !/^\d+$/.test(word) && out.indexOf(word) < 0) { out.push(word); }
    });
    return out.slice(0, 6);
  }
  var Q = /^(q|question|सवाल|प्रश्न|ಪ್ರಶ್ನೆ|கேள்வி)\s*[:.)\-]\s*(.*)$/i;
  var A = /^(a|ans|answer|जवाब|उत्तर|ಉತ್ತರ|பதில்)\s*[:.)\-]\s*(.*)$/i;
  function parseFaq(text) {
    var found = [];
    text.replace(/\r/g, "").split(/\n\s*\n/).forEach(function (block) {
      var question = null, answer = [];
      block.split("\n").map(trim).filter(Boolean).forEach(function (line) {
        var q = Q.exec(line), a = A.exec(line);
        if (q && question === null) { question = trim(q[2]); }
        else if (a) { answer.push(trim(a[2])); }
        else if (question === null) { question = line; }
        else { answer.push(line); }
      });
      if (question && answer.length) {
        found.push({ title: question.replace(/[।]+$/, "").trim(), answer: answer.join(" ") });
      }
    });
    return found;
  }
  $("add-faq").addEventListener("click", function () {
    var items = parseFaq($("paste-faq").value);
    items.forEach(function (item) {
      config.knowledge.push({ id: freshId("a", config.knowledge), title: item.title, words: wordsOf(item.title),
                              answer: item.answer });
    });
    $("start-note").textContent = items.length
      ? "Added " + items.length + " article" + (items.length === 1 ? "" : "s") + " to the knowledge base. Their words came from the questions: look them over below."
      : "No question and answer found. Put a question on one line and its answer below it, with a blank line between two.";
    if (items.length) { $("paste-faq").value = ""; }
    renderArticles();
    changed();
  });

  // ---------------------------------------------------------------- check, talk, download
  function check() {
    return fetch("/api/customer/check", { method: "POST", headers: { "Content-Type": "application/json" },
                                          body: JSON.stringify({ config: payload() }) })
      .then(function (r) {
        if (!r.ok) { return { ok: false, error: r.status === 413 ? "the config is too large" : "the server said " + r.status }; }
        return r.json();
      })
      .catch(function () { return { ok: false, error: "the server cannot be reached" }; })
      .then(function (out) { showResult(out); return out; });
  }
  function showResult(out) {
    var box = $("result");
    box.hidden = false;
    box.textContent = "";
    if (!out.ok) {
      box.appendChild(el("p", "This config cannot be used yet: " + out.error, "mark-off"));
      return;
    }
    var s = out.summary;
    box.appendChild(el("p", "Ready: " + s.name.en + ". " + s.services.length + " service" + (s.services.length === 1 ? "" : "s") +
      ", " + s.articles + " article" + (s.articles === 1 ? "" : "s") + " in the knowledge base, " + s.workflows.length +
      " request" + (s.workflows.length === 1 ? "" : "s") + " taken by voice."));
    if (out.tries.length) {
      var table = el("table"), top = el("tr");
      top.appendChild(el("th", "Test question"));
      top.appendChild(el("th", "What the app does"));
      table.appendChild(top);
      out.tries.forEach(function (t) {
        var row = el("tr");
        var does = t.how === "none" ? "Nothing fits: it says it is not sure, and shows the services"
          : t.how === "tie" ? "It asks: is this about " + t.went_name + "?"
          : t.how === "weak" ? "A weak hint of " + t.went_name + ": it asks first"
          : "Goes to " + t.went_name;
        if (!t.ok) { does += ". It should go to " + t.expected + "."; }
        row.appendChild(el("td", t.say));
        row.appendChild(el("td", does, t.ok ? "" : "mark-off"));
        table.appendChild(row);
      });
      box.appendChild(table);
    }
    if (out.warnings.length) {
      box.appendChild(el("p", "To look at:"));
      var list = el("ul");
      out.warnings.forEach(function (w) { list.appendChild(el("li", w)); });
      box.appendChild(list);
    }
  }

  $("check").addEventListener("click", check);
  $("setup").addEventListener("submit", function (event) {
    event.preventDefault();
    check().then(function (out) {
      if (!out.ok) { $("result").scrollIntoView({ block: "center" }); return; }
      config = payload();
      save();
      window.location.href = "/?customer=custom";
    });
  });
  $("download").addEventListener("click", function () {
    var copy = payload();
    copy.id = (getText(copy.name).toLowerCase().match(/[a-z0-9]+/g) || ["my", "customer"]).join("-").slice(0, 40);
    var link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([JSON.stringify(copy, null, 2) + "\n"], { type: "application/json" }));
    link.download = copy.id + ".json";
    document.body.appendChild(link);
    link.click();
    link.remove();
  });
  $("clear").addEventListener("click", function () {
    try { localStorage.removeItem(KEY); } catch (e) { /* no storage */ }
    config = blank();
    renderAll();
    $("json").value = JSON.stringify(config, null, 2);
    $("result").hidden = true;
    $("start-note").textContent = "Removed from this browser.";
  });
  $("use-json").addEventListener("click", function () {
    try {
      var parsed = JSON.parse($("json").value);
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) { throw new Error("it must be one object"); }
      config = parsed;
      lang = config.language || lang;
      renderAll();
      changed();
      check();
    } catch (e) {
      showResult({ ok: false, error: "the JSON cannot be read (" + e.message + ")" });
    }
  });

  // ---------------------------------------------------------------- wiring
  [["f-name", "name"], ["f-kind", "kind"], ["f-greeting", "greeting"]].forEach(function (pair) {
    $(pair[0]).addEventListener("input", function () { setText(config, pair[1], this.value); changed(); });
  });
  $("f-language").addEventListener("change", function () {
    lang = this.value;
    if (!multi(config.name)) { config.language = lang; changed(); }   // a customer written in one language
    renderAll();
  });
  ["w-name", "w-asks", "w-done", "w-prefix"].forEach(function (id) { $(id).addEventListener("input", editFlow); });
  $("f-try").addEventListener("input", editTry);
  $("add-service").addEventListener("click", function () {
    config.services.push({ id: freshId("s", config.services), name: "", words: [], answer: "" });
    renderAll();
    changed();
  });
  $("add-article").addEventListener("click", function () {
    config.knowledge.push({ id: freshId("a", config.knowledge), title: "", words: [], answer: "" });
    renderArticles();
    changed();
  });
  $("start-from").querySelector('[data-start="blank"]').addEventListener("click", function () {
    lang = $("f-language").value;
    config = blank();
    renderAll();
    changed();
    $("result").hidden = true;
    $("start-note").textContent = "A blank customer, written in the language chosen below.";
  });

  // The demo customers, to start from one of them.
  fetch("/api/ui").then(function (r) { return r.json(); }).then(function (data) {
    (data.customers || []).forEach(function (c) {
      if (c.id === "krishi") { return; }
      var b = el("button", c.name.en, "small");
      b.type = "button";
      b.addEventListener("click", function () {
        fetch("/api/customer?id=" + encodeURIComponent(c.id)).then(function (r) { return r.json(); }).then(function (raw) {
          config = JSON.parse(JSON.stringify(raw));
          delete config.id;
          lang = "en";
          renderAll();
          changed();
          $("result").hidden = true;
          $("start-note").textContent = "Started from " + c.name.en + ", a made-up demo customer. Its text is in all four " +
            "languages: the form shows the one chosen below, and an edit changes that language only.";
        });
      });
      $("start-from").appendChild(b);
    });
  }).catch(function () { /* the blank start is still there */ });

  config = stored() || blank();
  lang = config.language || "en";
  renderAll();
  $("json").value = JSON.stringify(config, null, 2);
})();
