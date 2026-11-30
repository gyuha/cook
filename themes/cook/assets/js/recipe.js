// cook 레시피 페이지: 인분 조절 · 재료 체크 저장 · 조리 모드. 의존성 없음.
(function () {
  var recipe = document.querySelector(".recipe[data-servings]");
  if (!recipe) return;
  var base = parseInt(recipe.dataset.servings, 10) || 1;
  var key = "cook:checks:" + location.pathname;

  // 수치 토큰: 혼합 분수 "1 1/2", 분수 "1/2", 소수 "1.5", 정수 "2"
  var NUM = /(\d+)\s+(\d+)\/(\d+)|(\d+)\/(\d+)|\d+(?:\.\d+)?/g;
  var METRIC = /^\s*(kg|g|ml|mL|cc|L)/;  // 계량 단위 앞 숫자는 분수 대신 소수
  var NICE = [[1 / 4, "1/4"], [1 / 3, "1/3"], [1 / 2, "1/2"], [2 / 3, "2/3"], [3 / 4, "3/4"]];

  function toNumber(m) {
    if (m[1]) return +m[1] + m[2] / m[3];
    if (m[4]) return m[4] / m[5];
    return parseFloat(m[0]);
  }
  function format(n, metric) {
    if (metric) return String(Math.round(n * 10) / 10);
    var whole = Math.floor(n + 1e-9), frac = n - whole;
    if (frac < 0.02) return String(whole);
    for (var i = 0; i < NICE.length; i++) {
      if (Math.abs(frac - NICE[i][0]) < 0.02) return (whole ? whole + " " : "") + NICE[i][1];
    }
    return String(Math.round(n * 10) / 10);
  }
  function scale(text, ratio) {
    return text.replace(NUM, function () {
      var a = arguments, end = a[a.length - 2] + a[0].length;
      return format(toNumber(a) * ratio, METRIC.test(text.slice(end)));
    });
  }

  // 인분 조절
  var tools = recipe.querySelector(".servings-tools");
  var output = recipe.querySelector(".servings-value");
  var amounts = recipe.querySelectorAll(".ingredient .amount-value[data-amount]");
  var servings = base;
  function render() {
    output.textContent = servings;
    amounts.forEach(function (el) { el.textContent = scale(el.dataset.amount, servings / base); });
  }
  if (tools && output) {
    tools.hidden = false;
    tools.addEventListener("click", function (e) {
      var step = e.target.closest("[data-step]");
      if (!step) return;
      servings = Math.max(1, servings + parseInt(step.dataset.step, 10));
      render();
    });
  }

  // 재료 체크 저장
  var boxes = recipe.querySelectorAll(".ingredient input[type=checkbox]");
  var saved = [];
  try { saved = JSON.parse(localStorage.getItem(key) || "[]"); } catch (e) { saved = []; }
  boxes.forEach(function (box, i) {
    box.checked = saved.indexOf(i) !== -1;
    box.addEventListener("change", function () {
      var on = [];
      boxes.forEach(function (b, j) { if (b.checked) on.push(j); });
      try { localStorage.setItem(key, JSON.stringify(on)); } catch (e) { /* 저장 불가: 체크만 유지 */ }
    });
  });

  // 조리 모드: 글자를 키우고, 지원되면 화면 꺼짐을 막는다
  var cook = recipe.querySelector(".cook-mode-toggle");
  var lock = null;
  if (cook) {
    cook.hidden = false;
    cook.addEventListener("click", function () {
      var on = cook.getAttribute("aria-pressed") !== "true";
      cook.setAttribute("aria-pressed", String(on));
      document.body.classList.toggle("cook-mode", on);
      if (on && navigator.wakeLock) {
        navigator.wakeLock.request("screen").then(function (l) { lock = l; }, function () { lock = null; });
      } else if (!on && lock) {
        lock.release(); lock = null;
      }
    });
  }
})();
