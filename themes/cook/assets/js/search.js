// cook 홈 검색 · 태그 필터. Hugo 가 만든 index.json 을 읽어 결과 카드를 그린다. 의존성 없음.
(function () {
  var box = document.querySelector(".search[data-index]");
  if (!box || !box.dataset.index) return;
  var input = box.querySelector(".search-input");
  var chips = box.querySelectorAll(".tag-chip");
  var status = box.querySelector(".search-status");
  var results = box.querySelector(".search-results");
  var defaults = document.querySelectorAll(".home-default");
  var items = [];
  var tag = null;

  function norm(s) { return String(s || "").toLowerCase().replace(/\s+/g, ""); }

  function card(item) {
    var li = document.createElement("li");
    var article = document.createElement("article");
    article.className = "recipe-card";
    var a = document.createElement("a");
    a.href = item.url;
    var frame = document.createElement("div");
    frame.className = "thumb-frame";
    if (item.image) {
      var img = document.createElement("img");
      img.className = "thumb"; img.src = item.image; img.alt = ""; img.loading = "lazy";
      frame.appendChild(img);
    } else {
      var ph = document.createElement("span");
      ph.className = "thumb-placeholder"; ph.setAttribute("aria-hidden", "true");
      ph.textContent = Array.from(item.title)[0] || "";
      frame.appendChild(ph);
    }
    var title = document.createElement("h2");  // 검색 중엔 대표 기사(h1)가 숨으므로 결과 제목은 h2
    title.className = "card-title";
    title.textContent = item.title;
    a.appendChild(frame); a.appendChild(title);
    if (item.description) {
      var p = document.createElement("p");
      p.textContent = item.description;
      a.appendChild(p);
    }
    article.appendChild(a); li.appendChild(article);
    return li;
  }

  function apply() {
    var q = norm(input.value);
    var active = q || tag;
    defaults.forEach(function (el) { el.hidden = !!active; });
    results.hidden = !active;
    results.textContent = "";
    if (!active) { status.textContent = ""; return; }
    var hits = items.filter(function (it) {
      if (tag && it.tags.indexOf(tag) === -1) return false;
      if (!q) return true;
      return norm([it.title, it.description, it.tags.join(" "), it.ingredients.join(" ")].join(" ")).indexOf(q) !== -1;
    });
    hits.forEach(function (it) { results.appendChild(card(it)); });
    status.textContent = hits.length
      ? hits.length + "개 레시피"
      : "맞는 레시피가 없어요. 다른 재료나 태그로 찾아보세요.";
  }

  fetch(box.dataset.index)
    .then(function (r) { return r.json(); })
    .then(function (data) {
      items = data.map(function (it) {
        it.tags = it.tags || []; it.ingredients = it.ingredients || [];
        return it;
      });
      box.hidden = false;
      input.addEventListener("input", apply);
      chips.forEach(function (chip) {
        chip.addEventListener("click", function () {
          var on = chip.getAttribute("aria-pressed") !== "true";
          chips.forEach(function (c) { c.setAttribute("aria-pressed", "false"); });
          chip.setAttribute("aria-pressed", String(on));
          tag = on ? chip.dataset.tag : null;
          apply();
        });
      });
    })
    .catch(function () { /* 색인을 못 읽으면 검색창을 숨긴 채 기본 홈을 유지 */ });
})();
