import sys;sys.path.insert(0,'build')
from mkhead import make
css='''			.tool .logo { margin-bottom: 1rem; }
			.tool h1 { margin-bottom: 1.2rem; }
			.tool input[type="date"] { box-sizing: border-box; width: 100%; min-height: 48px; padding: 0 1.1rem; border: 2px solid var(--brand); border-radius: var(--box-radius); background: var(--box-bg); color: var(--text); font: inherit; font-size: 1rem; -webkit-appearance: none; appearance: none; }
			.tool input[type="date"]::-webkit-date-and-time-value { text-align: left; }
			.tool input[type="number"] { box-sizing: border-box; width: 100%; min-height: 44px; padding: 0 1rem; border: 2px solid var(--brand); border-radius: var(--box-radius); background: var(--box-bg); color: var(--text); font: inherit; font-size: 1rem; }
			.tool h2 { margin: 0 0 0.6rem; font-size: 1.15rem; }
			.tool section > * + * { margin-top: 1rem; }

			/* Log, History, Progress */
			.views { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0; padding: 4px; border-radius: 999px; background: var(--pill-bg); }
			.views span { min-height: 40px; padding: 0 1rem; border: 0; font-weight: 500; transition: background-color 0.15s, color 0.15s; }
			.views label:hover input:not(:checked) + span { background: color-mix(in srgb, var(--brand) 12%, transparent); }
			.views input:checked + span { background: var(--brand); color: var(--brand-ink); font-weight: 600; }
			.views input:focus-visible + span { outline-offset: -3px; }

			/* On a computer: as wide as the rest of the site, with a column beside the form */
			@media (min-width: 960px) {
				main.tool { max-width: calc(900px + 50px); }
				.views { display: inline-grid; grid-template-columns: repeat(3, 8.5rem); }
				.side-split:not([hidden]) { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); column-gap: 2.5rem; align-items: start; }
				.side-split > * { grid-column: 1; }
				.side-split > .side { grid-column: 2; grid-row: 1 / span 40; position: sticky; top: 1.5rem; margin-top: 0 !important; }
				.side-split:not(:has(> .side:not([hidden]):not(:empty))) { max-width: 40rem; grid-template-columns: minmax(0, 1fr); }
				.side-split > .side:empty { display: none; }  /* nothing beside it: keep the form a comfortable width */
				dialog { width: min(48rem, calc(100% - 3rem)); }
				dialog.two-col { width: min(62rem, calc(100% - 3rem)); }  /* Settings and Guide: two columns, each topic kept whole */
				dialog.two-col .dialog-body { columns: 2; column-gap: 2.5rem; }
				dialog.two-col .part { break-inside: avoid; margin: 0 0 1.6rem; }
				dialog.two-col .part > h3:first-child { margin-top: 0; }
				.history-cols { columns: 2; column-gap: 2.5rem; }
				.history-cols > * { break-inside: avoid; }
			}
			@media (max-width: 959px) { .desk-only { display: none !important; } }
			.bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.6rem 1rem; margin: 0.8rem 0 1.4rem; }
			.bar .sync { flex: 1 1 12rem; margin: 0; font-size: 0.95rem; line-height: 1.4; }
			/* Settings and Guide, under everything */
			.foot { position: relative; display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 2.4rem; }
			/* A bubble above Settings until a Sheet is connected */
			/* It takes its own room above the buttons, so it never covers Save */
			.nudge { position: relative; flex: 0 0 100%; max-width: 22rem; margin-bottom: 0.6rem; box-sizing: border-box; padding: 0.8rem 2.4rem 0.8rem 1rem; border-radius: 16px; background: var(--brand); color: var(--brand-ink); box-shadow: 0 6px 20px rgb(0 0 0 / 0.18); font-size: 0.95rem; line-height: 1.45; }
			.nudge[hidden] { display: none; }
			.nudge::after { content: ""; position: absolute; top: 100%; left: 2.2rem; border: 9px solid transparent; border-top-color: var(--brand); }
			.nudge p { margin: 0; }
			.nudge p + p { margin-top: 0.35rem; font-weight: 600; }
			.tool .nudge button.link { color: inherit; text-decoration-color: currentColor; }
			.tool .nudge .nudge-close { position: absolute; top: 0.3rem; right: 0.3rem; width: 32px; min-height: 32px; padding: 0; border: 0; border-radius: 16px; background: none; color: inherit; font-size: 1.3rem; line-height: 1; }
			.tool .foot button { display: inline-flex; align-items: center; gap: 0.5rem; min-height: 40px; padding: 0.2rem 1.1rem 0.2rem 0.9rem; }
			.foot svg { flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }

			.editing { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.6rem 0.6rem 0.6rem 1.1rem; border-radius: 22px; background: var(--pill-bg); }
			.tool .editing button { min-height: 38px; }
			.hint { margin-top: 0.4rem !important; }

			/* − number + */
			.stepper { display: flex; align-items: center; min-width: 0; border: 2px solid var(--brand); background: var(--box-bg); border-radius: var(--box-radius); overflow: hidden; }
			.tool .stepper button { flex: none; width: 40px; min-height: 42px; padding: 0; border: 0; border-radius: 0; font-size: 1.35rem; font-weight: 400; }
			.tool .stepper input { flex: 1; width: 100%; min-width: 0; min-height: 42px; padding: 0; border: 0; border-radius: 0; background: none; text-align: center; }
			.tool .stepper :focus-visible { outline-offset: -3px; }

			.sets-head, .set { display: grid; grid-template-columns: 1.2rem 1fr 1fr 30px; gap: 0.5rem; align-items: center; }
			.sets-head { margin-bottom: 0.4rem; font-weight: 600; }
			.set + .set { margin-top: 0.5rem; }
			.set .n { text-align: center; }
			.tool .set .remove { width: 30px; min-height: 36px; padding: 0; border-color: transparent; font-size: 1.3rem; font-weight: 400; }
			@media (max-width: 360px) { .tool .stepper button { width: 32px; } }

			.units { display: flex; align-items: center; gap: 0.8rem; }
			.tool .units .choices span { min-height: 36px; padding: 0 0.9rem; }
			.fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr)); gap: 1rem; }
			.fields .units { margin-top: 0.5rem; }

			/* Entries in a day */
			.day + .day { margin-top: 1.6rem; }
			.day-name { margin: 0 0 0.4rem; font-weight: 600; }
			.entry { display: flex; align-items: center; gap: 0.8rem; padding: 0.7rem 0; border-top: 1px solid var(--pill-bg); }
			.entry > div { flex: 1; min-width: 0; }
			.entry b, .entry span { display: block; }
			.entry span { overflow-wrap: anywhere; }
			.tool .entry button { flex: none; min-height: 38px; padding: 0.2rem 0.9rem; font-weight: 400; }

			.chart { min-height: 220px; }
			.chart svg { display: block; overflow: visible; }
			.chart text { fill: var(--text-muted); font-size: 12px; }
			.chart .grid { stroke: var(--pill-bg); }
			.chart .line { fill: none; stroke: var(--brand); stroke-width: 2.5; stroke-linejoin: round; }
			.chart circle { fill: var(--brand); }
			.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); gap: 0.8rem; margin: 1rem 0 0; }
			.stats div { padding: 0.7rem 1rem; border-radius: 16px; background: var(--pill-bg); }
			.stats dt { font-size: 0.9rem !important; }
			.stats dd { margin: 0; font-size: 1.1rem !important; font-weight: 600; }

			/* The Sheet connection in Settings */
			.tool button.link { display: inline; min-height: 0; padding: 0; border: 0; border-radius: 0; background: none; color: inherit; font: inherit; text-decoration: underline; text-decoration-color: var(--brand); text-underline-offset: 0.2em; }
			.dialog-body h3[id] { scroll-margin-top: 0.8rem; }
			.sheet-state { display: inline-flex; align-items: center; gap: 0.45rem; margin: 0.2rem 0 0 !important; padding: 0.35rem 1rem; border: 2px dashed color-mix(in srgb, var(--brand) 55%, var(--bg)); border-radius: 20px; font-size: 0.95rem !important; font-weight: 600; }
			.sheet-state svg { display: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.6; stroke-linecap: round; stroke-linejoin: round; }
			.sheet-state.on { padding-left: 0.75rem; border: 2px solid var(--brand); background: var(--brand); color: var(--brand-ink); }
			.sheet-state.on svg { display: block; }
			.sheet-state.trouble { background: none; color: var(--text); }
			#disconnect-row { margin: -0.4rem 0 0; }
			#disconnect-row:has([hidden]) { display: none; }
			.tool button.quiet { flex: 0 1 auto; padding-left: 0; padding-right: 0; border-color: transparent; color: var(--text-muted); font-weight: 400; text-decoration: underline; text-underline-offset: 0.2em; }

			/* Messages (toasts): pop up at the bottom for a few seconds */
			.toast { position: fixed; left: 50%; bottom: calc(1.2rem + env(safe-area-inset-bottom)); z-index: 20; display: flex; align-items: center; gap: 0.9rem; max-width: calc(100% - 2rem); box-sizing: border-box; padding: 0.7rem 1.2rem; border-radius: 18px; background: var(--brand); color: var(--brand-ink); box-shadow: 0 8px 28px rgb(0 0 0 / 0.25); font-weight: 600; opacity: 0; pointer-events: none; transform: translate(-50%, 1rem); transition: opacity 0.2s, transform 0.2s; }
			.toast[popover] { inset: auto; left: 50%; right: auto; top: auto; bottom: calc(1.2rem + env(safe-area-inset-bottom)); margin: 0; border: 0; overflow: visible; }
			.toast[popover]:not(:popover-open) { display: none; }
			.toast.show { opacity: 1; pointer-events: auto; transform: translate(-50%, 0); }
			.tool .toast button { flex: none; min-height: 32px; padding: 0.1rem 0.9rem; border: 0; border-radius: 999px; background: color-mix(in srgb, var(--brand-ink) 22%, transparent); color: inherit; font-weight: 700; }
			@media (prefers-reduced-motion: reduce) { .toast { transition: none; } }
			/* Edit (pencil) and remove (bin) buttons: round, just the icon; the label is read out */
			.tool button.icon-btn, .tool .list-item button.icon-btn { display: inline-flex; flex: none; align-items: center; justify-content: center; width: 40px; min-height: 40px; padding: 0; }
			.icon-btn svg { fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
			/* Pop-ups */
			dialog { box-sizing: border-box; width: min(36rem, calc(100% - 1.5rem)); max-height: calc(100% - 1.5rem); padding: 0; border: 0; border-radius: 20px; background: var(--bg); color: var(--text); box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35); }
			dialog:focus { outline: none; }
			dialog::backdrop { background: rgba(0, 0, 0, 0.45); }
			html:has(dialog[open]) { overflow: hidden; }
			/* The header stays put and only the body scrolls, so the scroll bar sits below the header */
			dialog[open] { display: flex; flex-direction: column; overflow: hidden; overflow: clip; }  /* clip: Safari can't scroll it either, so Done stays put */
			dialog { max-height: min(calc(100% - 1.5rem), calc(var(--vh, 100dvh) - 1.5rem)); }
			.dialog-body { flex: 1 1 auto; min-height: 0; overflow-y: auto; overscroll-behavior: contain; }
			.dialog-head { flex: none; display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.9rem 1.2rem; background: var(--bg); border-bottom: 2px solid var(--pill-bg); }
			.dialog-head h2 { margin: 0 !important; }
			.tool .dialog-head button { min-height: 38px; }
			.dialog-body { padding: 1.2rem 1.2rem 1.6rem; }
			.dialog-body > * + *, .part > * + * { margin-top: 1rem; }
			.dialog-body h3 { margin: 1.6rem 0 0.4rem; font-size: 1.05rem; }
			.dialog-body p, .dialog-body ol, .dialog-body ul { margin-top: 0.4rem; margin-bottom: 0.4rem; }
			.dialog-body ol, .dialog-body ul { padding-left: 1.4rem; }
			.dialog-body li + li { margin-top: 0.3rem; }
			.dialog-body li::marker { color: var(--brand); }
			.dialog-body code { font-size: 0.95em; overflow-wrap: anywhere; }
			.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
			.pair > * { min-width: 0; }
			@media (max-width: 560px) { .log-top { grid-template-columns: 1fr; } }
			.list-item { display: flex; align-items: center; justify-content: space-between; gap: 0.8rem; padding: 0.35rem 0; border-top: 1px solid var(--pill-bg); }
			.tool .list-item button { min-height: 34px; padding: 0.1rem 0.8rem; font-weight: 400; }
'''
work_only='''
			.set.bw, .sets-head.bw { grid-template-columns: 1.2rem 1fr 30px; }
			#bodyweight .sets-head { margin-top: 1rem; }
			.ex-info { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.4rem 1rem; }
			.ex-info .hint:empty { display: none; }
			.ex-info .ex-about { order: -1; flex: 1 0 100%; margin: 0.5rem 0 0; white-space: pre-line; line-height: 1.5; }
			.tool .button.video { display: inline-flex; flex: none; align-items: center; gap: 0.45rem; min-height: 38px; margin-top: 0.4rem; padding: 0.2rem 1rem 0.2rem 0.8rem; text-decoration: none; }
			.button.video svg { fill: currentColor; stroke: currentColor; stroke-width: 1.5; stroke-linejoin: round; }
			.ex-name { display: flex; flex-direction: column; min-width: 0; }
			.ex-bits { font-size: 0.9rem; }
			#new-status.error { color: var(--brand); font-weight: 600; }
			#new-form .bad { border-color: var(--brand); border-width: 3px; }
			.ex-group h4 { margin: 1rem 0 0.3rem; font-size: 0.95rem; color: var(--text-muted); }
			.ex-group:first-child h4 { margin-top: 0.6rem; }
			.item-buttons { display: flex; gap: 0.4rem; flex: none; }
'''
body='''		<nav class="nav" id="site-nav" data-logo></nav>

		<main class="tool">
			<img class="logo" src="../../assets/svg/workout-tracker.svg" alt="">
			<h1>Workout Tracker</h1>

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
				<div class="editing" id="editing" hidden>
					<span>Editing <b id="editing-name"></b></span>
					<button type="button" id="cancel-edit">Cancel</button>
				</div>
				<div class="pair log-top">
					<div><label for="date">Date</label><input id="date" type="date"></div>
					<div><label for="exercise">Exercise</label><select id="exercise"></select></div>
				</div>
				<div class="ex-info">
					<p class="hint muted" id="last"></p>
					<p class="ex-about" id="ex-about" hidden></p>
					<a class="button video" id="video" target="_blank" rel="noopener" hidden><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z"/></svg><span>Watch demo</span></a>
				</div>

				<div id="entry" hidden>
					<div id="weights">
						<div class="units">
							<span class="muted">Weights in</span>
							<div class="choices">
								<label><input type="radio" name="unit" value="kg"><span>kg</span></label>
								<label><input type="radio" name="unit" value="lb"><span>lb</span></label>
							</div>
						</div>
						<div class="sets-head" style="margin-top: 1rem"><span></span><span id="weight-head">Weight</span><span>Reps</span><span></span></div>
						<div id="sets"></div>
						<div class="row"><button type="button" id="add-set">Add a set</button></div>
					</div>

					<div id="bodyweight">
						<div class="sets-head bw"><span></span><span id="bw-head">Reps</span><span></span></div>
						<div id="bw-sets"></div>
						<div class="row"><button type="button" id="bw-add-set">Add a set</button></div>
					</div>

					<div class="fields" id="yoga">
						<div><label for="yoga-duration">Time (minutes)</label><div class="stepper" data-field="duration"></div></div>
					</div>

					<div class="fields" id="cardio">
						<div><label for="duration">Time (minutes)</label><div class="stepper" data-field="duration"></div></div>
						<div><label for="intensity">Intensity (1 to 10)</label><div class="stepper" data-field="intensity"></div></div>
						<div>
							<label for="distance">Distance (optional)</label><div class="stepper" data-field="distance"></div>
							<div class="units choices">
								<label><input type="radio" name="dist-unit" value="km"><span>km</span></label>
								<label><input type="radio" name="dist-unit" value="mi"><span>mi</span></label>
								<label><input type="radio" name="dist-unit" value="m"><span>m</span></label>
							</div>
						</div>
					</div>

					<div style="margin-top: 1rem"><label for="notes" id="notes-label">Notes</label><textarea id="notes" rows="2" style="resize: none; overflow: hidden"></textarea></div>
					<div class="row">
						<button type="button" class="main" id="save">Save</button>
						<button type="button" id="delete" hidden>Delete</button>
					</div>
				</div>
				<div class="side" id="day"></div>
			</section>

			<!-- ── History ─────────────────────────── -->
			<section id="view-history" hidden>
				<div><label for="h-exercise">Show</label><select id="h-exercise"></select></div>
				<div id="history"></div>
				<div class="row"><button type="button" id="more" hidden>Show more</button></div>
			</section>

			<!-- ── Progress ────────────────────────── -->
			<section id="view-progress" hidden>
				<div><label for="p-exercise">Exercise</label><select id="p-exercise"></select></div>
				<div class="choices" id="p-metric"></div>
				<div class="chart" id="chart"></div>
				<dl class="stats" id="stats"></dl>
			</section>

			<div class="foot">
				<div class="toast" id="toast" role="status" aria-live="polite" popover="manual"><span id="toast-text"></span><button type="button" id="toast-undo" hidden>Undo</button></div>
				<div class="nudge" id="nudge" role="note" hidden>
					<p>Connect a Google Sheet, so everything is saved there and on your other devices.</p>
					<p><button type="button" class="link" id="nudge-settings">Open Settings</button> · <button type="button" class="link" data-open-guide>How to set it up</button></p>
					<button type="button" class="nudge-close" id="nudge-close" aria-label="Hide this">×</button>
				</div>
				<button type="button" id="open-settings"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg><span>Settings</span></button>
				<button type="button" id="open-guide"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/></svg><span>Guide</span></button>
			</div>

			<!-- ── Settings ────────────────────────── -->
			<dialog id="settings" aria-labelledby="settings-title">
				<div class="dialog-head"><h2 id="settings-title">Settings</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">Sync</h3>
					<p class="muted">Paste in the two things from setting up sync. The <button type="button" class="link" data-open-guide>Guide</button> shows how.</p>
					<p class="sheet-state" id="sheet-state"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span id="sheet-state-text"></span></p>
					<div><label for="url">Script address</label><input id="url" type="url" placeholder="https://script.google.com/macros/s/…/exec" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div><label for="key">Key</label><input id="key" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div class="row"><button type="button" class="main" id="connect">Save</button><button type="button" id="edit-sheet">Edit</button></div>
					<div class="row" id="disconnect-row"><button type="button" class="quiet" id="disconnect" hidden>Disconnect this device</button></div>
					<p class="muted" id="connect-status" role="status"></p>

					<h3>Units</h3>
					<fieldset>
						<legend>New exercises and charts use</legend>
						<div class="choices">
							<label><input type="radio" name="default-unit" value="kg"><span>kg</span></label>
							<label><input type="radio" name="default-unit" value="lb"><span>lb</span></label>
						</div>
					</fieldset>
					<div class="pair">
						<div><label for="step-kg">− and + change kg by</label><input id="step-kg" type="number" min="0.25" step="0.25" inputmode="decimal"></div>
						<div><label for="step-lb">− and + change lb by</label><input id="step-lb" type="number" min="0.5" step="0.5" inputmode="decimal"></div>
					</div>

					<h3>Exercises</h3>
					<div class="row" style="margin-top: 0"><button type="button" id="add-exercise">Add an exercise</button></div>
					<div id="exercise-list"></div>

					<h3>Backup</h3>
					<p class="muted">Everything on this device, as a spreadsheet file.</p>
					<div class="row"><button type="button" id="export">Download CSV</button></div>
				</div>
			</dialog>

			<!-- ── New exercise ────────────────────── -->
			<dialog id="new-exercise" aria-labelledby="new-title">
				<div class="dialog-head"><h2 id="new-title">New exercise</h2><button type="button" data-close>Cancel</button></div>
				<form class="dialog-body" id="new-form" novalidate>
					<div><label for="new-name">Name</label><input id="new-name" type="text" autocomplete="off" maxlength="40"></div>
					<fieldset>
						<legend>Type</legend>
						<div class="choices">
							<label><input type="radio" name="new-type" value="Weights" checked><span>Weights</span></label>
							<label><input type="radio" name="new-type" value="Bodyweight"><span>Bodyweight</span></label>
							<label><input type="radio" name="new-type" value="Cardio"><span>Cardio</span></label>
							<label><input type="radio" name="new-type" value="Yoga"><span>Yoga &amp; stretching</span></label>
						</div>
					</fieldset>
					<fieldset id="new-measure" hidden>
						<legend>Count</legend>
						<div class="choices">
							<label><input type="radio" name="new-measure" value="reps" checked><span>Reps</span></label>
							<label><input type="radio" name="new-measure" value="time"><span>Time held</span></label>
						</div>
					</fieldset>
					<div><label for="new-about">Description <span class="muted">(optional)</span></label><textarea id="new-about" rows="3" maxlength="600" placeholder="How to do it, what to watch for…"></textarea></div>
					<div><label for="new-video">Demo video <span class="muted">(optional)</span></label><input id="new-video" type="text" inputmode="url" autocapitalize="off" spellcheck="false" autocomplete="off" placeholder="https://youtube.com/shorts/…"></div>
					<p class="muted" id="new-status" role="status"></p>
					<div class="row"><button class="main" id="new-go">Add</button></div>
				</form>
			</dialog>

			<!-- ── Guide ───────────────────────────── -->
			<dialog id="guide" aria-labelledby="guide-title">
				<div class="dialog-head"><h2 id="guide-title">Guide</h2><button type="button" data-close>Done</button></div>
				<div class="dialog-body">
					<h3 style="margin-top: 0">Logging a workout</h3>
					<ol>
						<li>Pick the exercise. Your sets from last time are filled in.</li>
						<li>Use − and + to change the weight or reps, or type them. Each set can be different.</li>
						<li>Tap <b>Save</b>. Anything you saved for that day shows underneath, where you can edit it.</li>
					</ol>
					<p>The kg and lb choice is remembered for each exercise, so dumbbells can stay in pounds. Your Sheet also gets every weight in kg, so charts can mix them.</p>

					<h3>Kinds of exercise</h3>
					<p><b>Weights</b> log weight and reps for each set. <b>Bodyweight</b> exercises, like push-ups or planks, log either reps or how many seconds you held, set by set. <b>Cardio</b> logs time, intensity and distance. <b>Yoga &amp; stretching</b> logs the total time, with the moves you did in the notes.</p>
					<p>For a harder version of an exercise, like decline push-ups, add it as its own exercise. That way each one gets its own chart, and progress on one doesn't hide the other.</p>

					<h3>Demo videos</h3>
					<p>Any exercise can have a link to a video showing how it's done, like a YouTube Short. Add it when you make the exercise, or in <b>Settings → Exercises → Edit</b>, along with a short description of how to do it, which shows under the exercise when you pick it. A <b>Watch demo</b> button then shows when you pick it, and opens the video in the YouTube app or a new tab.</p>

					<h3>History and Progress</h3>
					<p><b>History</b> lists past workouts, newest first. Tap Edit to change or delete one.</p>
					<p><b>Progress</b> charts an exercise over time. For weights, <i>Heaviest</i> is your top set and <i>Total lifted</i> is weight × reps for every set that day. For bodyweight, <i>Most in a set</i> and <i>Longest hold</i> show your best set.</p>

					<h3>Saving</h3>
					<p>Workouts save on this device right away, even with no signal, and go to your Google Sheet when you're online. The line under the buttons says if anything is waiting.</p>
					<p>Your exercises (with their video links), default unit and weight steps are saved to the Sheet too, so every device you connect gets them.</p>
					<p>You can fix values in the Sheet itself, and they'll show up here next time it syncs. Add new workouts here, though, since each one needs an ID.</p>

					<h3 id="guide-setup">Setting up your Google Sheet</h3>
					<p>You only do this once. Other devices just need the address and key.</p>
					<ol>
						<li>Make a new Google Sheet, at <a href="https://sheets.new" target="_blank" rel="noopener">sheets.new</a>. Give it any name.</li>
						<li>Choose <b>Extensions → Apps Script</b>. Delete what's there and paste in the script. <button type="button" id="copy-script" style="display: inline-flex; min-height: 36px; margin-top: 0.4rem">Copy the script</button></li>
						<li>Save (the disk icon). Pick <b>setup</b> in the list beside <b>Run</b>, then tap Run.</li>
						<li>Google asks for permission. Choose your account, then <b>Advanced → Go to … (unsafe)</b> and <b>Allow</b>. It says unsafe because Google hasn't reviewed your own script.</li>
						<li>The <b>Execution log</b> shows <code>Your key: …</code>. Copy the key.</li>
						<li>Choose <b>Deploy → New deployment</b>. Click the gear and pick <b>Web app</b>. Set <b>Execute as</b> to Me and <b>Who has access</b> to Anyone, then Deploy.</li>
						<li>Copy the <b>Web app</b> address. Paste it and the key into Settings, and tap Save.</li>
					</ol>
					<p>"Anyone" lets this page reach the script, but nothing happens without your key. Keep the key private. If it ever gets out, run <b>newKey</b> the same way as setup.</p>
					<p>If you change the script later, use <b>Deploy → Manage deployments</b>, edit, and pick a new version, so the address stays the same.</p>

					<h3>Privacy</h3>
					<p>Your workouts go only to your own Google Sheet, and are kept on this device so it works offline.</p>
				</div>
			</dialog>
		</main>

'''
js=open('build/work.js').read()
make('workout-tracker','Workout Tracker','Log workouts and chart your progress.','#c8323c','#ff7b84','''	Workout Tracker: raiwet.ca/projects/personal/workout-tracker/
	Logs workouts and charts progress. Saves on the device first, then to your
	own Google Sheet through sheet-script.gs (setup is in the Guide).

	The Sheet has a row per set, in a tab called "Sets", the exercise list in a
	tab called "Exercises", and your unit and weight steps in "Workout settings".''',css+work_only,body,js)
p='./docs/personal/workout-tracker/index.html';t=open(p).read()
a="connect-src 'none'";assert t.count(a)==1
t=t.replace(a,"connect-src 'self' https://script.google.com https://script.googleusercontent.com")
t=t.replace('<meta name="viewport"','<meta name="robots" content="noindex">\n\t\t<meta name="viewport"',1)
open(p,'w').write(t)
