/* Insere cabeçalho/rodapé corrente em cada página e numera questões. */
(function () {
  var b = document.body;
  var vol = b.getAttribute("data-vol") || "";
  var tit = b.getAttribute("data-titulo") || "";
  document.querySelectorAll(".page:not(.cover)").forEach(function (p) {
    if (p.querySelector(".run-head")) return;
    var h = document.createElement("header");
    h.className = "run-head";
    h.innerHTML = '<span class="brand"><i></i>AprendeMed · Resumos</span><span>Resumo ' + vol + " · <b>" + tit + "</b></span>";
    var f = document.createElement("footer");
    f.className = "run-foot";
    var comprador = b.getAttribute("data-comprador");
    var licenca = comprador
      ? "Licenciado para <b>" + comprador + "</b> · uso individual · proibido copiar ou redistribuir · © 2026 AprendeMed"
      : "Licença de uso individual · é proibido copiar, revender ou redistribuir · © 2026 AprendeMed";
    f.innerHTML = "<span>" + licenca + "</span><span class=\"pg\"></span>";
    p.insertBefore(h, p.firstChild);
    p.appendChild(f);
  });
  var n = 0;
  document.querySelectorAll(".q:not(.caso) .st").forEach(function (s) { s.setAttribute("data-n", ++n); });
  n = 0;
  document.querySelectorAll(".gab:not(.caso)").forEach(function (s) { s.setAttribute("data-n", ++n); });
  document.querySelectorAll(".q ol").forEach(function (ol) {
    var L = "ABCDE";
    ol.querySelectorAll("li").forEach(function (li, i) { li.setAttribute("data-l", L[i]); });
  });
})();
