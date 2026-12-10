#!/usr/bin/env python3
# Builds the site from the upload folders:
#   blog-uploads/*.txt         -> words.html, words/<name>.html, words/posts.js
#   art-uploads/<category>/    -> data/art.js   (an image + a .txt with the same name)
#   music/<category>/*.html    -> data/music.js (one hand-edited page per song)
#   videos/<category>/*.html   -> data/videos.js (one hand-edited page per video)
import datetime
import html
import json
import os
import pathlib
import re
import subprocess
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / "templates"
DATA = ROOT / "data"
WORDS = ROOT / "words"
IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".avif"}
HEIC_BRANDS = {b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"hevm", b"hevs", b"mif1", b"msf1"}
ART_CATS = {"moods": "Moods", "abstract": "Abstract", "people": "People", "miscellaneous": "Miscellaneous"}
# Sections inside Art > AI: key -> (title, folder under art-uploads/)
AI_SECTIONS = {"ai-cubes": ("Cubes", "ai/cubes"), "ai-vehicles": ("Vehicles", "ai/vehicles"),
               "ai-abstract": ("Abstract", "ai/abstract"),                "ai-design": ("Design", "ai/design"),
               "ai-experiments-vizag-gateways": ("Vizag Gateways", "ai/experiments/vizag-gateways"),
               "ai-experiments-food-landscapes": ("Food Landscapes", "ai/experiments/food-landscapes"),
               # "Other" = everything else in art-uploads/ai/experiments/ (loose images, any other folder)
               "ai-experiments-other": ("Other", "ai/experiments")}
EXPERIMENT_SUBFOLDERS = {"vizag-gateways", "food-landscapes"}
# Pages between AI and the section, for breadcrumbs: key prefix -> (title, page)
AI_GROUPS = {"ai-experiments-": ("Experiments", "ai-experiments.html")}
MUSIC_CATS = {"english": "English", "other": "Other", "without-words": "Without words"}
VIDEO_CATS = {"existentialism": "Existentialism", "italian": "Italian"}
FORMATS = ["%d %B %Y", "%d %b %Y", "%B %d %Y", "%B %d, %Y", "%b %d, %Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"]


def parse_date(text):
    text = text.strip().rstrip(".")
    for f in FORMATS:
        try:
            return datetime.datetime.strptime(text, f)
        except ValueError:
            pass
    return None


def added_time(path):
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", str(path)],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        if out:
            return datetime.datetime.fromtimestamp(int(out[-1]))
    except (FileNotFoundError, ValueError):
        pass
    return datetime.datetime.fromtimestamp(int(path.stat().st_mtime))


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "item"


def unique(slug, used):
    base, n = slug, 2
    while slug in used:
        slug, n = f"{base}-{n}", n + 1
    used.add(slug)
    return slug


def read_text(path):
    """Line 1 = title, optional line 2 = date, the rest = paragraphs."""
    lines = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return "", None, []
    title = lines.pop(0).strip()
    date = parse_date(lines[0]) if lines and lines[0].strip() else None
    if date:
        lines.pop(0)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(lines)) if p.strip()]
    return title, date, paragraphs


def read_entry(path):
    """Blog entry: line 1 = title, optional line 2 = date, the rest = body lines (indentation kept)."""
    lines = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return "", None, []
    title = lines.pop(0).strip()
    date = parse_date(lines[0]) if lines and lines[0].strip() else None
    if date:
        lines.pop(0)
    return title, date, [l.rstrip() for l in lines]


def inline(text):
    """*italic*, **bold**, ***both***; write \\* for a literal asterisk."""
    s = html.escape(text, quote=False).replace("\\*", "\x00")
    s = re.sub(r"\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(?=\S)(.+?)(?<=\S)\*", r"<em>\1</em>", s)
    return s.replace("\x00", "*")


def render_line(raw):
    m = re.match(r"^[ \t]*->\s*(.*?)\s*<-\s*$", raw)          # -> centred line <-
    if m:
        return "c", inline(m.group(1))
    lead = re.match(r"[ \t]*", raw).group(0)
    indent = lead.count("\t") + len(lead.replace("\t", "")) // 4   # a tab, or 4 spaces, = one indent
    text = raw.strip()
    bullet = re.match(r"^- (.+)$", text)                           # - bullet item
    if bullet and not indent:
        return "li", inline(bullet.group(1))
    return "n", '<span class="tab"></span>' * indent + inline(text)


def render_block(block):
    out, prev = "", None
    for raw in block:
        kind, h = render_line(raw)
        if kind == "li":
            out += ("" if prev == "li" else '<ul class="plist">') + f"<li>{h}</li>"
        else:
            if prev == "li":
                out += "</ul>"
            out += f'<span class="cl">{h}</span>' if kind == "c" else (("<br>\n" if prev == "n" else "") + h)
        prev = kind
    if prev == "li":
        out += "</ul>"
    return out


def render_body(lines):
    """Blocks are separated by blank lines; extra blank lines add extra space (up to 3 more)."""
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    blocks, current, blanks, gaps = [], [], 0, []
    for line in lines:
        if line.strip():
            if current and blanks:
                blocks.append(current); gaps.append(blanks); current = []
            blanks = 0
            current.append(line)
        else:
            blanks += 1
    if current:
        blocks.append(current)
    gaps = [0] + gaps if blocks else []
    html_blocks = []
    for block, gap in zip(blocks, gaps):
        inner = render_block(block)
        cls = f' class="g{min(gap - 1, 3)}"' if gap >= 2 else ""
        tag = "div" if "<ul" in inner else "p"
        cls = (f' class="para{" g" + str(min(gap - 1, 3)) if gap >= 2 else ""}"' if tag == "div" else cls)
        html_blocks.append(f"    <{tag}{cls}>{inner}</{tag}>")
    return "\n".join(html_blocks)


def fill(template, **values):
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    return template


def write_js(name, var, data):
    DATA.mkdir(exist_ok=True)
    (DATA / name).write_text("// Built automatically by scripts/build_site.py. Do not edit.\nwindow." + var + " = "
                             + json.dumps(data, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")


def nice_date(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def build_words():
    src = ROOT / "blog-uploads"
    src.mkdir(exist_ok=True)
    WORDS.mkdir(exist_ok=True)
    entries = []
    for path in sorted(src.glob("*.txt")):
        title, date, lines = read_entry(path)
        if not title:
            continue
        when = date or added_time(path)
        body = render_body(lines)
        entries.append({"title": title, "when": when, "date": nice_date(when), "body": body,
                        "source": path.name, "slug": slugify(re.sub(r"^\d+[-_ ]+", "", path.stem))})
    entries.sort(key=lambda e: (-e["when"].timestamp(), e["source"]))
    used = set()
    for e in entries:
        e["slug"] = unique(e["slug"], used)

    tpl = (TPL / "entry.html").read_text(encoding="utf-8")
    for old in WORDS.glob("*.html"):
        if old.stem not in used:
            old.unlink()
    for e in entries:
        page = fill(tpl, TITLE=html.escape(e["title"]), SLUG=e["slug"], DATE=e["date"],
                    BODY=e["body"], SOURCE=html.escape(e["source"]))
        (WORDS / f"{e['slug']}.html").write_text(page, encoding="utf-8")

    items = "\n".join(
        f'    <li><a href="words/{e["slug"]}.html">{html.escape(e["title"])}</a><span class="date">{e["date"]}</span></li>'
        for e in entries
    ) or '    <li class="empty">Nothing here yet.</li>'
    (ROOT / "words.html").write_text(fill((TPL / "words.html").read_text(encoding="utf-8"), POSTS=items),
                                     encoding="utf-8")
    manifest = [{"slug": e["slug"], "title": e["title"], "date": e["date"]} for e in entries]
    (WORDS / "posts.js").write_text("// Built automatically from blog-uploads/. Do not edit.\nwindow.POSTS = "
                                    + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    return len(entries)


def pretty(name):
    return re.sub(r"[-_]+", " ", name).strip()


def is_heic(path):
    """True if the file's contents are HEIC/HEIF (iPhone photo), whatever its name says."""
    try:
        with open(path, "rb") as f:
            head = f.read(12)
    except OSError:
        return False
    return head[4:8] == b"ftyp" and head[8:12] in HEIC_BRANDS


def convert_phone_photos():
    """Browsers cannot show HEIC. Make a real JPG next to every HEIC photo in art-uploads/.

    - photo.heic            -> photo.jpg is created; photo.heic is kept untouched.
    - photo.jpg (really HEIC, e.g. renamed) -> the original is renamed to photo.heic,
      and a real photo.jpg is created in its place.
    Needs pillow + pillow-heif (the GitHub workflow installs them).
    """
    base = ROOT / "art-uploads"
    todo = []
    for p in base.rglob("*"):
        if not p.is_file() or any(part.startswith((".", "__")) for part in p.relative_to(base).parts):
            continue
        ext = p.suffix.lower()
        if ext in {".heic", ".heif"} or (ext in IMAGES and ext != ".svg" and is_heic(p)):
            todo.append(p)
    if not todo:
        return 0
    try:
        from PIL import Image, ImageOps
        import pillow_heif
        pillow_heif.register_heif_opener()
    except ImportError:
        print(f"WARNING: {len(todo)} HEIC photo(s) found but pillow-heif is not installed, so they were not converted.")
        return 0
    done = 0
    for p in todo:
        target = p.with_name(p.stem + ".jpg")
        src = p
        if p.suffix.lower() in IMAGES:  # really HEIC but named like a normal image: keep the original as .heic
            if target.exists() and target != p:
                print(f"WARNING: {p.name} is HEIC but {target.name} already exists; left alone.")
                continue
            src = p.with_name(p.stem + ".heic")
            n = 2
            while src.exists():
                src = p.with_name(f"{p.stem}-original{n}.heic")
                n += 1
            p.rename(src)
        elif target.exists():
            continue  # already converted earlier
        try:
            img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            img.thumbnail((2400, 2400))
            img.save(target, "JPEG", quality=90)
            done += 1
            print(f"Converted {src.name} -> {target.name}")
        except Exception as e:  # keep going; a bad file should not stop the whole build
            print(f"WARNING: could not convert {src.name}: {e}")
            if src != p and not p.exists():
                src.rename(p)
    return done


def check_image(path):
    """Return None if the browser will be able to show this image, else a short reason."""
    if path.stat().st_size == 0:
        return "empty file (0 bytes): the upload did not finish, upload it again"
    if path.suffix.lower() in {".svg", ".avif"}:
        return None
    if is_heic(path):
        return "iPhone HEIC photo that could not be converted: re-export it as JPEG and upload it again"
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(path) as img:
            img.load()
    except Exception as e:  # truncated, corrupt, or not really an image
        why = "the file is incomplete (the upload was cut off)" if "truncated" in str(e) else "it is not a valid image file"
        return f"{why}: re-export it and upload it again"
    return None


def build_art():
    """Every image anywhere under art-uploads/<category>/ is a piece (folders are fine).

    Text (optional): <image name>.txt next to the image, or, inside a folder that holds
    a single image, any .txt in that folder. Line 1 = title, the rest = caption.
    No text: the folder name (single image in a folder) or the file name is the title.
    """
    out, total, problems = {}, 0, []
    cats = {c: (t, c, None) for c, t in ART_CATS.items()}
    cats.update({c: (t, f, "ai") for c, (t, f) in AI_SECTIONS.items()})
    for cat, (cat_title, subfolder, parent) in cats.items():
        folder = ROOT / "art-uploads" / subfolder
        folder.mkdir(parents=True, exist_ok=True)
        images = [p for p in folder.rglob("*")
                  if p.is_file() and p.suffix.lower() in IMAGES
                  and not any(part.startswith((".", "__")) for part in p.relative_to(folder).parts)
                  and not (cat == "ai-experiments-other" and p.relative_to(folder).parts[0] in EXPERIMENT_SUBFOLDERS)]
        pieces, used = [], set()
        for img in sorted(images, key=lambda p: p.relative_to(folder).as_posix().lower()):
            rel = img.relative_to(folder)
            problem = check_image(img)
            if problem:
                problems.append((img.relative_to(ROOT).as_posix(), problem))
                continue
            siblings = [p for p in img.parent.iterdir() if p.is_file() and p.suffix.lower() in IMAGES]
            alone = img.parent != folder and len(siblings) == 1
            txt = img.with_suffix(".txt")
            if not txt.exists() and alone:
                txts = sorted(img.parent.glob("*.txt"))
                txt = txts[0] if txts else None
            title, date, paragraphs = read_text(txt) if txt and txt.exists() else ("", None, [])
            fallback = pretty(img.parent.name if alone else img.stem)
            when = date or added_time(img)
            slug_source = "-".join(rel.with_suffix("").parts)
            pieces.append({"slug": unique(slugify(slug_source), used),
                           "title": title or fallback,
                           "image": "/".join(quote(part) for part in img.relative_to(ROOT).parts),
                           "caption": " ".join(paragraphs),
                           "_sort": (-when.timestamp(), rel.as_posix().lower())})
        pieces.sort(key=lambda p: p.pop("_sort"))
        out[cat] = {"title": cat_title, "items": pieces}
        if parent:
            out[cat]["parent"] = parent
            trail = [["AI", "ai.html"]]
            trail += [list(v) for k, v in AI_GROUPS.items() if cat.startswith(k)]
            out[cat]["trail"] = trail
        total += len(pieces)
    ai_root = ROOT / "art-uploads" / "ai"
    known = {pathlib.Path(f).parts[1] for _, f in AI_SECTIONS.values()} | {"experiments"}
    if ai_root.is_dir():
        for p in sorted(ai_root.iterdir()):
            if p.name.startswith((".", "__")):
                continue
            if p.is_file() and p.suffix.lower() in IMAGES:
                problems.append((p.relative_to(ROOT).as_posix(), "it is not inside a section folder (cubes, vehicles, abstract, experiments, design), so it is not shown: move it into one"))
            elif p.is_dir() and p.name not in known:
                problems.append((p.relative_to(ROOT).as_posix() + "/", "this is not a section folder (use cubes, vehicles, abstract, experiments or design), so it is not shown"))
    write_js("art.js", "ART", out)
    report = [f"Art check: {total} image(s) are on the site."]
    if problems:
        report.append(f"{len(problems)} image(s) were left off because the browser cannot show them:")
        report += [f"  - {name}: {why}" for name, why in problems]
        for name, why in problems:
            print(f"WARNING: {name}: {why}")
    else:
        report.append("No problems found.")
    (DATA / "art-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    return total


def clean(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def build_pages(folder_name, cats, js_name, var):
    """One hand-edited HTML page per item in <folder_name>/<category>/ -> data/<js_name>."""
    out, total = {}, 0
    for cat in cats:
        (ROOT / folder_name / cat).mkdir(parents=True, exist_ok=True)
    for folder in sorted(p for p in (ROOT / folder_name).iterdir() if p.is_dir()):
        items = []
        for page in sorted(folder.glob("*.html")):
            text = page.read_text(encoding="utf-8", errors="replace")
            text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
            h1 = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
            note = re.search(r'<p class="note">(.*?)</p>', text, re.S)
            items.append({"slug": page.stem, "title": clean(h1.group(1)) if h1 else page.stem,
                          "note": clean(note.group(1)) if note else "",
                          "yt": bool(re.search(r'data-youtube="[^"]+"', text)),
                          "url": f"{folder_name}/{folder.name}/{quote(page.name)}"})
        out[folder.name] = {"title": cats.get(folder.name, folder.name.replace("-", " ").capitalize()),
                            "items": items}
        total += len(items)
    write_js(js_name, var, out)
    return total


def build_music():
    return build_pages("music", MUSIC_CATS, "music.js", "MUSIC")


def build_videos():
    return build_pages("videos", VIDEO_CATS, "videos.js", "VIDEOS")


def site_url():
    f = ROOT / "site-url.txt"
    url = f.read_text(encoding="utf-8").strip() if f.exists() else ""
    if url and not url.startswith("http"):
        url = "https://" + url
    return url.rstrip("/")


def apply_previews():
    """Adds link-preview tags (title, description, image) to every page, so shared links look good.

    Pages get a block between <!-- preview --> and <!-- /preview -->, rebuilt each time.
    Music/video pages with a YouTube link use its thumbnail; everything else uses og-image.png.
    The site address comes from site-url.txt.
    """
    site = site_url()
    if not site:
        print("NOTE: site-url.txt is empty, so link previews were skipped.")
        return 0
    pages = [p for p in ROOT.glob("*.html")]
    for folder in ("music", "videos", "words"):
        pages += list((ROOT / folder).rglob("*.html"))
    if os.environ.get("GITHUB_ACTIONS"):
        # On GitHub only the pages the workflow commits (Words) are touched; changing other pages
        # there would leave uncommitted edits and make the "Commit the result" step fail.
        pages = [p for p in pages if p.name == "words.html" or "words" in p.relative_to(ROOT).parts[:1]]
    count = 0
    for page in sorted(pages):
        text = page.read_text(encoding="utf-8")
        text = re.sub(r"\n?<!-- preview -->.*?<!-- /preview -->", "", text, flags=re.S)
        if "</head>" not in text:
            continue
        rel = page.relative_to(ROOT).as_posix()
        visible = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        t = re.search(r"<title>(.*?)</title>", visible, re.S)
        title = html.unescape(t.group(1)).strip() if t else "Govi Oh"
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", visible, re.S)
        h1 = clean(h1.group(1)) if h1 else title
        desc = "Art, music, words and videos by Govi Oh."
        kind = "website"
        if rel.startswith("music/"):
            desc = f"{h1}: music by Govi Oh."
        elif rel.startswith("videos/"):
            desc = f"{h1}: video by Govi Oh."
        elif rel.startswith("words/"):
            kind = "article"
            para = re.search(r'<p(?![^>]*class="date")[^>]*>(.*?)</p>', visible.split("<article>", 1)[-1], re.S)
            body = " ".join(clean(para.group(1)).split()) if para else ""
            desc = (body[:157].rsplit(" ", 1)[0] + "...") if len(body) > 160 else (body or desc)
        elif rel not in ("index.html", "anything.html") and h1 and h1 != "Govi Oh":
            desc = f"{h1}. Art, music, words and videos by Govi Oh."
        image = f"{site}/og-image.png"
        yt = re.search(r'data-youtube="[^"]*(?:youtu\.be/|[?&]v=|embed/|shorts/|live/)([\w-]{11})', visible)
        if yt:
            image = f"https://i.ytimg.com/vi/{yt.group(1)}/hqdefault.jpg"
        url = f"{site}/" if rel == "index.html" else f"{site}/{quote(rel)}"
        e = lambda v: html.escape(v, quote=True)
        block = "\n".join([
            "<!-- preview -->",
            f'<meta name="description" content="{e(desc)}">',
            '<meta property="og:site_name" content="Govi Oh">',
            f'<meta property="og:type" content="{kind}">',
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:url" content="{e(url)}">',
            f'<meta property="og:image" content="{e(image)}">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:image" content="{e(image)}">',
            "<!-- /preview -->",
        ])
        text = text.replace("</head>", block + "\n</head>", 1)
        page.write_text(text, encoding="utf-8")
        count += 1
    return count


if __name__ == "__main__":
    convert_phone_photos()
    print(f"Built {build_words()} words entries, {build_art()} art pieces, {build_music()} songs, {build_videos()} videos.")
    print(f"Link previews added to {apply_previews()} pages.")
