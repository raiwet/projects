# tools

Michael Raiwet's little web tools: [raiwet.ca/tools](https://raiwet.ca/tools/).

GitHub Pages publishes only the `docs/` folder (Settings → Pages → Branch:
main, folder: /docs). This README isn't on the website.

| Tool | Folder |
|---|---|
| [Coordinate converter](https://raiwet.ca/tools/coordinate-converter/) | `docs/coordinate-converter/` |
| [Journal](https://raiwet.ca/tools/journal/) | `docs/journal/` |
| [Link cleaner](https://raiwet.ca/tools/link-cleaner/) | `docs/link-cleaner/` |
| [Password generator](https://raiwet.ca/tools/password-generator/) | `docs/password-generator/` |
| [QR code maker](https://raiwet.ca/tools/qr-code-maker/) | `docs/qr-code-maker/` |
| [Text cleaner](https://raiwet.ca/tools/text-cleaner/) | `docs/text-cleaner/` |
| [Weight tracker](https://raiwet.ca/tools/weight-tracker/) | `docs/weight-tracker/` |
| [Workout tracker](https://raiwet.ca/tools/workout-tracker/) | `docs/workout-tracker/` |

## Adding a tool

1. Make a folder in `docs/` with an `index.html` inside. The folder's name is
   its address: `docs/my-tool/` becomes raiwet.ca/tools/my-tool/.
2. Add it to the list in `docs/index.html` by copying a `<section>`.
3. Add it to the table above.

## Personal tools

The journal and both trackers are marked `class="tool personal"` on the Tools
page, so they're hidden until you tap the heart in the footer. Tapping it again
hides them. The choice is kept on each device (localStorage `tools-personal`).
Their pages also have `noindex`, so search engines leave them out.

## Google Sheet

The workout and weight trackers save to one Google Sheet through
`docs/assets/sheet-script.gs`, which you paste into the Sheet's Apps Script
(the steps are in either tracker's Guide). Each tool keeps its own tabs, and
they share the address and key, so connecting one connects both on that device.

The journal uses the same script in a Sheet of its own, with its own address
and key (kept in localStorage as `journal-sheet`).

## Two looks

A tool opened from raiwet.ca gets the site's nav and the day's colours.
Opened any other way (typed, shared, a home-screen icon), it has its own
colours, name and icon, with no nav. The address is the same for both.

- A tool's page is written as its own look. Its colours are at the top of its
  `<style>`: one line for light, one for dark. Its icon is `icon.svg`, plus a
  square 192 × 192 `icon.png` for home screens, both in its folder.
- `docs/assets/look.js` adds the site's look. A new tool needs its
  `<script>` line above `<style>`, and `<nav class="nav" id="site-nav"
  data-logo></nav>` right before `<main>`. Copy them from another tool.

The title is the tool's full name. Its icon goes right above, as
`<img class="logo" src="icon.svg" alt="">`, and only shows in its own look.

`docs/assets/scroll.css` styles the scroll bars and keeps pages from shifting
when one appears. A new tool needs its `<link>` line too.

`docs/assets/tool.css` has shared styles for buttons, boxes, choices and the
guide. The link cleaner, QR code maker and text cleaner use it; the two older
tools have their own.

Only the Tools page has the site's footer. There's no `CNAME` file here: the
main site's repo already sets the domain.
