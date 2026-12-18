# projects

Michael Raiwet's projects: [raiwet.ca/projects](https://raiwet.ca/projects/).

GitHub Pages publishes only the `docs/` folder (Settings → Pages → Branch:
main, folder: /docs). This README isn't on the website.

`docs/index.html` is the Projects page, laid out like the Contact page, with a
section for each group. Each group has a page listing what's in it.

Each group's description is written once, in `docs/assets/js/groups.js`, which fills
it in on the Projects page and at the top of the group's own page.

| Group | Project | Folder |
|---|---|---|
| Personal | Dischorus (a link to dischorus.com) | listed in `docs/personal/index.html` |
| Personal | [Journal](https://raiwet.ca/projects/personal/journal/) | `docs/personal/journal/` |
| Personal | Playlists (a link to raiwet.ca/playlists) | listed in `docs/personal/index.html` |
| Personal | [Weight Tracker](https://raiwet.ca/projects/personal/weight-tracker/) | `docs/personal/weight-tracker/` |
| Personal | [Workout Tracker](https://raiwet.ca/projects/personal/workout-tracker/) | `docs/personal/workout-tracker/` |
| Work | [Coordinate Converter](https://raiwet.ca/projects/work/coordinate-converter/) | `docs/work/coordinate-converter/` |
| Work | [CPD Tracker](https://raiwet.ca/projects/work/cpd-tracker/) | `docs/work/cpd-tracker/` |
| Work | Resume (a link to raiwet.ca/resume) | listed in `docs/work/index.html` |
| Tools | [Link Cleaner](https://raiwet.ca/projects/tools/link-cleaner/) | `docs/tools/link-cleaner/` |
| Tools | [Password Generator](https://raiwet.ca/projects/tools/password-generator/) | `docs/tools/password-generator/` |
| Tools | [QR Code Maker](https://raiwet.ca/projects/tools/qr-code-maker/) | `docs/tools/qr-code-maker/` |
| Tools | [Text Cleaner](https://raiwet.ca/projects/tools/text-cleaner/) | `docs/tools/text-cleaner/` |

Shared files are in `docs/assets/`, sorted by type like the other repos:
`css/`, `js/` (including the QR code library and its licence), `gs/` (the
Google Sheet script), and each project's icon in `svg/` and `png/`, named after
its folder. Pages two folders down link to `../../assets/`.

The Guide is a pop-up opened by the button under each tool. `css/popup.css` and
`js/popup.js` handle it for the simple tools (Guide content goes in
`<dialog id="guide" class="two-col">`, one `<section class="part">` per topic, so it
can sit in two columns on a computer). The trackers carry their own copy of that
code, and their builder wraps Settings and Guide topics the same way.

## Adding a project

1. Make a folder inside a group, with an `index.html` in it. Its place is its
   address: `docs/tools/my-tool/` becomes raiwet.ca/projects/tools/my-tool/.
2. Add it to that group's `index.html` by copying a `<section>`.
3. Add it to the table above.

To add a group, make a folder with its own `index.html` (copy one of the
others), and add a `<section>` for it on `docs/index.html`.

## Personal

Personal is hidden on the Projects page until you tap the heart in the footer.
Tapping it again hides it. The choice is kept on each device (localStorage
`tools-personal`). The Personal pages also have `noindex`, so search engines
leave them out.

## Google Sheet

The workout tracker, weight tracker and journal each save to a Google Sheet of
their own, through the same `docs/assets/gs/sheet-script.gs`, which you paste into
each Sheet's Apps Script (the steps are in each tool's Guide). Each keeps its own
address and key on the device: the workout tracker in its settings, the others
in localStorage as `weight-sheet` and `journal-sheet`.

## Two looks

A tool opened from raiwet.ca gets the site's nav and the day's colours.
Opened any other way (typed, shared, a home-screen icon), it has its own
colours, name and icon, with no nav. The address is the same for both.

- A tool's page is written as its own look. Its colours are at the top of its
  `<style>`: one line for light, one for dark. Its icon is
  `docs/assets/svg/<folder name>.svg`, plus a square 192 × 192
  `docs/assets/png/<folder name>.png` for home screens.
- `docs/assets/js/look.js` adds the site's look. A new tool needs its
  `<script>` line above `<style>`, and `<nav class="nav" id="site-nav"
  data-logo></nav>` right before `<main>`. Copy them from another tool.

The title is the tool's full name. Its icon goes right above, as
`<img class="logo" src="../../assets/svg/<folder name>.svg" alt="">`, and only shows in its own look.

`docs/assets/css/scroll.css` styles the scroll bars and keeps pages from shifting
when one appears. A new tool needs its `<link>` line too.

`docs/assets/css/tool.css` has shared styles for buttons, boxes, choices and the
guide. The link cleaner, QR Code Maker and text cleaner use it; the two older
tools have their own.

Only the Tools page has the site's footer. There's no `CNAME` file here: the
main site's repo already sets the domain.
