/* Krishi Voice: the buyer's page. Sellers within a short walk, each as the seller said it.

   The page asks the phone where it is, sends that to the server for the distances, and shows the list. The
   place is kept in this page while it is open and nowhere else: not in storage, not in the address. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var CODES = ["kn", "hi", "ta", "te", "ml", "mr", "en"];
  var EVERY_MS = 15000;
  var page = { lang: "en", ui: null, lead: null, place: null, last: null, timer: null, typing: null,
               asks: {},              // this buyer's requests and codes, by listing; kept while the page is open
               amounts: {}, askTimer: null };   // what was typed for "how much", by listing

  function t(key) { return page.ui && page.ui[key] ? (page.ui[key][page.lang] || page.ui[key].en) : ""; }
  function pick(line) { return line ? (line[page.lang] || line.en || "") : ""; }
  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text) { node.textContent = text; }
    if (cls) { node.className = cls; }
    return node;
  }
  function send(path, body) {
    return fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { if (!r.ok) { throw new Error("status " + r.status); } return r.json(); });
  }

  // The language: the one in the address, else the browser's if it is Kannada, Hindi or Tamil, else English.
  function firstLanguage() {
    var asked = /[?&]lang=([a-z]{2})/.exec(location.search);
    if (asked && CODES.indexOf(asked[1]) >= 0) { return asked[1]; }
    var own = (navigator.language || "").slice(0, 2).toLowerCase();
    return own === "kn" || own === "hi" || own === "ta" || own === "te" || own === "ml" || own === "mr" ? own : "en";
  }

  function paintLabels() {
    document.documentElement.lang = page.lang;
    Array.prototype.forEach.call($("near-lang").children, function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.lang === page.lang));
    });
    if (!page.ui) { return; }
    document.title = t("near_title") + " | Krishi Voice";
    $("near-title").textContent = t("near_title");
    $("near-find").textContent = t("near_find");
    $("near-looking").textContent = t("near_looking");
    $("near-note").textContent = t("near_note");
    $("near-sell").textContent = t("near_sell");
    $("near-sell").href = "/?lang=" + page.lang;
    paint();
  }

  function notice(key) {
    $("near-notice").hidden = !key;
    $("near-notice").textContent = key ? t(key) : "";
  }

  function paint() {
    var reply = page.last;
    var list = $("near-list");
    list.textContent = "";
    $("near-lead").textContent = pick(reply ? reply.lead : page.lead);
    $("near-none").hidden = !(reply && reply.none);
    $("near-none").textContent = reply && reply.none ? pick(reply.none) : "";
    $("near-unknown").hidden = !(reply && reply.unknown);
    $("near-unknown").textContent = reply && reply.unknown ? pick(reply.unknown) : "";
    var shown = {};
    ((reply && reply.sellers) || []).forEach(function (seller) {
      var li = el("li");
      shown[seller.id] = true;
      li.appendChild(el("p", pick(seller.item), "item"));
      li.appendChild(el("p", pick(seller.price), "price"));
      li.appendChild(el("p", pick(seller.away) + (seller.rough ? ". " + t("near_rough") : ""), "away"));
      li.appendChild(el("p", pick(seller.listed), "listed"));
      var acts = el("div", null, "acts");
      var walk = el("a", t("near_walk"), "walk");
      walk.href = seller.walk;
      walk.target = "_blank";
      walk.rel = "noopener";
      acts.appendChild(walk);
      if (!page.asks[seller.id]) {
        var amount = el("input", null, "amount");            // typed or dictated: "5", "5 kilos"
        amount.type = "text";
        amount.maxLength = 20;
        amount.autocomplete = "off";
        amount.placeholder = t("near_amount") + (seller.unit ? " (" + pick(seller.unit).replace(/^1\s*/, "") + ")" : "");
        amount.setAttribute("aria-label", t("near_amount"));
        amount.value = page.amounts[seller.id] || "";
        amount.addEventListener("input", function () { page.amounts[seller.id] = amount.value; });
        li.appendChild(amount);
        acts.appendChild(button(t("near_keep"), "keep", function () { request(seller.id, "self"); }));
        acts.appendChild(button(t("near_send"), "send", function () { request(seller.id, "sent"); }));
      }
      li.appendChild(acts);
      if (page.asks[seller.id]) { li.appendChild(codePanel(seller.id)); }
      list.appendChild(li);
    });
    // A code for a seller who is not in the list just now (the box above may be filtering) stays in view.
    var codes = $("near-codes");
    codes.textContent = "";
    Object.keys(page.asks).forEach(function (id) {
      if (shown[id]) { return; }
      var box = el("div", null, "kept");
      box.appendChild(el("p", pick(page.asks[id].item), "item"));
      box.appendChild(codePanel(id));
      codes.appendChild(box);
    });
  }

  function button(text, cls, press) {
    var b = el("button", text, cls);
    b.type = "button";
    b.addEventListener("click", press);
    return b;
  }

  // The buyer's code for one seller: what to say, a note for someone who is sent, and what happened.
  function codePanel(id) {
    var mine = page.asks[id];
    var box = el("div", null, "ask");
    if (mine.state !== "agreed") {                        // asked: no code until the seller says yes
      box.className = "ask waiting";
      box.appendChild(el("p", pick(mine.told), "told"));
      if (mine.outcome) { box.appendChild(el("p", pick(mine.say), "done")); return box; }
      var stop = el("div", null, "ends");
      stop.appendChild(button(t("near_cancel"), "cancel", function () { settle(id, "cancelled"); }));
      box.appendChild(stop);
      box.appendChild(el("p", t("near_private"), "private"));
      return box;
    }
    if (mine.wants) { box.appendChild(el("p", pick(mine.item) + ", " + pick(mine.wants), "wants")); }
    var code = el("p", mine.code, "code");
    code.setAttribute("aria-label", mine.code.split("").join(" "));
    box.appendChild(code);
    box.appendChild(el("p", pick(mine.told), "told"));
    if (mine.outcome) {
      box.appendChild(el("p", pick(mine.say), "done"));
      return box;
    }
    if (mine.note) {
      var note = el("textarea", null, "note");
      note.readOnly = true;
      note.rows = 5;
      note.value = pick(mine.note);
      box.appendChild(note);
      var copy = button(t(mine.copied ? "near_copied" : "near_copy"), "copy", function () {
        var done = function () { mine.copied = true; copy.textContent = t("near_copied"); };
        if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(note.value).then(done, function () { note.select(); }); }
        else { note.select(); }
      });
      box.appendChild(copy);
      box.appendChild(el("p", t("near_rider_note"), "rider"));
    }
    var ends = el("div", null, "ends");
    ends.appendChild(button(t("near_taken"), "taken", function () { settle(id, "taken"); }));
    ends.appendChild(button(t("near_refused"), "refused", function () { settle(id, "refused"); }));
    ends.appendChild(button(t("near_cancel"), "cancel", function () { settle(id, "cancelled"); }));
    box.appendChild(ends);
    box.appendChild(el("p", t("near_private"), "private"));
    return box;
  }

  // Ask one seller to keep the item, with how much if the buyer said. The seller's phone reads the request
  // out and the seller says yes or no. The code comes only with the yes. No name and no number is sent; the
  // place is sent once so that the seller can be told roughly how far away the buyer is.
  var WAIT_MS = 3000;
  function request(id, how) {
    var body = { listing: id, how: how, amount: page.amounts[id] || "" };
    if (page.place) { body.lat = page.place.lat; body.lon = page.place.lon; }
    send("/api/ask", body).then(function (reply) {
      if (reply.ok) { page.asks[id] = reply; notice(null); watchAsks(); }
      else { says(reply.say); }
      paint();
    }).catch(function () { notice("near_down"); });
  }

  // While a request waits for the seller's word, ask the server every few seconds what the seller said.
  function watchAsks() {
    if (page.askTimer) { return; }
    page.askTimer = setInterval(function () {
      var waiting = Object.keys(page.asks).filter(function (id) {
        return page.asks[id].state === "asked" && !page.asks[id].outcome;
      });
      if (!waiting.length) { clearInterval(page.askTimer); page.askTimer = null; return; }
      waiting.forEach(function (id) {
        send("/api/ask/status", { key: page.asks[id].key }).then(function (reply) {
          if (!page.asks[id]) { return; }
          if (!reply.ok) { says(reply.say); delete page.asks[id]; paint(); return; }
          if (reply.state === "asked") { return; }
          if (reply.state === "declined") { says(reply.told); delete page.asks[id]; }   // the buyer may ask again
          else { page.asks[id] = reply; notice(null); }
          paint();
        }).catch(function () { /* the next round asks again */ });
      });
    }, WAIT_MS);
  }

  function settle(id, outcome) {
    var mine = page.asks[id];
    send("/api/ask/done", { key: mine.key, outcome: outcome }).then(function (reply) {
      mine.outcome = reply.ok ? reply.outcome : "gone";
      mine.say = reply.say;
      paint();
    }).catch(function () { notice("near_down"); });
  }

  function says(line) {                                  // a line from the server, in the page's language
    $("near-notice").hidden = !line;
    $("near-notice").textContent = pick(line);
  }

  function refresh() {
    if (!page.place) { return; }
    send("/api/near", { lat: page.place.lat, lon: page.place.lon, text: $("near-text").value })
      .then(function (reply) {
        page.last = reply;
        var typing = document.activeElement && document.activeElement.className === "amount";
        if (!typing) { notice(null); paint(); }            // the list is not redrawn under a buyer who is typing
      })
      .catch(function () { notice("near_down"); });
  }

  function find() {
    if (!navigator.geolocation) { notice("near_no_place"); return; }
    navigator.geolocation.getCurrentPosition(function (found) {
      page.place = { lat: found.coords.latitude, lon: found.coords.longitude };
      refresh();
      clearInterval(page.timer);
      page.timer = setInterval(refresh, EVERY_MS);
    }, function () { notice("near_no_place"); }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 30000 });
  }

  $("near-find").addEventListener("click", find);
  $("near-text").addEventListener("input", function () {          // typed, or dictated with Wispr Flow
    clearTimeout(page.typing);
    page.typing = setTimeout(refresh, 600);
  });
  Array.prototype.forEach.call($("near-lang").children, function (b) {
    b.addEventListener("click", function () { page.lang = b.dataset.lang; paintLabels(); });
  });

  page.lang = firstLanguage();
  paintLabels();
  fetch("/api/ui").then(function (r) { return r.json(); }).then(function (data) {
    page.ui = data.ui;
    page.lead = data.stall && data.stall.lead;
    paintLabels();
  }).catch(function () { /* the English labels in the page stay */ });
})();
