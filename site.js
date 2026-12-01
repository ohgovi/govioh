// Shared: dark mode + "Anything" button
(function () {
  var root = document.documentElement;
  function get() { try { return localStorage.getItem("theme"); } catch (e) { return null; } }
  function set(t) { try { localStorage.setItem("theme", t); } catch (e) {} }
  function apply(t) {
    if (t === "dark") root.setAttribute("data-theme", "dark");
    else root.removeAttribute("data-theme");
  }
  apply(get()); // runs in <head>, so there is no flash of the wrong theme

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.getElementById("theme-toggle");
    if (btn) {
      var label = function () {
        btn.textContent = root.getAttribute("data-theme") === "dark" ? "Light mode" : "Dark mode";
      };
      label();
      btn.addEventListener("click", function () {
        var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        apply(next);
        set(next);
        label();
      });
    }

    // On single items reached through "Anything", keep offering another random jump
    var leaf = document.body.getAttribute("data-leaf");
    var base = document.body.getAttribute("data-root") || "";
    if (leaf && /[?&]anything(&|=|$)/.test(location.search)) {
      var slot = document.createElement("div");
      slot.className = "anything-slot";
      slot.innerHTML = '<a class="btn" data-testid="anything-again-btn" href="' + base + 'anything.html?from=' + encodeURIComponent(leaf) + '">Anything</a>';
      var footer = document.querySelector("footer");
      document.body.insertBefore(slot, footer);
    }
  });
})();
