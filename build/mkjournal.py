import sys,re;sys.path.insert(0,'/home/claude/build')
from mkhead import make
src=open('build/mkwork.py').read()
base=re.search(r"css='''(.*?)'''",src,re.S).group(1)
cut=base.index('			/* − number + */');keep_end=base.index('			.units {')
base=base[:cut]+base[keep_end:]
wsrc=open('build/mkweight.py').read()
foot=re.search(r'(\t\t\t<div class="foot">.*?\n\t\t\t</div>\n)',wsrc,re.S).group(1)
css=base+'''			.label { display: block; margin: 0 0 0.4rem; font-size: 1rem; font-weight: 600; }
			.drafted { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.6rem 0.6rem 0.6rem 1.1rem; border-radius: 22px; border: 2px dashed var(--brand); }
			.tool .drafted button { flex: none; min-height: 38px; }
			.tool #text { min-height: 9rem; resize: none; overflow: hidden; }
			.under { display: flex; justify-content: space-between; gap: 1rem; min-height: 1.4rem; margin-top: 0.35rem !important; font-size: 0.95rem !important; }

			.form > * + * { margin-top: 1rem; }
			.posted { padding: 1.1rem 1.2rem 0.3rem; border-radius: 20px; background: var(--pill-bg); }
			.posted-top { display: flex; align-items: center; gap: 0.8rem; margin: 0 0 0.5rem !important; }
			.posted h2 { margin: 0 0 0.3rem; font-size: 1.25rem; }
			.posted-text { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
			.posted-when { margin: 0.6rem 0 0 !important; font-size: 0.95rem !important; }
			.posted .row { margin-top: 0.9rem; }
			.tool .posted button { flex: 0 1 10rem; background: var(--bg); }
			.tool button.quiet { flex: 0 1 auto; border-color: transparent; color: var(--text-muted); font-weight: 400; text-decoration: underline; text-underline-offset: 0.2em; }

			.place-row { display: flex; gap: 0.5rem; }
			.place-row input { flex: 1; min-width: 0; }
			.tool .place-row button { flex: none; width: 48px; min-height: 48px; padding: 0; border-radius: 24px; }
			.place-row svg { fill: none; stroke: currentColor; stroke-width: 2; stroke-linejoin: round; }
			#locate-status:empty { display: none; }
			.place { margin: 0.4rem 0 0 !important; font-size: 0.95rem !important; }
			.place a { color: inherit; }

			/* Emoji pills, then a dashed pill for your own */
			.emoji-row { display: flex; flex-wrap: wrap; gap: 0.5rem; }
			.emoji-row .choices { display: contents; }  /* all six wrap together */
			.emoji-row .choices span { width: 3rem; padding: 0; font-size: 1.4rem; }
			.own { position: relative; }
			.own input[type="radio"] { position: absolute; inset: 0; margin: 0; opacity: 0; pointer-events: none; }
			.tool .own input[type="text"] { box-sizing: border-box; width: 3rem; min-height: 0; height: 44px; padding: 0 0.4rem; border: 2px dashed var(--brand); border-radius: 22px; background: none; font-size: 1.4rem; text-align: center; }
			.tool .own input[type="text"]::placeholder { font-size: 1.1rem; }
			.tool .own input:checked + input[type="text"] { border-style: solid; background: var(--brand); }
			.tool .own input[aria-invalid="true"] { border-style: solid; }
			.emoji-error { min-height: 1.4rem; margin: 0.35rem 0 0 !important; font-size: 0.95rem !important; font-weight: 600; }

			/* Stars */
			.rating-row { display: flex; align-items: center; flex-wrap: wrap; gap: 0.4rem 1rem; }
			.stars { display: flex; }
			.tool .stars button { width: 46px; min-height: 46px; padding: 0; border: 0; border-radius: 12px; }
			.stars svg { width: 34px; height: 34px; }
			:is(.stars, .star-row) path { fill: none; stroke: var(--brand); stroke-width: 1.6; stroke-linejoin: round; }
			:is(.stars .full, .star-row .full) .s-out, :is(.stars .half, .star-row .half) .s-half { fill: var(--brand); }
			.stars path.s-half, .star-row path.s-half { stroke: none; }
			.star-row { display: inline-flex; gap: 1px; vertical-align: middle; }
			.star-row svg { width: 16px; height: 16px; }
			.star-row path { stroke-width: 2.2; }
			:is(.reader-top, .posted-top) .star-row svg { width: 22px; height: 22px; }

			/* Importing */
			.drop { position: fixed; inset: 0; z-index: 10; display: flex; align-items: center; justify-content: center; padding: 1.5rem; background: color-mix(in srgb, var(--bg) 80%, transparent); -webkit-backdrop-filter: blur(4px); backdrop-filter: blur(4px); pointer-events: none; }
			.drop div { padding: 2.2rem 2rem; border: 3px dashed var(--brand); border-radius: 24px; background: var(--bg); font-size: 1.15rem; font-weight: 600; text-align: center; }
			.example { overflow-x: auto; padding: 0.8rem 1rem; border-radius: 14px; background: var(--pill-bg); font-size: 0.85rem; line-height: 1.5; white-space: pre; }
			.cols { margin: 0.4rem 0; }
			.cols dt { font-weight: 600; }
			.cols dd { margin: 0 0 0.5rem; }

			/* On this day */
			.memories { margin-top: 2rem !important; }
			.memories h2 { margin-bottom: 0.6rem; }
			.memory-list { display: grid; gap: 0.6rem; }
			.tool .memory { display: block; width: 100%; padding: 0.8rem 1rem; line-height: 1.5; border: 0; border-radius: 16px; background: var(--pill-bg); font-weight: 400; text-align: left; }
			.memory > span, .memory > b { display: block; }
			.memory > b { font-size: 1.1rem; }
			.memory > .clip { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }

			/* History */
			.search-row { display: flex; gap: 0.5rem; }
			.search-row input { flex: 1; min-width: 0; }
			.tool .search-row button { flex: none; display: inline-flex; gap: 0.45rem; padding: 0.2rem 1.1rem 0.2rem 0.9rem; }
			.search-row svg, .foot svg, #reader-another svg { flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
			.filters { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; }
			.found { min-height: 0; margin: 0.4rem 0 0 !important; }
			.found:empty { display: none; }
			.month-name { margin: 1.8rem 0 0.2rem !important; font-size: 1.15rem; }
			#history > :first-child { margin-top: 0.6rem !important; }
			.jentry { padding: 0.9rem 0; border-top: 1px solid var(--pill-bg); }
			.jentry-head { display: flex; align-items: center; justify-content: space-between; gap: 0.8rem; }
			.jentry-head > div { display: flex; flex-wrap: wrap; align-items: center; gap: 0.2rem 0.7rem; }
			.jentry-emoji { font-size: 1.3rem; line-height: 1; }
			.tool .jentry-head button { flex: none; min-height: 38px; padding: 0.2rem 0.9rem; font-weight: 400; }
			.jentry-title { display: block; margin-top: 0.4rem; font-size: 1.05rem; }
			.jentry p { margin: 0.3rem 0 0; white-space: pre-wrap; overflow-wrap: anywhere; }

			/* Reading one */
			.reader-top { display: flex; align-items: center; gap: 0.8rem; }
			.big-emoji { font-size: 2.2rem; line-height: 1; }
			.reader-heading { font-size: 1.25rem !important; margin: 0.6rem 0 0 !important; }
			.reader-text { white-space: pre-wrap; overflow-wrap: anywhere; }

			/* Progress */
			.range { margin: 0.4rem 0 0.6rem; }
			.tool .range span { min-height: 38px; padding: 0 0.9rem; }
			.calendar { overflow: hidden; }
			.calendar svg { display: block; }
			.calendar text { fill: var(--text-muted); font-size: 11px; }
						.calendar .off { fill: color-mix(in srgb, var(--text) 9%, var(--bg)); }
			.calendar .r0 { fill: color-mix(in srgb, var(--brand) 55%, var(--bg)); }
			.calendar .r1 { fill: color-mix(in srgb, var(--brand) 32%, var(--bg)); }
			.calendar .r2 { fill: color-mix(in srgb, var(--brand) 48%, var(--bg)); }
			.calendar .r3 { fill: color-mix(in srgb, var(--brand) 64%, var(--bg)); }
			.calendar .r4 { fill: color-mix(in srgb, var(--brand) 82%, var(--bg)); }
			.calendar .r5 { fill: var(--brand); }
			.legend { display: flex; align-items: center; gap: 4px; margin-top: 0.5rem !important; font-size: 0.9rem !important; }
			.legend i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; }
			.legend span { margin: 0 0.3rem; }
			.chart circle { fill: color-mix(in srgb, var(--brand) 45%, transparent); }
			.block { margin-top: 2rem !important; }
			.top-emojis { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0; padding: 0; list-style: none; }
			.top-places { display: grid; gap: 0.4rem; margin: 0; padding: 0; list-style: none; }
			.top-places li { display: flex; justify-content: space-between; gap: 1rem; padding: 0.5rem 1rem; border-radius: 16px; background: var(--pill-bg); }
			.top-emojis li { display: flex; align-items: center; gap: 0.5rem; padding: 0.35rem 0.9rem; border-radius: 20px; background: var(--pill-bg); font-weight: 600; }
'''
dice='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="8.5" cy="8.5" r="1.2" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.2" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.2" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.2" fill="currentColor"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/></svg>'
legend=''.join(f'<i style="background: {c}"></i>' for c in ['color-mix(in srgb, var(--text) 9%, var(--bg))','color-mix(in srgb, var(--brand) 32%, var(--bg))','color-mix(in srgb, var(--brand) 64%, var(--bg))','var(--brand)'])
body=f'''		<nav class="nav" id="site-nav" data-logo></nav>

		<main class="tool">
			<img class="logo" src="../../assets/svg/journal.svg" alt="">
			<h1>Journal</h1>

			<div class="choices views" role="radiogroup" aria-label="View">
				<label><input type="radio" name="view" value="log" checked><span>Write</span></label>
				<label><input type="radio" name="view" value="history"><span>History</span></label>
				<label><input type="radio" name="view" value="progress"><span>Progress</span></label>
			</div>
			<div class="bar">
				<p class="sync muted" id="sync" role="status"></p>
			</div>

			<!-- ── Write ───────────────────────────── -->
			<section id="view-log" class="side-split">
				<div class="drafted" id="draft" hidden><span id="draft-text"></span><button type="button" id="discard">Discard</button></div>
				<div><label for="date">Date</label><input id="date" type="date" style="max-width: 22rem"></div>

				<!-- What you posted that day -->
				<article class="posted" id="posted" hidden>
					<div id="posted-body"></div>
					<div class="row"><button type="button" id="edit">Edit</button></div>
				</article>

				<div class="form" id="form">
				<div class="editing" id="editing" hidden><span id="editing-text"></span></div>
				<div><label for="title">Title <span class="muted" style="font-weight: 400">(optional)</span></label><input id="title" type="text" maxlength="120" autocomplete="off"></div>
				<div>
					<label for="text">Entry</label>
					<textarea id="text" rows="5" placeholder="What happened today that you'll want to remember?"></textarea>
					<p class="under muted"><span id="draft-status" role="status"></span><span id="words"></span></p>
				</div>
				<div>
					<label for="location">Location <span class="muted" style="font-weight: 400">(optional)</span></label>
					<div class="place-row">
						<input id="location" type="text" list="places" maxlength="120" autocomplete="off" placeholder="Type a place, or tap the pin">
						<button type="button" id="locate" aria-label="Fill in where I am"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg></button>
					</div>
					<datalist id="places"></datalist>
					<p class="under muted" id="locate-status" role="status"></p>
				</div>
				<div role="group" aria-labelledby="emoji-label">
					<span class="label" id="emoji-label">Emoji <span class="muted" style="font-weight: 400">(optional)</span></span>
					<div class="emoji-row">
						<div class="choices" id="emojis"></div>
						<div class="own">
							<input type="radio" id="own-radio" tabindex="-1" aria-hidden="true">
							<input type="text" id="own-emoji" placeholder="+" aria-label="Your own emoji" aria-describedby="emoji-error" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="done">
						</div>
					</div>
					<p class="emoji-error" id="emoji-error" role="alert"></p>
				</div>
				<div role="group" aria-labelledby="rating-label">
					<span class="label" id="rating-label">Rating <span class="muted" style="font-weight: 400">(optional)</span></span>
					<div class="rating-row"><div class="stars" id="stars" role="radiogroup" aria-labelledby="rating-label"></div><span class="muted" id="rating-text"></span></div>
				</div>
				<div class="row">
					<button type="button" class="main" id="save">Post</button>
					<button type="button" id="cancel" hidden>Cancel</button>
				</div>
				<div class="row" id="delete-row" hidden><button type="button" class="quiet" id="delete">Delete this entry</button></div>
				</div>
				<p class="status" id="status" role="status"></p>
				<div class="memories side" id="memories" hidden>
					<h2>On this day</h2>
					<div class="memory-list" id="memory-list"></div>
				</div>
			</section>

			<!-- ── History ─────────────────────────── -->
			<section id="view-history" hidden>
				<div class="search-row" role="search">
					<input id="search" type="text" placeholder="Search your journal" aria-label="Search" autocomplete="off" enterkeyhint="search">
					<button type="button" id="random">{dice}<span>Random</span></button>
				</div>
				<div class="filters">
					<select id="filter-emoji" aria-label="Emoji"></select>
					<select id="filter-rating" aria-label="Rating">
						<option value="">Any rating</option>
						<option value="5">★★★★★</option>
						<option value="4">★★★★ and up</option>
						<option value="3">★★★ and up</option>
						<option value="2">★★ and up</option>
					</select>
				</div>
				<select id="jump" aria-label="Go to a month"></select>
				<p class="found muted" id="found" role="status"></p>
				<div id="history"></div>
				<div class="row"><button type="button" id="more-history" hidden>Show older</button></div>
			</section>

			<!-- ── Progress ────────────────────────── -->
			<section id="view-progress" hidden>
				<h2>Last six months</h2>
				<div class="calendar" id="calendar"></div>
				<p class="legend muted"><span style="margin-left: 0">Not written</span>{legend}<span>5 stars</span></p>
				<dl class="stats" id="stats"></dl>
				<div class="block" id="chart-box" hidden>
					<h2>Ratings</h2>
					<div class="choices range" role="radiogroup" aria-label="Range">
						<label><input type="radio" name="range" value="30"><span>Month</span></label>
						<label><input type="radio" name="range" value="91" checked><span>3 months</span></label>
						<label><input type="radio" name="range" value="365"><span>Year</span></label>
						<label><input type="radio" name="range" value="all"><span>All</span></label>
					</div>
					<div class="chart" id="chart"></div>
				</div>
				<div class="block" id="place-box" hidden>
					<h2>Where you've written from</h2>
					<ul class="top-places" id="top-places"></ul>
				</div>
				<div class="block" id="emoji-box" hidden>
					<h2>Most used emojis</h2>
					<ul class="top-emojis" id="top-emojis"></ul>
				</div>
			</section>

{foot}
			<!-- ── Reading one entry ───────────────── -->
			<dialog id="reader" aria-labelledby="reader-title">
				<div class="dialog-head"><h2 id="reader-title"></h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<div id="reader-body"></div>
					<div class="row"><button type="button" id="reader-another">{dice}<span style="margin-left: 0.45rem">Another</span></button><button type="button" id="reader-edit">Edit</button></div>
				</div>
			</dialog>

			<div class="drop" id="drop" hidden><div>Drop a CSV to import it</div></div>

			<!-- ── Importing ───────────────────────── -->
			<dialog id="importer" aria-labelledby="import-title">
				<div class="dialog-head"><h2 id="import-title">Import</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<p id="import-text" role="status"></p>
					<p class="muted" id="import-more"></p>
					<div class="row"><button type="button" class="main" id="import-go">Import</button><button type="button" id="import-skip" hidden>Keep mine</button><button type="button" id="import-cancel">Cancel</button></div>
				</div>
			</dialog>

			<!-- ── Settings ────────────────────────── -->
			<dialog id="settings" aria-labelledby="settings-title">
				<div class="dialog-head"><h2 id="settings-title">Settings</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">Sync</h3>
					<p class="muted">Keeps your entries on all your devices. The <button type="button" class="link" data-open-guide>Guide</button> shows how to set it up.</p>
					<p class="sheet-state" id="sheet-state"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span id="sheet-state-text"></span></p>
					<div><label for="url">Script address</label><input id="url" type="url" placeholder="https://script.google.com/macros/s/…/exec" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div><label for="key">Key</label><input id="key" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div class="row"><button type="button" class="main" id="connect">Save</button><button type="button" id="edit-sheet">Edit</button></div>
					<div class="row" id="disconnect-row"><button type="button" class="quiet" id="disconnect" hidden>Disconnect this device</button></div>
					<p class="muted" id="connect-status" role="status"></p>

					<h3>Import</h3>
					<p class="muted">Bring in entries from a CSV file, or drop one anywhere on the page. The <button type="button" class="link" data-open-guide="guide-import">Guide</button> shows how to lay it out.</p>
					<div class="row"><button type="button" id="import-pick">Choose a CSV</button></div>
					<input type="file" id="import-file" accept=".csv,.tsv,.txt,text/csv" hidden>

					<h3>Backup</h3>
					<p class="muted">Everything on this device, as a spreadsheet file. It imports back as it is.</p>
					<div class="row"><button type="button" id="export">Download CSV</button></div>
				</div>
			</dialog>

			<!-- ── Guide ───────────────────────────── -->
			<dialog id="guide" aria-labelledby="guide-title">
				<div class="dialog-head"><h2 id="guide-title">Guide</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">The idea</h3>
					<p>This follows Matthew Dicks' "Homework for Life" from his book <i>Storyworthy</i>. At the end of each day, ask yourself which moment from today you'd tell as a story if you had to, then write it down. A sentence or two is plenty.</p>
					<p>Most days feel like nothing happened. Doing this every day trains you to notice the small moments, and over time it becomes a record of a life you'd otherwise forget.</p>

					<h3>Writing</h3>
					<p>One entry a day. Write it and tap <b>Post</b>. After that, the day shows what you posted; tap <b>Edit</b> to change it, then <b>Save changes</b> or <b>Cancel</b>. Deleting is in Edit too. The title, emoji and rating are all optional.</p>
					<p>What you type is kept as a draft on this device as you go, so closing the page or switching days won't lose it. It goes to your Sheet when you post or save.</p>

					<h3>Stars</h3>
					<p>Tap a star once for a full star, again for a half star, and a third time to clear the rating.</p>

					<h3>Location</h3>
					<p>Type a place, pick one you've used before from the suggestions, or tap the pin to fill in where you are. The pin asks your browser for your location, then looks up the town's name on OpenStreetMap; that only happens when you tap it. Entries with a pinned location get a map link.</p>

					<h3>Emoji</h3>
					<p>Your last five emojis are ready to tap. For another, tap the dashed pill and type one: on a phone, switch to the emoji keyboard; on Windows, press <b>Win + .</b>; on a Mac, press <b>Ctrl + Cmd + Space</b>. It takes one emoji only. Tap a picked emoji again to unpick it.</p>

					<h3>Looking back</h3>
					<p><b>On this day</b>, under Write, shows what you wrote on this date in past years, and on this day of the month over the past year.</p>
					<p><b>History</b> lets you search, filter by emoji or rating, and jump to any month. <b>Random</b> opens an entry at random. Tap <b>Another</b> to keep going.</p>
					<p><b>Progress</b> shows the days you've written, your streaks, your ratings over time and your most used emojis. A streak still counts today until the day is over.</p>

					<h3 id="guide-import">Importing from a CSV</h3>
					<p>In Settings, tap <b>Choose a CSV</b>, or drop the file anywhere on the page. You'll see how many entries it found before anything changes.</p>
					<p>The first row has to be column names. Their order doesn't matter, capitals don't matter, and any other columns are ignored.</p>
					<dl class="cols">
						<dt>Date (needed)</dt><dd>Year, month, day, like 2025-03-14. 2025/3/14 works too.</dd>
						<dt>Entry (needed)</dt><dd>What you wrote. Line breaks are fine inside quotes.</dd>
						<dt>Title</dt><dd>Optional.</dd>
						<dt>Emoji</dt><dd>Optional. One emoji; anything else is left off.</dd>
						<dt>Rating</dt><dd>Optional. A number from 0 to 5, in halves like 3.5, or stars like ★★★½.</dd>
						<dt>Location</dt><dd>Optional. A place name, like Regina, Saskatchewan. Latitude and Longitude columns add a map link.</dd>
					</dl>
					<p>For example:</p>
					<pre class="example">Date,Title,Entry,Emoji,Rating
2025-03-14,First snow,"The dog ran in circles, then lay down in it.",❄️,4.5
2025-03-15,,Coffee with Dad. He finally told the fishing story.,☕,4</pre>
					<p>Put quotes around an entry that has commas or line breaks in it. Spreadsheet apps do this for you: in Google Sheets choose <b>File → Download → CSV</b>, and in Excel save as <b>CSV UTF-8</b> so emojis come through. Semicolon and tab separated files work too.</p>
					<p>It's one entry a day, so if a day is in the file twice, the last one is used. If the file has days you've already written, you choose whether to replace them or keep what you have. Rows without a date or an entry, or dated in the future, are skipped, and you'll be told how many.</p>
					<p>Other names work for columns too: Day for Date; Text, Journal, Body or Notes for Entry; Stars for Rating; Place for Location.</p>

					<h3>Saving</h3>
					<p>Entries save on this device right away, even offline, and go to your Google Sheet when you're online, in a tab called "Journal".</p>

					<h3 id="guide-setup">Setting up your Google Sheet</h3>
					<p>Use a new Sheet for your journal, apart from the trackers'. The script is the same one.</p>
					<ol>
						<li>Make a new Google Sheet, at <a href="https://sheets.new" target="_blank" rel="noopener">sheets.new</a>.</li>
						<li>Choose <b>Extensions → Apps Script</b>. Delete what's there and paste in the script. <button type="button" id="copy-script" style="display: inline-flex; min-height: 36px; margin-top: 0.4rem">Copy the script</button></li>
						<li>Save, pick <b>setup</b> beside <b>Run</b>, and tap Run. Allow it (choose <b>Advanced → Go to … (unsafe)</b>, since Google hasn't reviewed your own script).</li>
						<li>Copy the key from the <b>Execution log</b>.</li>
						<li>Choose <b>Deploy → New deployment → Web app</b>, with <b>Execute as</b> Me and <b>Who has access</b> Anyone. Copy the address.</li>
						<li>Paste the address and key into Settings and tap Save. Do this once on each device.</li>
					</ol>

					<h3>Privacy</h3>
					<p>Your entries go only to your own Google Sheet, and are kept on this device so it works offline. Only someone with the key can read or change them through the script.</p>
				</div>
			</dialog>
		</main>

'''
make('journal','Journal','A line or two a day.','#0e7c86','#5ccfd9','''	Journal: raiwet.ca/projects/personal/journal/
	One entry a day with an optional title, emoji and rating, in the spirit of
	Matthew Dicks' Homework for Life. Saves on the device first, then to its own
	Google Sheet (../../assets/gs/sheet-script.gs), in a tab called "Journal".''',css,body,open('build/journal.js').read())
p='./docs/personal/journal/index.html';t=open(p).read()
t=t.replace("connect-src 'none'","connect-src 'self' https://script.google.com https://script.googleusercontent.com https://nominatim.openstreetmap.org")
t=t.replace('<meta name="viewport"','<meta name="robots" content="noindex">\n\t\t<meta name="viewport"',1)
open(p,'w').write(t)
