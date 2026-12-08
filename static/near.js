/* Krishi Voice: the buyer's page. Sellers within a short walk, each as the seller said it.

   The page asks the phone where it is, sends that to the server for the distances, and shows the list. The
   place is kept in this page while it is open and nowhere else: not in storage, not in the address. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var CODES = ["kn", "hi", "ta", "en"];
  var EVERY_MS = 15000;
  var page = { lang: "en", ui: null, lead: null, place: null, last: null, timer: null, typing: null };

  function t(key) { return page.ui && page.ui[key] ? (page.ui[key][page.lang] || page.ui[key].en) : ""; }
  function pick(line) { return line ? (line[page.lang] || line.en || "") : ""; }
  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text) { node.textContent = text; }
    if (cls) { node.className = cls; }
    return node;
  }

  // The language: the one in the address, else the browser's if it is Kannada, Hindi or Tamil, else English.
  function firstLanguage() {
    var asked = /[?&]lang=([a-z]{2})/.exec(location.search);
    if (asked && CODES.indexOf(asked[1]) >= 0) { return asked[1]; }
    var own = (navigator.language || "").slice(0, 2).toLowerCase();
    return own === "kn" || own === "hi" || own === "ta" ? own : "en";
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
    ((reply && reply.sellers) || []).forEach(function (seller) {
      var li = el("li");
      li.appendChild(el("p", pick(seller.item), "item"));
      li.appendChild(el("p", pick(seller.price), "price"));
      li.appendChild(el("p", pick(seller.away) + (seller.rough ? ". " + t("near_rough") : ""), "away"));
      li.appendChild(el("p", pick(seller.listed), "listed"));
      var walk = el("a", t("near_walk"));
      walk.href = seller.walk;
      walk.target = "_blank";
      walk.rel = "noopener";
      li.appendChild(walk);
      list.appendChild(li);
    });
  }

  function ask() {
    if (!page.place) { return; }
    fetch("/api/near", { method: "POST", headers: { "Content-Type": "application/json" },
                         body: JSON.stringify({ lat: page.place.lat, lon: page.place.lon,
                                                text: $("near-text").value }) })
      .then(function (r) { if (!r.ok) { throw new Error("status " + r.status); } return r.json(); })
      .then(function (reply) { page.last = reply; notice(null); paint(); })
      .catch(function () { notice("near_down"); });
  }

  function find() {
    if (!navigator.geolocation) { notice("near_no_place"); return; }
    navigator.geolocation.getCurrentPosition(function (found) {
      page.place = { lat: found.coords.latitude, lon: found.coords.longitude };
      ask();
      clearInterval(page.timer);
      page.timer = setInterval(ask, EVERY_MS);
    }, function () { notice("near_no_place"); }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 30000 });
  }

  $("near-find").addEventListener("click", find);
  $("near-text").addEventListener("input", function () {          // typed, or dictated with Wispr Flow
    clearTimeout(page.typing);
    page.typing = setTimeout(ask, 600);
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
