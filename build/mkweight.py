import sys,re;sys.path.insert(0,'build')
from mkhead import make
src=open('build/mkwork.py').read()
base=re.search(r"css='''(.*?)'''",src,re.S).group(1)
cut=base.index('			/* − number + */');keep_end=base.index('			.units {')
base=base[:cut]+base[keep_end:]   # drop the set grid
css=base+'''			.weigh { display: grid; grid-template-columns: 52px 1fr 52px; align-items: center; max-width: 22rem; border: 2px solid var(--brand); background: var(--box-bg); border-radius: var(--box-radius); overflow: hidden; }
			.tool .weigh button { min-height: 44px; padding: 0; border: 0; border-radius: 0; font-size: 1.5rem; font-weight: 400; }
			.weigh div { display: flex; align-items: baseline; justify-content: center; gap: 0.35rem; }
			.tool .weigh input { width: 5.5ch; min-height: 44px; padding: 0; border: 0; border-radius: 0; background: none; font-size: 1.35rem; font-weight: 700; text-align: right; }
			.weigh span { font-size: 1.1rem; }
			.tool .weigh :focus-visible { outline-offset: -3px; }
			.weigh-row { display: flex; flex-wrap: wrap; align-items: center; gap: 0.8rem 1.2rem; }
			.live { min-height: 1.6rem; margin-top: 0.5rem !important; }
			.goal-note { margin-top: 0.2rem !important; }
			.more summary { cursor: pointer; font-weight: 600; }
			.more summary::marker { color: var(--brand); }
			.more .fields { margin-top: 0.8rem; }
			.entry .change { display: inline !important; font-weight: 400; }
			.range { margin-bottom: 0.5rem; }
			.tool .range span { min-height: 38px; padding: 0 0.9rem; }
			.chart .goal { stroke: var(--text); stroke-width: 1.5; stroke-dasharray: 6 5; opacity: 0.55; }
			.chart .goal-label { fill: var(--text); font-weight: 600; }
			.chart circle { fill: color-mix(in srgb, var(--brand) 45%, transparent); }
			.goal-box { margin-top: 1.8rem !important; }
			.goal-head { margin: 0 0 0.5rem; }
			.meter { height: 12px; border-radius: 6px; background: var(--pill-bg); overflow: hidden; }
			.meter span { display: block; height: 100%; border-radius: 6px; background: var(--brand); }
			#clear-goal-row { margin-top: -0.4rem; }
			#clear-goal-row:has([hidden]) { display: none; }
			#height-status:empty, #goal-status:empty { display: none; }
			/* Importing */
			.drop { position: fixed; inset: 0; z-index: 10; display: flex; align-items: center; justify-content: center; padding: 1.5rem; background: color-mix(in srgb, var(--bg) 80%, transparent); -webkit-backdrop-filter: blur(4px); backdrop-filter: blur(4px); pointer-events: none; }
			.drop div { padding: 2.2rem 2rem; border: 3px dashed var(--brand); border-radius: 24px; background: var(--bg); font-size: 1.15rem; font-weight: 600; text-align: center; }
			.example { overflow-x: auto; padding: 0.8rem 1rem; border-radius: 14px; background: var(--pill-bg); font-size: 0.85rem; line-height: 1.5; white-space: pre; }
			.cols { margin: 0.4rem 0; }
			.cols dt { font-weight: 600; }
			.cols dd { margin: 0 0 0.5rem; }
			.height-ft { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; }
'''
body='''		<nav class="nav" id="site-nav" data-logo></nav>

		<main class="tool">
			<img class="logo" src="../../assets/svg/weight-tracker.svg" alt="">
			<h1>Weight Tracker</h1>

			<div class="choices views" role="radiogroup" aria-label="View">
				<label><input type="radio" name="view" value="log" checked><span>Log</span></label>
				<label><input type="radio" name="view" value="history"><span>History</span></label>
				<label><input type="radio" name="view" value="progress"><span>Progress</span></label>
			</div>
			<div class="bar">
				<p class="sync muted" id="sync" role="status"></p>
			</div>

			<!-- ── Log ─────────────────────────────── -->
			<section id="view-log" class="side-split">
				<div class="editing" id="editing" hidden><span id="editing-text"></span></div>
				<div><label for="date">Date</label><input id="date" type="date" style="max-width: 22rem"></div>
				<div>
					<label for="weight">Weight</label>
					<div class="weigh-row">
						<div class="weigh">
							<button type="button" id="minus" aria-label="Less">−</button>
							<div><input id="weight" type="text" inputmode="decimal" autocomplete="off"><span id="weight-unit">kg</span></div>
							<button type="button" id="plus" aria-label="More">+</button>
						</div>
					</div>
					<p class="live muted" id="live"></p>
					<p class="goal-note muted" id="goal-note" hidden></p>
				</div>
				<details class="more" id="more">
					<summary>Body fat and waist (optional)</summary>
					<div class="fields">
						<div><label for="fat">Body fat (%)</label><input id="fat" type="text" inputmode="decimal" autocomplete="off"></div>
						<div>
							<label for="waist">Waist</label><input id="waist" type="text" inputmode="decimal" autocomplete="off">
							<div class="units choices">
								<label><input type="radio" name="waist-unit" value="cm" checked><span>cm</span></label>
								<label><input type="radio" name="waist-unit" value="in"><span>in</span></label>
							</div>
						</div>
					</div>
				</details>
				<div><label for="notes">Notes</label><textarea id="notes" rows="2" style="resize: none; overflow: hidden"></textarea></div>
				<div class="row">
					<button type="button" class="main" id="save">Save</button>
					<button type="button" id="delete" hidden>Delete</button>
				</div>
				<div class="side lately desk-only" id="lately" hidden>
					<h2>Lately</h2>
					<div class="chart" id="side-chart"></div>
					<dl class="stats" id="side-stats"></dl>
					<div class="goal-box" id="side-goal"></div>
				</div>
			</section>

			<!-- ── History ─────────────────────────── -->
			<section id="view-history" hidden>
				<div id="history" class="history-cols"></div>
				<div class="row"><button type="button" id="more-history" hidden>Show more</button></div>
			</section>

			<!-- ── Progress ────────────────────────── -->
			<section id="view-progress" hidden>
				<div class="choices range" role="radiogroup" aria-label="Range">
					<label><input type="radio" name="range" value="30"><span>Month</span></label>
					<label><input type="radio" name="range" value="91" checked><span>3 months</span></label>
					<label><input type="radio" name="range" value="365"><span>Year</span></label>
					<label><input type="radio" name="range" value="all"><span>All</span></label>
				</div>
				<div class="chart" id="chart"></div>
				<dl class="stats" id="stats"></dl>
				<div class="goal-box" id="goal-stats"></div>
			</section>

			<div class="foot">
				<div id="toast-home"><div class="toast" id="toast" role="status" aria-live="polite"><span id="toast-text"></span><button type="button" id="toast-undo" hidden>Undo</button></div></div>
				<div class="nudge" id="nudge" role="note" hidden>
					<p>Connect a Google Sheet, so everything is saved there and on your other devices.</p>
					<p><button type="button" class="link" id="nudge-settings">Open Settings</button> · <button type="button" class="link" data-open-guide>How to set it up</button></p>
					<button type="button" class="nudge-close" id="nudge-close" aria-label="Hide this">×</button>
				</div>
				<button type="button" id="open-settings"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg><span>Settings</span></button>
				<button type="button" id="open-guide"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/></svg><span>Guide</span></button>
			</div>

			<div class="drop" id="drop" hidden><div>Drop a file to import weigh-ins</div></div>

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
					<p class="muted">Keeps your weigh-ins on all your devices. The <button type="button" class="link" data-open-guide>Guide</button> shows how to set it up.</p>
					<p class="sheet-state" id="sheet-state"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span id="sheet-state-text"></span></p>
					<div><label for="url">Script address</label><input id="url" type="url" placeholder="https://script.google.com/macros/s/…/exec" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div><label for="key">Key</label><input id="key" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div class="row"><button type="button" class="main" id="connect">Save</button><button type="button" id="edit-sheet">Edit</button></div>
					<div class="row" id="disconnect-row"><button type="button" class="quiet" id="disconnect" hidden>Disconnect this device</button></div>
					<p class="muted" id="connect-status" role="status"></p>

					<h3>Weight unit</h3>
					<div class="choices">
						<label><input type="radio" name="unit" value="kg"><span>kg</span></label>
						<label><input type="radio" name="unit" value="lb"><span>lb</span></label>
					</div>

					<h3>Height, for BMI</h3>
					<div class="choices">
						<label><input type="radio" name="height-unit" value="cm"><span>cm</span></label>
						<label><input type="radio" name="height-unit" value="ft"><span>ft and in</span></label>
					</div>
					<div id="height-cm-box"><label for="height-cm">Height (cm)</label><input id="height-cm" type="text" inputmode="decimal" autocomplete="off"></div>
					<div id="height-ft-box" class="height-ft" hidden>
						<div><label for="height-ft">Feet</label><input id="height-ft" type="text" inputmode="numeric" autocomplete="off"></div>
						<div><label for="height-in">Inches</label><input id="height-in" type="text" inputmode="decimal" autocomplete="off"></div>
					</div>
					<div class="row"><button type="button" class="main" id="save-height">Save height</button><button type="button" id="edit-height">Edit</button></div>
					<p class="muted" id="height-status" role="status"></p>

					<h3>Goal</h3>
					<div class="pair">
						<div><label for="goal">Goal weight (<span id="goal-unit">kg</span>)</label><input id="goal" type="text" inputmode="decimal" autocomplete="off"></div>
						<div><label for="goal-date">By date (optional)</label><input id="goal-date" type="date"></div>
					</div>
					<div class="row"><button type="button" class="main" id="save-goal">Save goal</button><button type="button" id="edit-goal">Edit</button></div>
					<div class="row" id="clear-goal-row"><button type="button" class="quiet" id="clear-goal" hidden>Clear goal</button></div>
					<p class="muted" id="goal-status" role="status"></p>

					<h3>Import</h3>
					<p class="muted">Bring in weigh-ins from a CSV, or from an Apple Health or Google Health export. You can also drop the file anywhere on the page. The <button type="button" class="link" data-open-guide="guide-import">Guide</button> shows how.</p>
					<div class="row"><button type="button" id="import-pick">Choose a file</button></div>
					<input type="file" id="import-file" accept=".csv,.tsv,.txt,.zip,.xml,.json,text/csv,application/zip" hidden>

					<h3>Backup</h3>
					<p class="muted">Everything on this device, as a spreadsheet file. It imports back as it is.</p>
					<div class="row"><button type="button" id="export">Download CSV</button></div>
				</div>
			</dialog>

			<!-- ── Guide ───────────────────────────── -->
			<dialog id="guide" aria-labelledby="guide-title">
				<div class="dialog-head"><h2 id="guide-title">Guide</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">Weighing in</h3>
					<p>Your last weight is filled in, so most days you just tap − or + and Save. Picking a day you've already logged opens it to change.</p>
					<p>For numbers you can compare, weigh yourself at the same time each day, like first thing in the morning.</p>
					<p>Pick kg or lb in Settings. Switching converts everything, past weigh-ins included. Your Sheet also gets every weight in kg.</p>

					<h3>The 7-day average</h3>
					<p>Weight goes up and down a kilo or two from day to day with water and food. The line on the chart averages each day with the six before it, so it shows where you're really heading. Goal stats use it too.</p>
					<p><b>Weekly trend</b> is how fast that's changing, from your last four weeks of weigh-ins.</p>

					<h3>BMI</h3>
					<p>Worked out from your weight and the height in Settings. It's a rough guide: 18.5 to 24.9 is the usual healthy range, but it doesn't account for muscle, so very fit people often score high.</p>

					<h3>Goal</h3>
					<p>Set a goal weight, and a date if you like, in Settings. Progress then shows how far you've come since you set it, when you'd get there at your current rate, and what it would take to make your date.</p>

					<h3>Saving</h3>
					<p>Weigh-ins save on this device right away, even offline, and go to your Google Sheet when you're online. They go in a tab called "Body weight", and your height, goal and units in "Weight settings", so every device you connect gets them.</p>

					<h3 id="guide-import">Importing weigh-ins</h3>
					<p>In Settings, tap <b>Choose a file</b>, or drop the file anywhere on the page. It reads a CSV, an Apple Health export or a Google Health export. You'll see how many weigh-ins it found before anything changes, and the file is read on your device; it isn't uploaded anywhere.</p>

					<h3 id="guide-apple">From Apple Health</h3>
					<ol>
						<li>Open the <b>Health</b> app on your iPhone.</li>
						<li>Tap your picture or initials at the top right.</li>
						<li>Tap <b>Export All Health Data</b>, then <b>Export</b>. It can take a few minutes.</li>
						<li>Choose <b>Save to Files</b> and save <b>export.zip</b>.</li>
						<li>Here, in Settings, tap <b>Choose a file</b> and pick export.zip.</li>
					</ol>
					<p>It brings in your weight, plus body fat and waist where you have them, one weigh-in a day (the last one that day). Apple exports everything in one file, which can be very large, so reading it can take a minute.</p>

					<h3 id="guide-google">From Google Health</h3>
					<ol>
						<li>In the <b>Google Health</b> app, tap your picture, then <b>Settings → Manage data and privacy → Export your data</b>. On a computer, go to <a href="https://takeout.google.com" target="_blank" rel="noopener">takeout.google.com</a> instead.</li>
						<li>Tap <b>Deselect all</b>, then tick <b>Google Health</b>.</li>
						<li>Tap <b>Next step</b>, choose <b>.zip</b>, and tap <b>Create export</b>.</li>
						<li>Google emails you when it's ready, which can take hours. Download the zip; the link expires after a while.</li>
						<li>Here, in Settings, tap <b>Choose a file</b> and pick the zip.</li>
					</ol>
					<p>It finds the weight files inside and brings in your weight and body fat. If the file doesn't say whether weights are kg or lb, it works it out from the BMI in the file and your height, or uses your unit from Settings. If Google splits a big export into several zips, try each one. An old Fitbit export works the same way.</p>

					<h3 id="guide-csv">From a CSV</h3>
					<p>The first row has to be column names. Their order doesn't matter, capitals don't matter, and any other columns are ignored.</p>
					<dl class="cols">
						<dt>Date (needed)</dt><dd>Year, month, day, like 2025-03-14. 2025/3/14 works too.</dd>
						<dt>Weight (needed)</dt><dd>A number. Add the unit after it (84.2 kg, 185 lb), or use a Unit column, or name the column Weight (kg) or Weight (lb). With none of those, it uses your unit from Settings.</dd>
						<dt>Unit</dt><dd>Optional. kg or lb.</dd>
						<dt>Body fat (%)</dt><dd>Optional. A number like 22.5.</dd>
						<dt>Waist</dt><dd>Optional. A number, with a Waist unit column of cm or in. Without one, under 70 counts as inches and 70 or more as cm.</dd>
						<dt>Notes</dt><dd>Optional.</dd>
					</dl>
					<p>For example:</p>
					<pre class="example">Date,Weight,Unit,Body fat (%),Notes
2025-03-14,86.4,kg,24.1,After a long weekend
2025-03-15,190.2,lb,,</pre>
					<p>Put quotes around notes with commas in them. Spreadsheet apps do this for you: in Google Sheets choose <b>File → Download → CSV</b>, and in Excel save as <b>CSV UTF-8</b>. Semicolon and tab separated files work too, and a CSV downloaded from Settings imports straight back.</p>
					<p>It's one weigh-in a day, so if a day is in the file twice, the last one is used. If the file has days you've already logged, you choose whether to replace them or keep what you have. Rows without a date or a weight that makes sense, or dated in the future, are skipped, and you'll be told how many.</p>

					<h3 id="guide-setup">Setting up your Google Sheet</h3>
					<p>Use a new Sheet for your weight, apart from the workout tracker's. The script is the same one.</p>
					<ol>
						<li>Make a new Google Sheet, at <a href="https://sheets.new" target="_blank" rel="noopener">sheets.new</a>.</li>
						<li>Choose <b>Extensions → Apps Script</b>. Delete what's there and paste in the script. <button type="button" id="copy-script" style="display: inline-flex; min-height: 36px; margin-top: 0.4rem">Copy the script</button></li>
						<li>Save, pick <b>setup</b> beside <b>Run</b>, and tap Run. Allow it (choose <b>Advanced → Go to … (unsafe)</b>, since Google hasn't reviewed your own script).</li>
						<li>Copy the key from the <b>Execution log</b>.</li>
						<li>Choose <b>Deploy → New deployment → Web app</b>, with <b>Execute as</b> Me and <b>Who has access</b> Anyone. Copy the address.</li>
						<li>Paste the address and key into Settings and tap Save. Do this once on each device.</li>
					</ol>

					<h3>Privacy</h3>
					<p>Your weigh-ins go only to your own Google Sheet, and are kept on this device so it works offline.</p>
				</div>
			</dialog>
		</main>

'''
make('weight-tracker','Weight Tracker','Track your weight, BMI and goal.','#b06a0b','#f5b04a','''	Weight Tracker: raiwet.ca/projects/personal/weight-tracker/
	Logs daily weight with BMI, a 7-day average, trends and goal stats. Saves on
	the device first, then to its own Google Sheet
	(../../assets/gs/sheet-script.gs), in the tabs "Body weight" and "Weight settings".''',css,body,open('build/weight.js').read())
p='./docs/personal/weight-tracker/index.html';t=open(p).read()
t=t.replace("connect-src 'none'","connect-src 'self' https://script.google.com https://script.googleusercontent.com")
t=t.replace('<meta name="viewport"','<meta name="robots" content="noindex">\n\t\t<meta name="viewport"',1)
open(p,'w').write(t)
