# tools

Michael Raiwet's little web tools: [raiwet.ca/tools](https://raiwet.ca/tools/).

GitHub Pages publishes only the `docs/` folder (Settings → Pages → Branch:
main, folder: /docs). This README isn't on the website.

| Tool | Folder |
|---|---|
| [Password generator](https://raiwet.ca/tools/password-generator/) | `docs/password-generator/` |
| [Coordinate converter](https://raiwet.ca/tools/coordinate-converter/) | `docs/coordinate-converter/` |

## Adding a tool

1. Make a folder in `docs/` with an `index.html` inside. The folder's name is
   its address: `docs/my-tool/` becomes raiwet.ca/tools/my-tool/.
2. Add it to the list in `docs/index.html` by copying a `<section>`.
3. Add it to the table above.

Colours, nav, footer and the tab icon come from the main site
(raiwet.ca/assets/), so a tool only looks right once it's on raiwet.ca.
There's no `CNAME` file here: the main site's repo already sets the domain.
