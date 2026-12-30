# Shahan School Project website

A static, single-page website for the Shahan Schools & Kindergarten building project in Erbil. It is published on GitHub Pages:
- Repo: `Arch-Muhammad41/shahan-school` (branch `main`)
- Live: https://arch-muhammad41.github.io/shahan-school/

The owner is the project's architect. They write in Kurdish (Sorani), so reply in Kurdish Sorani.

**The site has 3 languages: English (default), Kurdish Sorani (`?lang=ku`) and Arabic (`?lang=ar`, both right-to-left).** Write new text in English, mark it `data-t` in the HTML (or wrap it in `tr("...")` in JS), and add the Kurdish and Arabic wording to `I18N` at the top of the script. Drawing sheet titles stay in English.

## How it is built
- Everything lives in **`index.html`**: CSS, HTML and JS in one file. There is no build step and no framework.
- Publishing: `git add -A`, then `git commit`, then `git push`. GitHub Pages updates in about 1 minute. Check the live URL after every push.
- Local preview: `python -m http.server 8768 --directory .`, then open http://localhost:8768. The local server cannot seek in video (no Range support), so test video seeking on the live site.
- Keep every file under 100 MB, because GitHub refuses larger files. The film is about 84 MB, and `.git` is already about 340 MB, so compress big media before adding it.

## Page structure
1. Intro: logo animation and generated music, plus the credits.
2. Welcome card, then the home page: a big banner (Explore the Project / About the School), the section cards, and the Project Team (credits + Home Engineering Consultancy logo `img/home-engineering.png`) at the bottom.
   A ☰ menu and a language button sit in the top-left corner on every page.
3. A hash router shows one section at a time: `#about`, `#weekly`, `#exterior`, `#interior`, `#shop-drawing`, `#construction`, `#cost`, `#location`. `#hub` scrolls to the hub. With no hash, the home page shows.

### Where the data is in `index.html` (search for these names)
| What | Constant | Files |
|---|---|---|
| Exterior renders | `EXTERIOR`, `EXTERIOR_TABS` | `img/exterior/NN.jpg` (+ `thumb/`) |
| Interior renders | `INTERIOR` (1–61 interior, 62–91 `img/interior/rec/`, 92–110 `img/conference/`), `INTERIOR_TABS` | |
| Shop drawings | `DRAWINGS`, `DRAWING_TABS` (tabs → areas → `pick` = 1-based numbers in DRAWINGS) | `img/drawings/NNN.jpg` (+ `thumb/`) |
| Construction stages | `STAGES` (uses `photos(folder, count)`) | `img/construction/<folder>/NN.jpg` (+ `thumb/`) |
| Design vs Today slider | `COMPARE` | `img/compare/N-design.jpg`, `N-site.jpg` |
| Construction film | `FILM` + `video/film-chapters.json` (5 chapters since 2026-12-03, built with `tools/film/extend_film.py`) | `video/construction-film.mp4` (+ `.jpg` poster), about 7 min / 84 MB |
| Progress | `PROGRESS` (estimated percentages, `asOf`) | |
| Weekly updates (`#weekly`, newest last) | `WEEKLY` (`week`, `from`, `to`, `title`/`notes` per language, `photos: weekPhotos(folder, n)`) | `img/weekly/<folder>/NN.jpg` (+ `thumb/`) |
| Maps | `LOCATIONS.newCampus` (empty until the owner sends it) and `LOCATIONS.firstCampus` (Google place "Shahan Schools & Kindergarten, Pirmam St, Erbil" + the owner's share link) | |
| Cost | `COST` (10 phases, `iqd`/`usd`, `RATE` = 1310 IQD per USD) | |

Tabs support `wide`, `contain` and `note`. An area takes either `from`/`to` or `pick: [...]`.
Construction opens with 4 option cards: Film, Design vs Today, Project Progress, and Stages & Site Photos (`cxShow(id)`).
Sound: no music (owner's choice). Since 2026-12-07 the intro has soft, calm motion sound (owner's pick: airy breezes as the logo rises and the text comes in, a light crystal chime when the logo settles and for the button, a faint sparkle on the light sweep, a soft breath for the curtain; no hits or ticks); browsers start it only after a tap, hence the "Tap for sound" button. The `Sound` module only plays a short, soft generated "tock" on every tap (Web Audio; the owner found a sharp noise click unpleasant). The mute state is stored in `localStorage.shahanMuted`.

## Rules from the owner (keep following these)
- Credits, exactly: Prepared by **Arch. Muhammad Mudhafer** · Supervised by **Home Engineering** · Project Manager **Eng. Sherzad Jahfar** · Site Manager **Eng. Ako Ahmed**.
- Renders go up **without any text or captions** on them. Use only the good-looking renders.
- **No designer or company branding** from the render PDFs. For example, remove "DIORAMA".
- Windows and curtain wall are **aluminium only**. Never show photos with steel frames in that stage.
- **Cost:** never invent figures. Phases stay empty (`null`) until the owner sends the real numbers in both IQD and USD.
- Interior: the Second Floor repeats the First Floor design, but it holds the **Conference Hall** instead of a computer lab. "Option 2 · Receptions" is an alternative lobby design.
- The site is public, so ask before publishing anything sensitive.

## Media sources on this laptop
- Construction photos: `Desktop\Picture - Ch`, `Desktop\کاک ئاکۆ` (and `بەشی ٢`), `D:\Shahan project photo 07-7-2025`, `Desktop\Shahan project photo 07-7-2025`.
- Project drawing: `Desktop\SHAHAN SCHOOL 14-7.dxf` (1.4 GB). Its sheets sit in model space; each title block holds "Sheet NO." and "Drawing Title".

## Tools (`tools/`)
These are the scripts used to make the site's media. `tools/README.md` explains how to run them.
- `tools/film/`: build the construction film (FFmpeg + generated music + chapter cards).
- `tools/photos/`: sort, deduplicate and convert site photos and renders into web JPGs and thumbnails.
- `tools/drawings/`: turn the DXF into sheet images, using AutoCAD COM plotting.

- No "Website developed by" line anywhere (owner removed it), and the ☰ side menu has no language buttons (only the top-left language button switches language). Home blocks (banner, weekly card, section cards, team) share the same width: 1060px content, 20px side gutter (16px on phones).
- Entry page (no hash) shows only the logo + banner (and the team/footer below). The section cards open as their own page at `#hub` ("Explore the Project"); the Exterior card uses render 05 so it differs from the banner (render 01).
- Side menu (☰): Home, Explore the Project (a +/− toggle that opens Exterior, Interior, Shop Drawing, Construction Stages inside the menu; it opens by itself when one of them is the current page), About the School, Weekly Updates, Location.
- About the School shows two photos: `img/about/campus.jpg` (first campus) and `img/about/classroom.jpg`.
- Cost is hidden from the visitor's way through the site (no Explore card, no nav link); the #cost page still exists. Location is only in the ☰ side menu, not in the top nav. Explore shows 4 cards in a 2×2 grid.
- Weekly updates: `weekPhotos(folder, [captions])` — each caption is { en/ku/ar: [title, report] } and shows as a numbered report under the photo. Week 1 = 22–28 Nov 2026 (6 photos in img/weekly/w01).
- Careful: function declarations inside { } blocks leak to the whole script (sloppy mode). A block's `function show()` once replaced the lightbox's `show()`; give block functions unique names.
- 2026-12-03 batch (Desktop/New folder): 19 photos added to stages s4, s5, s6, ext with tools/photos/place_dec.py; 20 videos added to the film (older Nov 2025 to Jun 2026 clips slotted into chapters 2-4, the 3 Dec 2026 clips form chapter 5).
- 2026-12-07 batch (Desktop\SHAHAN 27\New Picture, 74 older site photos re-sent over WhatsApp): 52 added by what they show (s1, s2, s3, wp, ext) with tools/photos/rebuild_dec7.py; duplicates removed across all stages (245 photos, checked with dHash + ORB matching). The folder's 2 videos were not used.
- 2026-12-07 extras: phone numbers ONLY in the "Contact the School" box (details.ab-contact, closed by default) at the end of About the School (not in the menu or footer; the owner removed the Contact section, the footer line and WhatsApp); phones 0751 466 23 13 · 0751 444 23 13 · 0751 0075 836 from the school's own photo; the owner asked to remove WhatsApp everywhere on 2026-12-07) and a phone line in the footer; progress re-estimated for December 2026 (asOf); share picture img/share.jpg (source tools/share/share-card.html); `LAST_UPDATE` constant shown on the home banner (change it with every update); Design vs Today has 4 pairs with December site photos; phones play video/construction-film-mobile.mp4 (480p).
- Still waiting from the owner: Google Maps link of the new campus (LOCATIONS.newCampus), real cost figures, the meaning of "مەنتۆسیڤا" in English/Arabic.
- 2026-12-12 batch (Desktop/12-12): 26 structure photos to s2 and 3 to wp with tools/photos/place_dec12.py (274 photos now); LAST_UPDATE set to 2026-12-12. The folder's 1 video was not used.
- 2026-12-30 batch: 8 façade photos (sent over WhatsApp, 16 Dec 2026) added to s4 (34 now; 6 near-duplicates left out). The film got chapter 6 as a second file, `video/construction-film-part2.mp4` (+ `-mobile`), built with `tools/film/make_part.py` from 6 clips of 23 and 28 Dec 2026; the page plays it straight after part 1 (`FILM_PARTS`, `FILM_JOIN`), so the 84 MB film was not touched. New campus map shows the Aram Village 2 area (`approx: true`) until the owner sends the exact link. LAST_UPDATE set to 2026-12-30.
- 2026-12-30 weekly: weeks 4 (13–19 Dec, façade photos of 16 Dec), 5 (20–26 Dec) and 6 (27–31 Dec, shortened to the end of the year at the owner's request) added; photos sorted by the dates in their WhatsApp file names. Week 7 starts 2027-01-01 (or 2027-01-03).
