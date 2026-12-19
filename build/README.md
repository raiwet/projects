# Build scripts for the trackers

The Journal, Weight Tracker, Workout Tracker and CPD Tracker pages in `docs/` are
generated, so edit these, not the HTML. Run from the repo root, for example
`python3 build/mkcpd.py`. Each one copies the page head from the Link Cleaner, then
writes its page.

- `mkhead.py`: shared page head and the two-column Settings/Guide wrapping
- `mkwork.py` + `work.js`: Workout Tracker, and the base styles the others reuse
- `mkweight.py` + `weight.js`: Weight Tracker
- `mkjournal.py` + `journal.js`: Journal
- `mkcpd.py` + `cpd-rules.js` + `cpd.js`: CPD Tracker
- `fakesheet.js`: a stand-in for the Google Sheet script, for testing

Saved here so they don't live only in one place. The plan is to move to one repo per
tool with shared files on the main site, and these won't be needed after that.
