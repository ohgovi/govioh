# Music & Art — GitHub Pages site

Version 1 of the site, with the moon page, moon workflow and full footer from Version 2 added. Plain HTML, no build tools needed.

## Publish on GitHub Pages

1. Upload all the files and folders to your repository's `main` branch. GitHub's upload skips anything starting with a dot, so the **`.github` folder will not upload**: add its two workflow files by hand, following `setup-hidden-files/READ-ME-FIRST.txt` (about two minutes, once).
2. **Settings → Pages**: choose **Deploy from a branch**, `main`, `/ (root)`, Save.
3. **One-time setup:** **Settings → Actions → General → Workflow permissions** → choose **Read and write permissions** → Save. The blog, art and moon workflows need this to publish for you.

## Art — upload an image + a text file (10 placeholders per category)

1. Open `art-uploads/<category>/` (`moods`, `abstract`, `people`, `miscellaneous`; for AI use `ai/cubes`, `ai/vehicles`, `ai/abstract`, `ai/experiments`, `ai/design`) → **Add file → Upload files**.
2. Upload the image (e.g. `sunset.jpg`) and a text file with the same name (`sunset.txt`): line 1 title, line 2 optional date, then the caption.
3. Commit. The **Build site** workflow adds it to the list, gives it its own page (`item.html?c=moods&id=sunset`) and includes it in Anything. Newest first.

To remove a piece, delete its image and text file. Placeholders are `placeholder-01` … `placeholder-10`. See `art-uploads/README.md`.

## Music — one HTML file per song (10 placeholders per category)

Each song is its own page: `music/english/`, `music/other/`, `music/without-words/`, files `song-01.html` … `song-10.html`.
Open a song file on GitHub, tap the pencil and change, at the top of the page:

- the title line (`<h1>…</h1>`)
- `data-youtube="…"`: your YouTube link. The page shows a YouTube preview that plays on tap.
- the **Other platforms** button `href="…"`: your metalink (Linkfire, Songwhip, Feature.fm, etc.)
- the note (optional)

To add a song, copy a song file in the same folder under a new name and edit it. To remove one, delete its file. The **Build site** workflow updates the song lists, Prev / Next and Anything. Songs are listed in file-name order.

## Words (blog) — upload a text file

1. Open the `blog-uploads` folder on GitHub (app or browser) → **Add file → Upload files** (or **Create new file**).
2. Use a `.txt` file like this:

   ```
   My title in sentence case
   30 November 2026

   First paragraph.

   Second paragraph.
   ```

   Line 1 is the title. Line 2 is the date (optional; without it the upload date is used). An empty line starts a new paragraph.
3. Commit. The **Build site** workflow creates `words/<file-name>.html` and adds the entry to the Words index (newest first). It is live after GitHub Pages redeploys, usually within two minutes.

To edit or delete an entry, edit or delete its text file. The 10 placeholder entries are `blog-uploads/placeholder-entry-01.txt` … `10.txt`.
Do not edit `words.html` or the `words/` folder by hand, they are rebuilt each time. To change their layout, edit `templates/words.html` and `templates/entry.html`.

## Videos — one HTML file per video (Existentialism, Italian)

Same idea as songs: `videos/existentialism/` (YouTube Shorts, with a tap-to-play preview) and `videos/italian/` (your 21 Instagram reels, `reel-01.html` … `reel-21.html`, with the Instagram player shown on the page).
Open a file on GitHub, tap the pencil and change the title line (`<h1>`), the YouTube link (`data-youtube` and the button's `href`) or, for Italian, the Instagram link (in `data-instagram` and in the button's `href`).
To add one, copy a file in the same folder under a new name and edit it. To remove one, delete its file. The **Build site** workflow updates the lists, Prev / Next and Anything.

## Most recent moon sighting

1. Open the `moon-uploads` folder → **Upload files** → choose your moon photo (keep the phone's file name) → Commit.
2. The **Update latest moon photo** workflow copies the newest photo to `assets/moon/` and saves its date and time. The long "Most recent moon sighting" bar on the home page opens it.
3. Optional: put the real sighting time in `moon-uploads/sighting-time.txt`, e.g. `2026-11-30T20:15:00+05:30`. Otherwise the upload time is shown.

JPG or PNG work best. HEIC does not show in every browser.

## Anything

The Anything button picks one random single item from every category: any art piece, any song, any video or any Words entry. Pages reached through Anything show their own Anything button, so you can keep going. New art, song files and blog text files are included automatically.

## Files at a glance

- `index.html` — home page (four square buttons + long Anything and moon bars)
- `art.html`, `music.html`, `with-words.html` — menus
- `moods.html`, `abstract.html`, `people.html`, `miscellaneous.html` — art lists (list / carousel)
- `english.html`, `other.html`, `without-words.html` — music lists
- `videos.html`, `existentialism.html`, `italian.html` — video menu and lists; `videos/` — one page per video
- `item.html` — the single page for any art piece
- `art-uploads/` — art images + text files
- `music/` — one page per song
- `data/` — art and song lists, built automatically (do not edit)
- `words.html`, `words/` — built from `blog-uploads/`
- `moon.html`, `moon-uploads/`, `assets/moon/` — moon sighting
- `anything.html` — random picker
- `style.css`, `site.js`, `script.js` — look and behaviour
- `scripts/build_site.py`, `templates/` — the builder for words, art and music
- `.github/workflows/` — the two automatic workflows
- Optional font: put `EditorialNew-Regular.woff2` in a `fonts/` folder (licensed, not included; Georgia is used otherwise).

## Link previews

`site-url.txt` holds the site address (one line). `scripts/build_site.py` uses it to add preview tags
(title, description, image) between `<!-- preview -->` markers on every page, so links shared on WhatsApp,
Instagram DMs etc. show a card. Songs and videos with a YouTube link use its thumbnail; other pages use `og-image.png`.
Words entries are updated automatically. If you change the address or add a new hand-made page, run the build
(`python3 scripts/build_site.py`) and upload the changed pages, or just copy an existing page and edit it.

## Playlist mode, grid and keyboard

- Music/video pages with a YouTube link have a "Playlist" button: when a song ends, the next one starts. "Play all" on a list page starts from the top.
- Art pages have List / Carousel / Grid views; Moods also has an "Index" view (default there).
- Left/right arrow keys go to the previous/next item on any item page; Esc goes back to the list.
