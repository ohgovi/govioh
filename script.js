// Renders art/music lists, single art pages, song pages and the moon page.
// Data comes from data/art.js, data/music.js and data/videos.js (built by scripts/build_site.py).
(function () {
  var ART = window.ART || {};
  var MUSIC = window.MUSIC || {};
  var VIDEOS = window.VIDEOS || {};
  var root = document.body.getAttribute("data-root") || "";

  function itemsOf(group, cat) { return group[cat] && Array.isArray(group[cat].items) ? group[cat].items : []; }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function link(href, text, cls) {
    var a = el("a", cls, text);
    a.href = href;
    return a;
  }
  function artUrl(cat, slug) { return "item.html?c=" + encodeURIComponent(cat) + "&id=" + encodeURIComponent(slug); }
  function shuffled(list) {
    for (var k = list.length - 1; k > 0; k--) {
      var j = Math.floor(Math.random() * (k + 1));
      var t = list[k]; list[k] = list[j]; list[j] = t;
    }
    return list;
  }
  function flatten(group) {
    var all = [];
    Object.keys(group).forEach(function (c) { itemsOf(group, c).forEach(function (it) { all.push(it); }); });
    return all;
  }
  function onShuffle() {
    var b = document.getElementById("shuffle");
    if (b) b.addEventListener("click", function () { location.reload(); });
  }
  function emptyBox() { return el("div", "empty", "Nothing here yet."); }

  // ---------- category page (data-cat on <body>) ----------
  var catId = document.body.getAttribute("data-cat");

  var tracks = document.getElementById("tracks");
  if (tracks) {
    var songs;
    if (catId === "all-music") { songs = shuffled(flatten(MUSIC)); onShuffle(); }
    else if (catId === "all-videos") { songs = shuffled(flatten(VIDEOS)); onShuffle(); }
    else {
      songs = itemsOf(MUSIC, catId);
      if (!songs.length) songs = itemsOf(VIDEOS, catId);
    }
    if (!songs.length) tracks.parentNode.appendChild(emptyBox());
    songs.forEach(function (it) {
      var li = el("li");
      li.appendChild(link(it.url, it.title || "Untitled"));
      if (it.note) li.appendChild(el("span", "music-note", it.note));
      tracks.appendChild(li);
    });
  }

  // "Show all" for Words: every entry in a new random order each visit
  var shuffledPosts = document.getElementById("shuffled-posts");
  if (shuffledPosts) {
    var posts = shuffled((Array.isArray(window.POSTS) ? window.POSTS : []).slice());
    if (!posts.length) shuffledPosts.parentNode.appendChild(emptyBox());
    posts.forEach(function (p) {
      var li = el("li");
      li.appendChild(link("words/" + encodeURIComponent(p.slug) + ".html", p.title || "Untitled"));
      if (p.date) li.appendChild(el("span", "date", p.date));
      shuffledPosts.appendChild(li);
    });
    onShuffle();
  }

  var art = document.getElementById("art");
  if (art) {
    // "Show all" page (data-cat="all"): every piece from every category, in a new random order each visit
    var pieces = [];
    if (catId === "all" || catId === "all-ai") {
      Object.keys(ART).forEach(function (c) {
        if (catId === "all-ai" && ART[c].parent !== "ai") return;
        itemsOf(ART, c).forEach(function (it) { pieces.push({ cat: c, it: it }); });
      });
      for (var k = pieces.length - 1; k > 0; k--) {
        var j = Math.floor(Math.random() * (k + 1));
        var tmp = pieces[k]; pieces[k] = pieces[j]; pieces[j] = tmp;
      }
      var shuffle = document.getElementById("shuffle");
      if (shuffle) shuffle.addEventListener("click", function () { location.reload(); });
    } else {
      itemsOf(ART, catId).forEach(function (it) { pieces.push({ cat: catId, it: it }); });
    }
    if (!pieces.length) art.appendChild(emptyBox());
    pieces.forEach(function (p) {
      var it = p.it;
      var fig = el("figure");
      var a = link(artUrl(p.cat, it.slug));
      var img = el("img");
      img.src = it.image; img.alt = it.title || "Artwork"; img.loading = "lazy";
      a.appendChild(img);
      fig.appendChild(a);
      var cap = el("figcaption");
      cap.appendChild(link(artUrl(p.cat, it.slug), it.title || "Untitled"));
      if (it.caption) cap.appendChild(document.createTextNode(" \u2014 " + it.caption));
      fig.appendChild(cap);
      art.appendChild(fig);
    });
    artToggle(art);
  }

  function indexOf(list, slug) {
    for (var i = 0; i < list.length; i++) if (list[i].slug === slug) return i;
    return -1;
  }
  function pager(total, n, href) {
    var nav = el("div", "item-nav");
    nav.appendChild(link(href((n - 1 + total) % total), "< Prev", "btn"));
    nav.appendChild(el("span", "", (n + 1) + " / " + total));
    nav.appendChild(link(href((n + 1) % total), "Next >", "btn"));
    return nav;
  }

  // ---------- single art page: item.html?c=moods&id=NAME ----------
  var holder = document.getElementById("item");
  if (holder) renderArt(holder);

  function renderArt(main) {
    var q = new URLSearchParams(location.search);
    var cat = q.get("c") || "";
    var list = itemsOf(ART, cat);
    var n = indexOf(list, q.get("id"));
    var it = list[n];
    var crumbs = document.getElementById("crumbs");
    crumbs.appendChild(link("index.html", "Home"));
    if (!it) { main.appendChild(el("h1", "", "Not found")); main.appendChild(emptyBox()); return; }

    var catTitle = ART[cat].title;
    document.body.setAttribute("data-leaf", "a-" + cat + "-" + it.slug);
    document.title = it.title + " \u00b7 " + catTitle + " \u00b7 Govi Oh";
    var trail = [["Art", "art.html"]];
    if (ART[cat].parent) trail.push([ART[ART[cat].parent] ? ART[ART[cat].parent].title : "AI", ART[cat].parent + ".html"]);
    trail.push([catTitle, cat + ".html"]);
    trail.forEach(function (t) {
      crumbs.appendChild(document.createTextNode(" / "));
      crumbs.appendChild(link(t[1], t[0]));
    });
    crumbs.appendChild(document.createTextNode(" / " + it.title));

    main.appendChild(el("h1", "", it.title));
    var fig = el("figure", "single");
    var img = el("img");
    img.src = it.image; img.alt = it.title;
    fig.appendChild(img);
    if (it.caption) fig.appendChild(el("figcaption", "", it.caption));
    main.appendChild(fig);
    main.appendChild(pager(list.length, n, function (i) { return artUrl(cat, list[i].slug); }));
    var back = el("p", "back");
    back.appendChild(link(cat + ".html", "\u2190 All " + catTitle.toLowerCase()));
    main.appendChild(back);
  }

  // ---------- song pages: music/<category>/<name>.html ----------
  var songCat = document.body.getAttribute("data-song");
  if (songCat) renderSong(songCat, MUSIC, "m-", "Music");
  var videoCat = document.body.getAttribute("data-video");
  if (videoCat) renderSong(videoCat, VIDEOS, "v-", "Videos");

  function renderSong(cat, group, prefix, fallbackTitle) {
    var slug = decodeURIComponent(location.pathname.split("/").pop().replace(/\.html$/, ""));
    var h1 = document.querySelector("main h1");
    var title = h1 ? h1.textContent.trim() : slug;
    document.body.setAttribute("data-leaf", prefix + cat + "-" + slug);
    document.title = title + " \u00b7 " + ((group[cat] && group[cat].title) || fallbackTitle) + " \u00b7 Govi Oh";
    var crumbs = document.querySelector(".crumbs");
    if (crumbs) crumbs.appendChild(document.createTextNode(" / " + title));
    document.querySelectorAll("[data-youtube]").forEach(youtube);
    document.querySelectorAll("[data-instagram]").forEach(instagram);
    var list = itemsOf(group, cat);
    var n = indexOf(list, slug);
    var spot = document.getElementById("song-nav");
    if (spot && n >= 0 && list.length > 1) {
      spot.parentNode.replaceChild(pager(list.length, n, function (i) { return root + list[i].url; }), spot);
    }
  }

  // Click-to-play YouTube preview (thumbnail first, the player loads on click)
  function youtube(box) {
    var m = (box.getAttribute("data-youtube") || "").match(/(?:youtu\.be\/|[?&]v=|embed\/|shorts\/|live\/)([\w-]{11})(?![\w-])/);
    if (!m) { box.className = "yt empty"; box.textContent = "Add a YouTube link to show the preview here."; return; }
    var id = m[1];
    var btn = el("button", "yt-thumb");
    btn.type = "button";
    btn.setAttribute("aria-label", "Play video");
    btn.setAttribute("data-testid", "youtube-preview");
    btn.style.backgroundImage = "url(https://i.ytimg.com/vi/" + id + "/hqdefault.jpg)";
    btn.appendChild(el("span", "yt-play", "\u25B6 Play"));
    btn.addEventListener("click", function () {
      var f = el("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1";
      f.title = "YouTube video";
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      box.replaceChild(f, btn);
    });
    box.appendChild(btn);
  }

  // Instagram reel player, shown directly on the page
  function instagram(box) {
    var m = (box.getAttribute("data-instagram") || "").match(/instagram\.com\/(?:reel|reels|p)\/([\w-]+)/);
    if (!m) { box.className = "ig empty"; box.textContent = "Add an Instagram link to show the reel here."; return; }
    var id = m[1];
    var f = el("iframe");
    f.src = "https://www.instagram.com/reel/" + id + "/embed/";
    f.title = "Instagram reel";
    f.setAttribute("scrolling", "no");
    f.setAttribute("data-testid", "instagram-embed");
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    box.appendChild(f);
  }

  // ---------- list / carousel toggle for art pages ----------
  function artToggle(box) {
    var figs = box.querySelectorAll("figure");
    var buttons = document.querySelectorAll(".viewtoggle [data-view]");
    var nav = el("div", "carousel-nav");
    nav.hidden = true;
    nav.innerHTML = '<button class="btn" type="button" data-dir="-1">&lt; Prev</button><span></span><button class="btn" type="button" data-dir="1">Next &gt;</button>';
    box.parentNode.insertBefore(nav, box.nextSibling);
    var count = nav.querySelector("span");
    var i = 0;
    function show() {
      figs.forEach(function (f, k) { f.classList.toggle("active", k === i); });
      count.textContent = (i + 1) + " / " + figs.length;
    }
    function setView(v) {
      var carousel = v === "carousel" && figs.length > 0;
      box.className = "art " + (carousel ? "carousel" : "list");
      nav.hidden = !carousel;
      buttons.forEach(function (b) { b.classList.toggle("on", b.dataset.view === (carousel ? "carousel" : "list")); });
      if (carousel) show();
      try { localStorage.setItem("artView", v); } catch (e) {}
    }
    buttons.forEach(function (b) { b.addEventListener("click", function () { setView(b.dataset.view); }); });
    nav.addEventListener("click", function (e) {
      var d = e.target.getAttribute("data-dir");
      if (!d || !figs.length) return;
      i = (i + Number(d) + figs.length) % figs.length;
      show();
    });
    document.addEventListener("keydown", function (e) {
      if (nav.hidden || !figs.length) return;
      if (e.key === "ArrowRight") { i = (i + 1) % figs.length; show(); }
      if (e.key === "ArrowLeft") { i = (i - 1 + figs.length) % figs.length; show(); }
    });
    var saved = null;
    try { saved = localStorage.getItem("artView"); } catch (e) {}
    if (saved === "carousel") setView("carousel");
  }

  // ---------- most recent moon sighting ----------
  var moon = document.getElementById("moon-image");
  if (moon) {
    fetch("assets/moon/latest.json?t=" + Date.now())
      .then(function (r) { if (!r.ok) throw new Error("none"); return r.json(); })
      .then(function (d) {
        if (!d || !d.image) throw new Error("none");
        moon.src = d.image + "?v=" + encodeURIComponent(d.uploadedAt || "");
        moon.hidden = false;
        var when = new Date(d.uploadedAt);
        if (!isNaN(when)) {
          document.getElementById("moon-meta").textContent =
            "Date & time: " + when.toLocaleString(undefined, { dateStyle: "long", timeStyle: "short" });
        }
      })
      .catch(function () { document.getElementById("moon-empty").hidden = false; });
  }
})();
