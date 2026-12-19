import sys,re,os;sys.path.insert(0,'/home/claude/build')
from mkhead import make
src=open('build/mkwork.py').read()
base=re.search(r"css='''(.*?)'''",src,re.S).group(1)
cut=base.index('			/* − number + */');keep_end=base.index('			.units {')
base=base[:cut]+base[keep_end:]
wsrc=open('build/mkweight.py').read()
foot=re.search(r'(\t\t\t<div class="foot">.*?\n\t\t\t</div>\n)',wsrc,re.S).group(1)
MJ=open('build/mkjournal.py').read()
importcss=MJ[MJ.index('			/* Importing */'):MJ.index('			.cols dd {')]
importcss+=MJ[MJ.index('			.cols dd {'):MJ.index('\n',MJ.index('			.cols dd {'))+1]

css=base+importcss+'''			.label { display: block; margin: 0 0 0.4rem; font-size: 1rem; font-weight: 600; }
			.form > * + * { margin-top: 1rem; }
			.two { display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem; }
			@media (max-width: 460px) { .two { grid-template-columns: 1fr; } }
			.tool #notes { resize: none; overflow: hidden; }
			.cats { display: flex; flex-wrap: wrap; gap: 0.5rem; }
			.hint { margin: 0.5rem 0 0 !important; font-size: 0.95rem !important; }
			.check { display: flex; align-items: center; gap: 0.6rem; font-weight: 400 !important; cursor: pointer; }
			.check input { width: 22px; height: 22px; margin: 0; accent-color: var(--brand); }
			.credits-line { margin: 0.4rem 0 0 !important; font-weight: 600; min-height: 1.4rem; }
			.tool button.quiet { flex: 0 1 auto; border-color: transparent; color: var(--text-muted); font-weight: 400; text-decoration: underline; text-underline-offset: 0.2em; }
			.small { font-size: 0.95rem !important; }
			.warn { padding: 0.6rem 1rem; border-radius: 14px; border: 2px dashed var(--brand); font-size: 0.95rem !important; }
			.log-summary { margin-top: 2rem !important; padding: 1rem 1.1rem; border-radius: 20px; background: var(--pill-bg); }
			.log-summary p { margin: 0 0 0.6rem; }
			.log-summary a { color: inherit; }

			/* Progress toward the year's requirements */
			.meters { display: grid; gap: 0.55rem; margin: 1rem 0 0; }
			.meters.compact { margin: 0; }
			.meter-row { display: grid; grid-template-columns: 6.2rem 1fr auto 1.2rem; align-items: center; gap: 0.7rem; }
			.meter-label { font-weight: 600; }
			.meter { height: 12px; overflow: hidden; border-radius: 6px; background: color-mix(in srgb, var(--brand) 16%, var(--bg)); }
			.log-summary .meter { background: var(--bg); }
			.meter i { display: block; height: 100%; border-radius: 6px; background: color-mix(in srgb, var(--brand) 55%, var(--bg)); }
			.meter-row.ok .meter i { background: var(--brand); }
			.meter-value { font-size: 0.95rem; font-variant-numeric: tabular-nums; white-space: nowrap; }
			.meter-check { color: var(--brand); font-weight: 700; }

			/* History */
			.search-row input { width: 100%; }
			.filters { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; }
			.found:empty { display: none; }
			.year-name { margin: 1.8rem 0 0.2rem !important; font-size: 1.2rem; }
			.year-name span { font-size: 0.95rem; font-weight: 400; }
			.act { padding: 0.9rem 0; border-top: 1px solid var(--pill-bg); }
			.act-head { display: flex; align-items: center; justify-content: space-between; gap: 0.8rem; }
			.act-head > div { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3rem 0.6rem; }
			.tool .act-head button { flex: none; min-height: 38px; padding: 0.2rem 0.9rem; font-weight: 400; }
			.act-title { display: block; margin-top: 0.35rem; font-size: 1.05rem; overflow-wrap: anywhere; }
			.act p { margin: 0.2rem 0 0; overflow-wrap: anywhere; }
			.act a { color: inherit; }
			.notes { white-space: pre-wrap; }
			.tag { padding: 0.05rem 0.6rem; border: 1.5px solid color-mix(in srgb, var(--brand) 45%, var(--bg)); border-radius: 10px; font-size: 0.85rem; }
			.tag.ver { border-color: transparent; background: var(--pill-bg); }
			.tag.eth { border-color: transparent; background: var(--brand); color: var(--brand-ink); }

			/* Years */
			.years-pick { display: flex; flex-wrap: wrap; gap: 0.5rem; }
			.tool .years-pick span { min-height: 38px; padding: 0 0.95rem; }
			.year-head { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 1rem; margin-top: 1.4rem; }
			.year-head h2 { margin: 0; font-size: 1.6rem; }
			.badge { padding: 0.2rem 0.8rem; border: 2px dashed color-mix(in srgb, var(--brand) 55%, var(--bg)); border-radius: 16px; font-size: 0.9rem; font-weight: 600; }
			.badge.ok { border: 2px solid var(--brand); background: var(--brand); color: var(--brand-ink); }
			.badge.bad { border-style: solid; }
			.card { margin-top: 1.6rem !important; }
			.card > * + * { margin-top: 0.7rem; }
			.card h3 { margin: 0; font-size: 1.15rem; }
			.table-wrap { overflow-x: auto; }
			.grid { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
			.grid th, .grid td { padding: 0.45rem 0.5rem; border-bottom: 1px solid var(--pill-bg); text-align: right; }
			.grid th:first-child, .grid td:first-child { text-align: left; }
			.grid thead th { font-size: 0.85rem; color: var(--text-muted); font-weight: 600; }
			.grid tbody th { font-weight: 400; white-space: nowrap; }
			.grid .total th, .grid .total td { border-bottom: 0; font-weight: 700; }
			.tool .claim-input { width: 4.2rem; min-height: 38px; padding: 0 0.5rem; border-radius: var(--box-radius); text-align: right; }
			.tool .claim-input:disabled { opacity: 0.4; }
			.req-list { margin: 0.4rem 0 0.8rem; padding: 0; list-style: none; }
			.req-list li { display: flex; align-items: center; justify-content: space-between; gap: 0.8rem; padding: 0.3rem 0; border-bottom: 1px solid var(--pill-bg); }
			.plan > div label { margin-bottom: 0.35rem; }
			.plan textarea { resize: none; overflow: hidden; }
			.print-row { margin-top: 2rem !important; }
			.tool .print-row button { display: inline-flex; align-items: center; gap: 0.5rem; }
			.print-row svg { fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }

			/* Printing a year: only the report shows */
			#print-sheet { display: none; }
			@media print {
				@page { margin: 14mm 12mm; }
				body > *:not(main), main > *:not(#print-sheet), .nav { display: none !important; }
				html, body, main { margin: 0 !important; padding: 0 !important; background: #fff !important; color: #111 !important; }
				main.tool { max-width: none !important; width: auto !important; }
				#print-sheet { display: block; font: 10pt/1.4 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; color: #111; }
				#print-sheet h1 { margin: 0; font-size: 17pt; }
				#print-sheet h2 { margin: 14pt 0 5pt; font-size: 12pt; break-after: avoid; }
				#print-sheet table { width: 100%; border-collapse: collapse; margin: 0; }
				#print-sheet th, #print-sheet td { padding: 3pt 5pt; border: 0.6pt solid #999; text-align: left; vertical-align: top; }
				#print-sheet thead th { background: #eee; }
				#print-sheet tr { break-inside: avoid; }
				#print-sheet .p-details th, #print-sheet .p-details td { border: 0; padding: 1pt 8pt 1pt 0; }
				#print-sheet .p-details td:first-child { width: 9em; color: #555; }
				#print-sheet .p-sub, #print-sheet .p-note, #print-sheet .p-foot { margin: 2pt 0 8pt; color: #555; font-size: 9pt; }
				#print-sheet .p-acts td:nth-child(1) { white-space: nowrap; }
				#print-sheet .p-eth { color: #555; }
				#print-sheet .p-pre { white-space: pre-wrap; }
				#print-sheet .p-cert { margin-top: 18pt; }
				#print-sheet .p-sign { display: flex; gap: 24pt; margin-top: 26pt; }
				#print-sheet .p-sign span { flex: 1; padding-top: 3pt; border-top: 0.8pt solid #111; font-size: 9pt; }
				#print-sheet .p-sign span:last-child { flex: 0 0 30%; }
			}
'''
printer='<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M6 14h12v7H6z"/></svg>'
opt=' <span class="muted" style="font-weight: 400">(optional)</span>'
body=f'''		<nav class="nav" id="site-nav" data-logo></nav>

		<main class="tool">
			<img class="logo" src="../../assets/svg/cpd-tracker.svg" alt="">
			<h1>CPD Tracker</h1>

			<div class="choices views" role="radiogroup" aria-label="View">
				<label><input type="radio" name="view" value="log" checked><span>Log</span></label>
				<label><input type="radio" name="view" value="history"><span>History</span></label>
				<label><input type="radio" name="view" value="years"><span>Years</span></label>
			</div>
			<div class="bar">
				<p class="sync muted" id="sync" role="status"></p>
			</div>

			<!-- ── Log an activity ─────────────────── -->
			<section id="view-log" class="side-split">
				<div class="editing" id="editing" hidden><span id="editing-text"></span></div>
				<div class="two">
					<div><label for="date">Date</label><input id="date" type="date"></div>
					<div><label for="end">Ended{opt}</label><input id="end" type="date"></div>
				</div>
				<div><label for="title">Activity</label><input id="title" type="text" maxlength="200" autocomplete="off" placeholder="Like: APEGS Ethics Module 2, Conflict of Interest"></div>
				<div><label for="org">Organizer or provider{opt}</label><input id="org" type="text" maxlength="120" autocomplete="off"></div>
				<div role="group" aria-labelledby="cat-label">
					<span class="label" id="cat-label">Category</span>
					<div class="choices cats" id="cats"></div>
					<p class="hint muted" id="cat-hint"></p>
				</div>
				<div id="kind-box" hidden><label for="kind">What kind</label><select id="kind"></select></div>
				<div>
					<label for="hours" id="hours-label">Hours</label>
					<input id="hours" type="text" inputmode="decimal" autocomplete="off" style="width: calc(5ch + 2.6rem)">
					<p class="credits-line" id="credits-line" role="status"></p>
				</div>
				<div id="ethics-box" hidden>
					<label class="check"><input type="checkbox" id="ethics"> Ethics training</label>
					<p class="hint muted">Counts toward the year's verifiable ethics hour.</p>
				</div>
				<div><label for="verif" id="verif-label">Proof of completion <span class="muted" style="font-weight: 400">(certificate, transcript, agenda, or a link)</span></label><input id="verif" type="text" autocomplete="off"></div>
				<div><label for="notes">Notes{opt}</label><textarea id="notes" rows="2"></textarea></div>
				<div class="row">
					<button type="button" class="main" id="save">Add activity</button>
					<button type="button" id="cancel" hidden>Cancel</button>
				</div>
				<div class="row" id="delete-row" hidden><button type="button" class="quiet" id="delete">Delete this activity</button></div>
				<p class="status" id="status" role="status"></p>
				<div class="log-summary side" id="log-summary"></div>
			</section>

			<!-- ── History ─────────────────────────── -->
			<section id="view-history" hidden>
				<div class="search-row" role="search"><input id="search" type="text" placeholder="Search your log" aria-label="Search" autocomplete="off" enterkeyhint="search"></div>
				<div class="filters">
					<select id="filter-year" aria-label="Year"></select>
					<select id="filter-cat" aria-label="Category"></select>
				</div>
				<p class="found muted" id="found" role="status"></p>
				<div id="history"></div>
				<div class="row"><button type="button" id="more" hidden>Show more</button></div>
			</section>

			<!-- ── Years ───────────────────────────── -->
			<section id="view-years" hidden>
				<div class="choices years-pick" id="year-pick" role="radiogroup" aria-label="Year"></div>
				<div id="year-body"></div>
				<div class="row print-row"><button type="button" id="print">{printer}<span>Print or save as PDF</span></button></div>
			</section>

			<div id="print-sheet"></div>

{foot}
			<div class="drop" id="drop" hidden><div>Drop your APEGS tracker or a CSV to import it</div></div>

			<!-- ── Importing ───────────────────────── -->
			<dialog id="importer" aria-labelledby="import-title">
				<div class="dialog-head"><h2 id="import-title">Import</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<p id="import-text" role="status"></p>
					<p class="muted" id="import-more"></p>
					<div class="row"><button type="button" class="main" id="import-go">Import</button><button type="button" id="import-cancel">Cancel</button></div>
				</div>
			</dialog>

			<!-- ── Settings ────────────────────────── -->
			<dialog id="settings" aria-labelledby="settings-title">
				<div class="dialog-head"><h2 id="settings-title">Settings</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">Sync</h3>
					<p class="sheet-state" id="sheet-state"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span id="sheet-state-text"></span></p>
					<p class="muted">Keeps your log on all your devices. The <button type="button" class="link" data-open-guide>Guide</button> shows how to set it up.</p>
					<div><label for="url">Script address</label><input id="url" type="url" placeholder="https://script.google.com/macros/s/…/exec" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div><label for="key">Key</label><input id="key" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div class="row"><button type="button" class="main" id="connect">Save</button><button type="button" id="edit-sheet">Edit</button></div>
					<div class="row" id="disconnect-row"><button type="button" class="quiet" id="disconnect" hidden>Disconnect this device</button></div>
					<p class="muted" id="connect-status" role="status"></p>

					<h3>Your details</h3>
					<p class="muted">For the printed report, and to work out your first year.</p>
					<div><label for="set-name">Name</label><input id="set-name" type="text" autocomplete="name"></div>
					<div class="two">
						<div><label for="set-number">Member number</label><input id="set-number" type="text" autocomplete="off"></div>
						<div><label for="set-designation">Designation{opt}</label><input id="set-designation" type="text" autocomplete="off" placeholder="P.Geo., P.Eng., GIT…"></div>
					</div>
					<div><label for="set-joined">Joined APEGS</label><input id="set-joined" type="date" style="max-width: 22rem"></div>
					<div class="row"><button type="button" class="main" id="save-details">Save</button><button type="button" id="edit-details">Edit</button></div>
					<p class="muted" id="details-status" role="status"></p>

					<h3>A year with different requirements</h3>
					<p class="muted">For an approved variation, or anything else that changes a year's requirements. Your first year is worked out from the date you joined, so it doesn't need one.</p>
					<ul class="req-list" id="req-list"></ul>
					<div class="two">
						<div><label for="req-year">Year</label><input id="req-year" type="text" inputmode="numeric" maxlength="4"></div>
						<div><label for="req-credits">Credits</label><input id="req-credits" type="text" inputmode="decimal"></div>
						<div><label for="req-verifiable">Verifiable credits</label><input id="req-verifiable" type="text" inputmode="decimal"></div>
						<div><label for="req-categories">Categories</label><input id="req-categories" type="text" inputmode="numeric"></div>
					</div>
					<label class="check"><input type="checkbox" id="req-ethics" checked> Needs an hour of ethics</label>
					<div><label for="req-reason">Reason{opt}</label><input id="req-reason" type="text" placeholder="Variation approved in May"></div>
					<div class="row"><button type="button" id="req-add">Save for that year</button></div>
					<p class="muted" id="req-status" role="status"></p>

					<h3>Import</h3>
					<p class="muted">Bring in APEGS's Annual Activity Tracker (.xlsx), one or several, or a CSV. You can also drop files anywhere on the page. The <button type="button" class="link" data-open-guide="guide-import">Guide</button> shows how.</p>
					<div class="row"><button type="button" id="import-pick">Choose files</button></div>
					<input type="file" id="import-file" accept=".xlsx,.csv,.tsv,.txt,.xls,text/csv" multiple hidden>

					<h3>Backup</h3>
					<p class="muted">Every activity on this device, as a spreadsheet file. It imports back as it is.</p>
					<div class="row"><button type="button" id="export">Download CSV</button></div>
				</div>
			</dialog>

			<!-- ── Guide ───────────────────────────── -->
			<dialog id="guide" aria-labelledby="guide-title">
				<div class="dialog-head"><h2 id="guide-title">Guide</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">What APEGS asks for</h3>
					<p>Each calendar year, members need at least 30 credits, with at least 12 from verifiable categories, in at least 2 of the 5 categories, plus at least an hour of verifiable ethics training. You report it online in APEGS Central by January 31 of the next year, and keep your records for at least three years.</p>
					<p>Your first year is prorated by the months you were a member: joining on or before the 15th counts that month. Set the date you joined in Settings and the tracker works it out. For an approved variation, set that year's requirements in Settings.</p>
					<p>This follows APEGS's CPD Program document from January 2026. It isn't made by or connected to APEGS; check their current document if anything changes.</p>

					<h3>The five categories</h3>
					<p><b>Verifiable</b>: they need proof from someone else, like a certificate.</p>
					<ul>
						<li><b>Formal Activity</b>: structured courses, webinars, employer training and university classes. 1 hour = 1 credit.</li>
						<li><b>Presenting</b>: technical or professional presentations outside your normal job. Only the time presenting counts.</li>
						<li><b>Technical Publications, Patents and Codes</b>: fixed credits for each: 6 for a peer-reviewed paper, conference paper, textbook chapter or a 43-101 or 53-101 report as a Qualified Person; 3 for an article in a non-reviewed journal; 2 for a peer review; 12 for a thesis; 24 for a textbook (at most 12 a year); 6 for a patent (at most 6 a year); and 1 per hour of codes and standards committee work.</li>
					</ul>
					<p><b>Not verifiable</b>:</p>
					<ul>
						<li><b>Informal Activity</b>: reading, self-study, learning software, podcasts, and conferences and talks you attend. 1 hour = 1 credit.</li>
						<li><b>Participation</b>: mentoring, networking, committees, outreach and community service. 1 hour = 1 credit.</li>
					</ul>

					<h3>Logging</h3>
					<p>APEGS wants the date, a clear description, the organizer, the hours and credits, and the category for each activity. A clear description says what it was: "Reading the Journal of Structural Geology", not "reading". Log it in the year it happened; split anything that runs past December 31.</p>
					<p>For verifiable activities, note the proof: what it is and where you keep it, or a link to it. You can find anything still missing proof in History.</p>
					<p><b>Ethics</b>: tick it on structured ethics training, like APEGS's free ethics modules. Its hours count toward the year's ethics hour and as Formal Activity credits. The Professional Practice Exam doesn't count.</p>

					<h3>Years, claims and banking</h3>
					<p>Most people earn more than they need. APEGS asks you to report only what's needed and bank the rest. Banked credits last for two years after the year they were earned, then expire. The ethics hour can't be banked.</p>
					<p>Each year shows how you're doing, and <b>what to report online</b>: credits by category, from this year and the two before. The suggestion uses your oldest banked credits first, so the fewest expire, and keeps verifiable credits banked where it can. Enter those numbers in APEGS Central, then tap <b>Save as reported</b> so your bank stays right. If you reported something different, tap <b>Change</b> and fill in what you did.</p>
					<p>Years you haven't saved use the suggestion, so the bank is always worked out.</p>

					<h3>Your CPD Plan</h3>
					<p>APEGS asks for a written plan each year: your job title, area of practice, and the learning you plan to do. It's under each year, and it prints with the year. Start one from last year's to save time.</p>

					<h3>Printing</h3>
					<p>Under Years, pick a year and tap <b>Print or save as PDF</b>. It makes a report with your details, requirements, every activity, credits by category, what you claimed and banked, your plan, and a line to sign. To save a PDF, choose Save as PDF (or Microsoft Print to PDF) in the print window.</p>

					<h3 id="guide-import">Importing</h3>
					<p>In Settings, tap <b>Choose files</b>, or drop files anywhere on the page. You can pick several at once, like one APEGS tracker per year. You'll see what was found before anything changes, and anything already here is skipped.</p>
					<p><b>APEGS's Annual Activity Tracker</b> (.xlsx): it reads every year's tab, including ethics, and the Summary tab's credits used each year, so your bank carries over. Credits banked from before the tracker are added as one entry for that year, if you haven't logged that year. Activities without a date are dated December 31 of their year, with a note. An older .xls file needs saving as .xlsx first.</p>
					<p><b>A CSV</b>: the first row needs column names, in any order: <b>Date</b>, <b>Activity</b> and <b>Category</b>, plus <b>Hours</b> or <b>Credits</b>. Organizer, End date, Ethics (Yes), Verification and Notes are optional. Dates are year-month-day, like 2025-03-14. A backup downloaded from Settings imports straight back.</p>
					<pre class="example">Date,Activity,Organizer,Category,Hours,Ethics
2025-03-14,APEGS Ethics Module 2,APEGS,Formal Activity,1.5,Yes
2025-04-02,Reading Economic Geology,,Informal Activity,3,</pre>

					<h3>Saving</h3>
					<p>Everything saves on this device right away, even offline, and goes to your Google Sheet when you're online. The Sheet has a tab for each part, in plain tables: Activities (one row each, every year), Claims, Plans, Settings and Requirements. You can sort and filter them there too.</p>

					<h3 id="guide-setup">Setting up your Google Sheet</h3>
					<ol>
						<li>Make a new Google Sheet, at <a href="https://sheets.new" target="_blank" rel="noopener">sheets.new</a>.</li>
						<li>Choose <b>Extensions → Apps Script</b>. Delete what's there and paste in the script. <button type="button" id="copy-script" style="display: inline-flex; min-height: 36px; margin-top: 0.4rem">Copy the script</button></li>
						<li>Save, pick <b>setup</b> beside <b>Run</b>, and tap Run. Allow it (choose <b>Advanced → Go to … (unsafe)</b>, since Google hasn't reviewed your own script).</li>
						<li>Copy the key from the <b>Execution log</b>.</li>
						<li>Choose <b>Deploy → New deployment → Web app</b>, with <b>Execute as</b> Me and <b>Who has access</b> Anyone. Copy the address.</li>
						<li>Paste the address and key into Settings and tap Save. Do this once on each device.</li>
					</ol>

					<h3>Privacy</h3>
					<p>Your log goes only to your own Google Sheet, and is kept on this device so it works offline. Only someone with the key can read or change it through the script.</p>
				</div>
			</dialog>
		</main>

'''
os.makedirs('./docs/work/cpd-tracker',exist_ok=True)
make('cpd-tracker','CPD Tracker','Log APEGS continuing professional development, with banking, claims and a printable year.','#233f88','#8fb0ff','''	CPD Tracker: raiwet.ca/projects/work/cpd-tracker/
	A single log of APEGS CPD activities, with each year's requirements, banked
	credits, what to report online, a CPD Plan and a printable report. Saves on the
	device first, then to its own Google Sheet (../../assets/gs/sheet-script.gs).''',css,body,open('build/cpd-rules.js').read()+open('build/cpd.js').read(),group='work')
p='./docs/work/cpd-tracker/index.html';t=open(p).read()
t=t.replace("connect-src 'none'","connect-src 'self' https://script.google.com https://script.googleusercontent.com")
open(p,'w').write(t)
