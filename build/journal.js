		<script>
// ═════════════════════════════════════════════
// Journal entries as data: Sheet rows, emojis, streaks and memories. Nothing here touches the page.
// ═════════════════════════════════════════════
const J = (function () {
	const TABLE = 'Journal';
	const COLUMNS = [
		['Entry ID', '@'], ['Date', 'yyyy-mm-dd'], ['Emoji', '@'], ['Rating', 'General'], ['Title', '@'], ['Entry', '@'],
		['Location', '@'], ['Latitude', 'General'], ['Longitude', 'General'], ['Words', 'General'], ['Logged', '@'], ['Updated', '@'],
	];
	const STARTERS = ['😄', '🙂', '😐', '😔', '😤'];  // until you've used five of your own

	const day = d => new Date(d + 'T12:00').getTime() / 86400000;
	const addDays = (d, n) => new Date((day(d) + n) * 86400000).toISOString().slice(0, 10);
	const words = text => (String(text).trim().match(/\S+/g) || []).length;

	// ── One emoji, and only one ──────────────────
	// Emojis can be several characters joined together (👍🏽, 👨‍👩‍👧, 🇨🇦), so count what you see.

	const pieces = s => window.Intl && Intl.Segmenter ? [...new Intl.Segmenter(undefined, { granularity: 'grapheme' }).segment(s)].map(x => x.segment) : Array.from(s);
	const EMOJI = /^(?:\p{Extended_Pictographic}|\p{Regional_Indicator}{2}|[#*0-9]\uFE0F?\u20E3)/u;
	function checkEmoji(text) {
		const s = String(text).trim();
		if (!s) return { emoji: '' };
		const parts = pieces(s);
		if (parts.length > 1) return { error: parts.every(p => EMOJI.test(p)) ? 'Just one emoji, please.' : 'That isn\u2019t one emoji.' };
		return EMOJI.test(s) ? { emoji: s } : { error: 'That isn\u2019t an emoji.' };
	}

	// Ratings go up in half stars, from ½ to 5. Also reads ★★★½ written out.
	function toRating(v) {
		const s = String(v === null || v === undefined ? '' : v).trim();
		if (!s) return 0;
		let n = /^[★☆½\s]+$/.test(s) ? (s.match(/★/g) || []).length + (s.includes('½') ? 0.5 : 0) : Number(s.replace(',', '.'));
		if (!Number.isFinite(n)) return null;
		n = Math.round(n * 2) / 2;
		return n >= 0 && n <= 5 ? n : null;
	}

	// ── To and from the Sheet ────────────────────

	const row = e => [e.id, e.date, e.emoji, e.rating || '', e.title, e.text, e.location || '', e.lat === undefined ? '' : e.lat, e.lng === undefined ? '' : e.lng, words(e.text), e.logged, e.updated];
	const coord = (v, max) => { const n = Number(String(v).trim()); return String(v).trim() !== '' && Number.isFinite(n) && Math.abs(n) <= max ? n : ''; };

	function fromTable(table) {
		const entries = {};
		if (!table || !table.rows) return entries;
		const at = {};
		table.headers.forEach((name, i) => { at[name] = i; });
		const get = (r, name) => at[name] === undefined ? '' : String(r[at[name]] === null ? '' : r[at[name]]);
		for (const r of table.rows) {
			const id = get(r, 'Entry ID').trim(), date = get(r, 'Date').slice(0, 10);
			if (!id || !/^\d{4}-\d{2}-\d{2}$/.test(date)) continue;
			entries[id] = {
				id, date, emoji: checkEmoji(get(r, 'Emoji')).emoji || '', rating: toRating(get(r, 'Rating')) || 0,
				title: get(r, 'Title'), text: get(r, 'Entry'), location: get(r, 'Location'), lat: coord(get(r, 'Latitude'), 90), lng: coord(get(r, 'Longitude'), 180),
				logged: get(r, 'Logged'), updated: get(r, 'Updated'),
			};
		}
		return entries;
	}

	// ── Working things out ───────────────────────

	// Newest first; if two devices both wrote a day, the latest one wins on the Log
	const newest = entries => Object.values(entries).sort((a, b) => b.date.localeCompare(a.date) || b.updated.localeCompare(a.updated));

	function recentEmojis(entries) {
		const seen = [];
		for (const e of newest(entries)) if (e.emoji && !seen.includes(e.emoji)) { seen.push(e.emoji); if (seen.length === 5) break; }
		for (const s of STARTERS) if (seen.length < 5 && !seen.includes(s)) seen.push(s);
		return seen;
	}

	function places(entries) {
		const seen = [];
		for (const e of newest(entries)) if (e.location && !seen.includes(e.location)) seen.push(e.location);
		return seen;
	}

	// Days in a row, ending today (or yesterday, since today isn't over)
	function streaks(entries, today) {
		const days = [...new Set(Object.values(entries).map(e => e.date))].sort();
		let longest = 0, run = 0, prev = null;
		for (const d of days) { run = prev && day(d) - day(prev) === 1 ? run + 1 : 1; longest = Math.max(longest, run); prev = d; }
		const have = new Set(days);
		let current = 0, d = have.has(today) ? today : addDays(today, -1);
		while (have.has(d)) { current++; d = addDays(d, -1); }
		return { current, longest };
	}

	// What you wrote on this date in past years, and on this day of the month in the past year
	function memories(entries, date) {
		const [y, m, dd] = date.split('-').map(Number), out = [];
		for (const e of newest(entries)) {
			if (e.date >= date) continue;
			const [ey, em, ed] = e.date.split('-').map(Number);
			const months = (y - ey) * 12 + (m - em);
			if (em === m && ed === dd) out.push({ e, label: y - ey === 1 ? 'A year ago' : `${y - ey} years ago` });
			else if (ed === dd && months > 0 && months < 12) out.push({ e, label: months === 1 ? 'A month ago' : `${months} months ago` });
		}
		return out;
	}

	// ── Pictures ─────────────────────────────────

	// The last six months as squares, one a day, darker for higher ratings
	function calendar(entries, today, width) {
		const byDate = {};
		for (const e of newest(entries)) if (!byDate[e.date]) byDate[e.date] = e;
		const weeks = 26, end = today, endDow = new Date(end + 'T12:00').getDay();
		const start = addDays(end, -(weeks - 1) * 7 - endDow);
		const left = 30, gap = 3, cell = Math.max(7, Math.min(16, Math.floor((width - left) / weeks) - gap)), size = cell + gap;
		const height = 18 + 7 * size;
		let out = '', lastMonth = '';
		for (let w = 0; w < weeks; w++) {
			for (let r = 0; r < 7; r++) {
				const d = addDays(start, w * 7 + r);
				if (d > end) continue;
				const e = byDate[d];
				const cls = e ? `on r${Math.ceil(e.rating || 0)}` : 'off';
				out += `<rect class="${cls}" x="${left + w * size}" y="${18 + r * size}" width="${cell}" height="${cell}" rx="${Math.min(4, cell / 3)}"><title>${d}${e ? (e.rating ? ` · ${e.rating} of 5` : ' · written') : ''}</title></rect>`;
			}
			const first = addDays(start, w * 7), month = first.slice(0, 7);
			if (month !== lastMonth && first.slice(8) <= '07') {
				out += `<text x="${left + w * size}" y="11">${new Date(first + 'T12:00').toLocaleDateString('en-CA', { month: 'short' })}</text>`;
				lastMonth = month;
			}
		}
		const labels = [['Mon', 1], ['Wed', 3], ['Fri', 5]].map(([t, r]) => `<text x="0" y="${18 + r * size + cell - 2}">${t}</text>`).join('');
		return `<svg width="${left + weeks * size}" height="${height}" role="img" aria-label="Days written in the last six months">${labels}${out}</svg>`;
	}

	// Each day's rating as a dot, with a line for the 7-day average
	function chart(list, width) {
		const height = 200, left = 30, right = 12, top = 12, bottom = 28;
		const t0 = day(list[0].date), t1 = day(list[list.length - 1].date);
		const x = d => t1 === t0 ? (left + width - right) / 2 : left + (day(d) - t0) / (t1 - t0) * (width - left - right);
		const y = v => top + (5.3 - v) / 4.6 * (height - top - bottom);
		const short = d => new Date(d + 'T12:00').toLocaleDateString('en-CA', { month: 'short', day: 'numeric' });
		const grid = [1, 3, 5].map(v => `<line class="grid" x1="${left}" x2="${width - right}" y1="${y(v)}" y2="${y(v)}"/><text x="${left - 10}" y="${y(v) + 4}" text-anchor="end">${v}★</text>`).join('');
		const dots = list.map(e => `<circle cx="${x(e.date)}" cy="${y(e.rating)}" r="${list.length > 60 ? 2 : 3.5}"><title>${short(e.date)}: ${e.rating} of 5</title></circle>`).join('');
		const avg = list.map((e, i) => {
			let sum = 0, n = 0;
			for (let j = i; j >= 0 && day(e.date) - day(list[j].date) < 7; j--) { sum += list[j].rating; n++; }
			return `${x(e.date)},${y(sum / n)}`;
		});
		const line = list.length > 1 ? `<polyline class="line" points="${avg.join(' ')}"/>` : '';
		const dates = `<text x="${left}" y="${height - 6}">${short(list[0].date)}</text>` + (list.length > 1 ? `<text x="${width - right}" y="${height - 6}" text-anchor="end">${short(list[list.length - 1].date)}</text>` : '');
		return `<svg width="${width}" height="${height}" role="img" aria-label="Ratings chart">${grid}${dots}${line}${dates}</svg>`;
	}

	// ── Importing a CSV ──────────────────────────

	// Rows of cells, allowing for quotes, commas and line breaks inside quotes
	function parseCSV(text) {
		text = text.replace(/^\ufeff/, '');
		const first = text.split(/\r?\n/, 1)[0];
		const count = ch => first.split(ch).length;
		const sep = [',', ';', '\t'].reduce((a, b) => count(b) > count(a) ? b : a);
		const rows = [];
		let row = [], cell = '', quoted = false;
		for (let i = 0; i < text.length; i++) {
			const c = text[i];
			if (quoted) {
				if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; }
				else if (c === '"') quoted = false;
				else cell += c;
			} else if (c === '"' && cell === '') quoted = true;
			else if (c === sep) { row.push(cell); cell = ''; }
			else if (c === '\n' || c === '\r') {
				if (c === '\r' && text[i + 1] === '\n') i++;
				row.push(cell); rows.push(row); row = []; cell = '';
			} else cell += c;
		}
		if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
		return rows.filter(r => r.some(c => c.trim() !== ''));
	}

	const NAMES = {
		date: ['date', 'day'],
		text: ['entry', 'text', 'journal', 'body', 'content', 'note', 'notes'],
		title: ['title', 'headline', 'subject'],
		emoji: ['emoji', 'mood'],
		rating: ['rating', 'stars', 'score'],
		location: ['location', 'place', 'where'],
		lat: ['latitude', 'lat'],
		lng: ['longitude', 'lng', 'lon', 'long'],
	};
	function toDate(v) {
		const m = String(v).trim().match(/^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:$|[T\s])/);
		if (!m) return '';
		const d = `${m[1]}-${m[2].padStart(2, '0')}-${m[3].padStart(2, '0')}`;
		return new Date(d + 'T12:00').toISOString().slice(0, 10) === d ? d : '';  // a real day, not Feb 30
	}

	// What's in a file, ready to import, with what had to be skipped or left off
	function readCSV(text, today) {
		const rows = parseCSV(text);
		if (!rows.length) return { error: 'That file is empty.' };
		const head = rows[0].map(h => h.trim().toLowerCase()), at = {};
		for (const k in NAMES) {  // the first name in each list wins, so Entry beats Notes
			const name = NAMES[k].find(n => head.includes(n));
			at[k] = name ? head.indexOf(name) : -1;
		}
		if (at.date < 0 || at.text < 0) return { error: 'The first row needs column names, with at least Date and Entry. The Guide shows how.' };
		const got = {}, notes = { noDate: 0, future: 0, empty: 0, emoji: 0, rating: 0, repeats: 0 };
		for (const r of rows.slice(1)) {
			const cell = k => at[k] < 0 ? '' : (r[at[k]] || '').trim();
			const date = toDate(cell('date')), text = cell('text');
			if (!date) { notes.noDate++; continue; }
			if (date > today) { notes.future++; continue; }
			if (!text) { notes.empty++; continue; }
			const e = checkEmoji(cell('emoji')), rating = toRating(cell('rating'));
			if (e.error) notes.emoji++;
			if (rating === null) notes.rating++;
			if (got[date]) notes.repeats++;
			const lat = coord(cell('lat'), 90), lng = coord(cell('lng'), 180), both = lat !== '' && lng !== '';
			got[date] = { date, text, title: cell('title'), emoji: e.emoji || '', rating: rating || 0, location: cell('location'), lat: both ? lat : '', lng: both ? lng : '' };
		}
		return { entries: Object.values(got).sort((a, b) => a.date.localeCompare(b.date)), notes };
	}

	return { TABLE, COLUMNS, day, addDays, words, checkEmoji, toRating, row, fromTable, newest, recentEmojis, places, streaks, memories, calendar, chart, readCSV };
})();
		</script>

		<script>
(function () {
	const $ = id => document.getElementById(id);
	const STORE = 'journal', SHEET = 'journal-sheet';  // its own Sheet, apart from the trackers
	const today = () => new Date().toLocaleDateString('en-CA');
	const niceDate = (d, long) => new Date(d + 'T12:00').toLocaleDateString('en-CA', { weekday: long ? 'short' : undefined, month: 'short', day: 'numeric', year: d.slice(0, 4) === today().slice(0, 4) ? undefined : 'numeric' });
	const fullDate = d => new Date(d + 'T12:00').toLocaleDateString('en-CA', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' });
	const uuid = () => crypto.randomUUID ? crypto.randomUUID() : [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('');
	const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
	const fit = box => { box.style.height = 'auto'; box.style.height = box.scrollHeight + 4 + 'px'; };
	// A star outline, with a left half that fills in for half stars
	const STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="s-half" d="M12 2.8L9.2 8.6 2.9 9.5l4.6 4.4-1.1 6.3L12 17.2z"/><path class="s-out" d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z"/></svg>';
	const starClass = (n, r) => n <= r ? 'full' : n - 0.5 === r ? 'half' : '';
	const ratingWords = r => `${String(r).replace('.5', '½')} of 5`;
	function starRow(r) {
		const s = el('span', { className: 'star-row' });
		s.innerHTML = [1, 2, 3, 4, 5].map(n => STAR.replace('<svg ', `<svg class="${starClass(n, r)}" `)).join('');
		s.setAttribute('role', 'img');
		s.setAttribute('aria-label', ratingWords(r));
		return s;
	}

	// ── What's kept on this device ───────────────

	let D;
	try { D = JSON.parse(localStorage.getItem(STORE)); } catch (e) {}
	D = Object.assign({ entries: {}, drafts: {}, queue: [], lastSync: 0 }, D || {});
	let C = { url: '', key: '' };
	try { C = Object.assign(C, JSON.parse(localStorage.getItem(SHEET))); } catch (e) {}
	const keep = () => { try { localStorage.setItem(STORE, JSON.stringify(D)); return true; } catch (e) { say('This device is out of room, so this wasn\u2019t saved.'); return false; } };
	const keepSheet = () => { try { localStorage.setItem(SHEET, JSON.stringify(C)); } catch (e) {} };
	function queue(op, later) {
		D.queue = D.queue.filter(o => o.id !== op.id);
		D.queue.push(op);
		if (!later) keep();
	}

	// ── Syncing with the Sheet ───────────────────

	let syncing = false, again = false, problem = '';
	const connected = () => !!(C.url && C.key);
	function toSheet(op) {
		if (op.type === 'save') return D.entries[op.id] && { action: 'save', table: J.TABLE, headers: J.COLUMNS.map(c => c[0]), formats: J.COLUMNS.map(c => c[1]), rows: [J.row(D.entries[op.id])] };
		if (op.type === 'delete') return { action: 'delete', table: J.TABLE, id: 'Entry ID', ids: [op.id] };
	}

	// Tells apart being offline from the Sheet not answering (a wrong address, or not shared with Anyone)
	const reach = (url, options) => fetch(url, options).catch(() => { throw new Error(navigator.onLine ? 'unreachable' : 'offline'); });
	async function sync() {
		if (!connected()) return showSync();
		if (syncing) { again = true; return; }
		syncing = true;
		problem = '';
		showSync();
		const sent = D.queue.slice();
		try {
			// Every save goes in one batch, so a big import is one quick request
			const ops = sent.map(toSheet).filter(Boolean), saves = ops.filter(o => o.action === 'save');
			const batch = saves.length ? [Object.assign({}, saves[0], { rows: saves.flatMap(o => o.rows) })] : [];
			const answer = await reach(C.url, { method: 'POST', body: JSON.stringify({ key: C.key, ops: batch.concat(ops.filter(o => o.action !== 'save')), pull: [J.TABLE] }) }).then(r => r.json());
			if (!answer.ok) throw new Error(answer.error === 'key' ? 'key' : 'sheet: ' + answer.error);
			D.queue = D.queue.filter(op => !sent.includes(op));
			const fresh = J.fromTable(answer.tables[J.TABLE]);
			for (const op of D.queue) {
				if (op.type === 'save' && D.entries[op.id]) fresh[op.id] = D.entries[op.id];
				if (op.type === 'delete') delete fresh[op.id];
			}
			D.entries = fresh;
			D.lastSync = Date.now();
			keep();
			renderAll();
		} catch (err) {
			problem = err instanceof SyntaxError ? 'not data' : err.message || 'something went wrong';  // SyntaxError: a web page came back, not data
			if (!['key', 'offline', 'unreachable', 'not data'].includes(problem)) console.error(err);
		} finally {
			syncing = false;
			showSync();
			if (again) { again = false; sync(); }
		}
	}

	function showSync() {
		const waiting = D.queue.length, changes = waiting === 1 ? '1 change' : `${waiting} changes`;
		let text;
		if (!connected()) text = 'Saved on this device only. Turn on sync in Settings.';
		else if (syncing) text = 'Syncing…';
		else if (problem === 'key') text = 'Not syncing: the key is wrong. Check it in Settings.';
		else if (problem === 'not data') text = 'Not syncing: the address sent back a web page, not data. Check that it ends in /exec and the script is deployed with access for Anyone.';
		else if (problem === 'unreachable') text = 'Couldn\u2019t sync. Check the address in Settings, and that the script is deployed with access for Anyone.';
		else if (problem === 'offline') text = waiting ? `Offline. ${changes} will sync when you're back online.` : 'Offline. Showing what\u2019s on this device.';
		else if (problem) text = `Couldn't sync: ${problem}.`;
		else text = waiting ? `${changes} waiting to sync.` : 'Synced.';
		$('sync').textContent = text;
		showNudge();
	}

	// ── Views ────────────────────────────────────

	const view = () => document.querySelector('[name=view]:checked').value;
	function showView() {
		for (const v of ['log', 'history', 'progress']) $('view-' + v).hidden = view() !== v;
		renderAll();
	}
	function go(v) {
		document.querySelector(`[name=view][value=${v}]`).checked = true;
		showView();
	}
	document.querySelectorAll('[name=view]').forEach(r => r.addEventListener('change', showView));

	// Open a day on Write, ready to change
	function edit(date) {
		$('reader').close();
		go('log');
		$('date').value = date;
		say('');
		loadDate(true);
		scrollTo({ top: 0, behavior: 'smooth' });
	}

	// ── Log ──────────────────────────────────────
	// One entry a day. What you type is kept as a draft on this device until you save.

	let editing = null, emoji = '', rating = 0, touched = false, emojiError = '';
	const onDate = d => J.newest(D.entries).find(e => e.date === d);
	// Messages pop up at the bottom for a few seconds, longer if there's more to read; a deletion offers Undo.
	// As a popover, a toast shows above any open pop-up, like Settings.
	let toastTimer;
	function say(text, undo) {
		if (!text) return;  // nothing to say: let any message finish on its own
		const t = $('toast');
		clearTimeout(toastTimer);
		$('toast-text').textContent = text;
		$('toast-undo').hidden = !undo;
		$('toast-undo').onclick = () => { hide(); undo(); };
		if (t.showPopover) { try { if (t.matches(':popover-open')) t.hidePopover(); t.showPopover(); } catch (e) {} }
		requestAnimationFrame(() => t.classList.add('show'));
		const hide = () => { t.classList.remove('show'); setTimeout(() => { if (!t.classList.contains('show') && t.hidePopover) try { t.hidePopover(); } catch (e) {} }, 250); };
		toastTimer = setTimeout(hide, Math.min(8000, (undo ? 6000 : 3000) + text.length * 30));
	}
	let lat = '', lng = '';  // set when you tap the pin, cleared if you type a different place
	const form = () => ({ title: $('title').value, text: $('text').value, emoji, rating, location: $('location').value, lat, lng });
	const same = (a, b) => a.title.trim() === b.title.trim() && a.text.trim() === b.text.trim() && a.emoji === b.emoji && (a.rating || 0) === (b.rating || 0) && (a.location || '').trim() === (b.location || '').trim() && String(a.lat ?? '') === String(b.lat ?? '');
	const blank = { title: '', text: '', emoji: '', rating: 0, location: '', lat: '', lng: '' };

	// A day you've posted shows the post, unless you're editing it (or left unsaved edits)
	let changing = false;
	function loadDate(change) {
		const d = $('date').value || today(), e = onDate(d), saved = e || blank, draft = D.drafts[d];
		editing = e ? e.id : null;
		touched = false;
		const use = draft && !same(draft, saved) ? draft : saved;
		if (draft && use === saved) { delete D.drafts[d]; keep(); }
		changing = !!e && (change === true || use === draft);
		$('posted').hidden = !e || changing;
		$('form').hidden = !!e && !changing;
		if (e) renderPosted(e);
		$('title').value = use.title;
		$('text').value = use.text;
		emoji = use.emoji;
		rating = use.rating || 0;
		$('location').value = use.location || '';
		lat = use.lat ?? '';
		lng = use.lng ?? '';
		$('locate-status').textContent = '';
		renderPlaces();
		$('own-emoji').value = '';
		setEmojiError('');
		renderEmojis();
		renderStars();
		requestAnimationFrame(() => fit($('text')));
		countWords();
		$('editing').hidden = !changing;
		if (changing) $('editing-text').textContent = `Editing your entry from ${niceDate(d, true)}.`;
		$('draft').hidden = use !== draft;
		if (use === draft) $('draft-text').textContent = `Picked up your unsaved draft from ${new Date(draft.at).toLocaleString('en-CA', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })}.`.replace('..', '.');
		$('save').textContent = e ? 'Save changes' : 'Post';
		$('cancel').hidden = $('delete-row').hidden = !e;
		renderMemories();
	}

	function renderPosted(e) {
		const when = e.updated && e.updated !== e.logged ? `Posted ${niceDate(new Date(e.logged).toLocaleDateString('en-CA'))}, edited ${new Date(e.updated).toLocaleString('en-CA', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })}` : e.logged ? `Posted ${new Date(e.logged).toLocaleString('en-CA', { month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit' })}` : '';
		$('posted-body').replaceChildren(
			...(e.emoji || e.rating ? [el('p', { className: 'posted-top' }, ...(e.emoji ? [el('span', { className: 'big-emoji', textContent: e.emoji })] : []), ...(e.rating ? [starRow(e.rating)] : []))] : []),
			...(e.title ? [el('h2', { textContent: e.title })] : []),
			el('p', { className: 'posted-text', textContent: e.text }),
			...placeLine(e),
			...(when ? [el('p', { className: 'posted-when muted', textContent: when })] : []));
	}
	$('edit').addEventListener('click', () => { say(''); loadDate(true); $('text').focus(); });
	$('cancel').addEventListener('click', () => {
		clearTimeout(draftTimer);
		delete D.drafts[$('date').value || today()];
		keep();
		$('draft-status').textContent = '';
		say('');
		loadDate();
	});

	// Keep a draft a moment after you stop typing
	let draftTimer;
	function changed() {
		touched = true;
		clearTimeout(draftTimer);
		draftTimer = setTimeout(saveDraft, 400);
	}
	function saveDraft() {
		const d = $('date').value || today(), now = form(), saved = onDate(d) || blank;
		if (same(now, saved)) delete D.drafts[d];
		else D.drafts[d] = Object.assign(now, { at: Date.now() });
		if (keep()) $('draft-status').textContent = D.drafts[d] ? 'Draft kept on this device.' : '';
	}
	const countWords = () => { const n = J.words($('text').value); $('words').textContent = n ? (n === 1 ? '1 word' : `${n} words`) : ''; };

	$('title').addEventListener('input', changed);
	$('text').addEventListener('input', () => { fit($('text')); countWords(); changed(); });
	$('date').addEventListener('change', () => { clearTimeout(draftTimer); say(''); $('draft-status').textContent = ''; loadDate(); });
	$('discard').addEventListener('click', () => {  // discards a draft, back to what was posted (or blank)
		delete D.drafts[$('date').value || today()];
		keep();
		$('draft-status').textContent = '';
		loadDate();
		say('Draft discarded.');
	});

	// Emoji: your last five, or one of your own in the dashed pill
	function renderEmojis() {
		const recent = J.recentEmojis(D.entries), own = emoji && !recent.includes(emoji);
		$('emojis').replaceChildren(...recent.map(x => {
			const input = el('input', { type: 'radio', name: 'emoji', value: x, checked: x === emoji });
			input.setAttribute('aria-label', x);
			return el('label', {}, input, el('span', { textContent: x }));
		}));
		$('own-radio').checked = !!own;
		if (own) $('own-emoji').value = emoji;
	}
	function setEmojiError(text) {
		emojiError = text;
		$('emoji-error').textContent = text;
		$('own-emoji').setAttribute('aria-invalid', text ? 'true' : 'false');
	}
	// Tapping the one that's picked unpicks it, since an emoji is optional
	$('emojis').addEventListener('click', e => {
		const input = e.target.closest('input[name=emoji]');
		if (!input) return;
		if (input.value === emoji) { input.checked = false; emoji = ''; }
		else { emoji = input.value; $('own-emoji').value = ''; $('own-radio').checked = false; setEmojiError(''); }
		changed();
	});
	$('own-emoji').addEventListener('input', () => {
		const check = J.checkEmoji($('own-emoji').value);
		document.querySelectorAll('[name=emoji]').forEach(r => { r.checked = false; });
		if (check.error) { setEmojiError(check.error); $('own-radio').checked = false; emoji = ''; return changed(); }
		setEmojiError('');
		emoji = check.emoji;
		const pill = document.querySelector(`#emojis input[value="${CSS.escape(emoji)}"]`);
		if (pill) { pill.checked = true; $('own-emoji').value = ''; $('own-radio').checked = false; }
		else $('own-radio').checked = !!emoji;
		changed();
	});

	// Location: type one, pick one you've used, or tap the pin to fill in where you are
	function renderPlaces() {
		$('places').replaceChildren(...J.places(D.entries).slice(0, 20).map(p => el('option', { value: p })));
	}
	let typedFrom = '';
	$('location').addEventListener('focus', () => { typedFrom = $('location').value; });
	$('location').addEventListener('input', () => {
		if ($('location').value.trim() !== typedFrom.trim()) { lat = lng = ''; }  // a different place than the pin found
		$('locate-status').textContent = '';
		changed();
	});
	$('locate').addEventListener('click', () => {
		if (!navigator.geolocation) { $('locate-status').textContent = 'This browser can\u2019t find your location. Type a place instead.'; return; }
		$('locate').disabled = true;
		$('locate-status').textContent = 'Finding where you are…';
		navigator.geolocation.getCurrentPosition(async pos => {
			const la = Math.round(pos.coords.latitude * 1e4) / 1e4, lo = Math.round(pos.coords.longitude * 1e4) / 1e4;
			let name = '';
			try { name = await placeName(la, lo); } catch (e) {}
			$('locate').disabled = false;
			$('location').value = name || `${la}, ${lo}`;
			typedFrom = $('location').value;
			lat = la; lng = lo;
			$('locate-status').textContent = name ? 'Filled in from where you are. You can change the wording.' : 'Couldn\u2019t look up the place name, so the coordinates are filled in. You can type a name over them.';
			changed();
		}, err => {
			$('locate').disabled = false;
			$('locate-status').textContent = err.code === 1 ? 'Location is off for this site. Allow it in your browser or phone settings, or type a place.' : 'Couldn\u2019t find where you are just now. Type a place instead.';
		}, { enableHighAccuracy: false, timeout: 15000, maximumAge: 600000 });
	});
	// A town or city name from OpenStreetMap; only asked when you tap the pin
	async function placeName(la, lo) {
		const r = await fetch(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=10&addressdetails=1&lat=${la}&lon=${lo}`, { referrerPolicy: 'origin', headers: { 'Accept-Language': navigator.language || 'en' } });
		if (!r.ok) return '';
		const a = (await r.json()).address || {};
		const town = a.city || a.town || a.village || a.hamlet || a.municipality || a.county || '';
		const region = a.state || a.province || a.region || '';
		return [town, region && region !== town ? region : (town ? '' : a.country)].filter(Boolean).join(', ') || a.country || '';
	}
	// A place shown with an entry, and a map link when it came from the pin
	const apple = /iPhone|iPad|Macintosh/.test(navigator.userAgent);
	function placeLine(e) {
		if (!e.location) return [];
		const p = el('p', { className: 'place muted' }, el('span', { textContent: '\u{1F4CD} ' }));
		if (e.lat !== '' && e.lat !== undefined && e.lng !== '' && e.lng !== undefined) {
			const href = apple ? `https://maps.apple.com/?ll=${e.lat},${e.lng}&q=${encodeURIComponent(e.location)}` : `https://www.google.com/maps/search/?api=1&query=${e.lat},${e.lng}`;
			p.append(el('a', { href, target: '_blank', rel: 'noopener', textContent: e.location }));
		} else p.append(e.location);
		return [p];
	}

	// Stars: tap once for a full star, again for a half, and a third time to clear
	function renderStars() {
		$('stars').querySelectorAll('button').forEach(b => {
			const n = Number(b.dataset.n);
			b.className = starClass(n, rating);
			b.setAttribute('aria-checked', n === Math.ceil(rating) ? 'true' : 'false');
		});
		$('rating-text').textContent = rating ? ratingWords(rating) : 'Not rated';
	}
	$('stars').innerHTML = [1, 2, 3, 4, 5].map(n => `<button type="button" role="radio" data-n="${n}" aria-label="${n} star${n > 1 ? 's' : ''}">${STAR}</button>`).join('');
	$('stars').addEventListener('click', e => {
		const b = e.target.closest('button');
		if (!b) return;
		const n = Number(b.dataset.n);
		rating = rating === n ? n - 0.5 : rating === n - 0.5 ? 0 : n;
		renderStars();
		changed();
	});

	$('save').addEventListener('click', () => {
		if (emojiError) { say('Fix the emoji first, or clear it.'); $('own-emoji').focus(); return; }
		if (!$('text').value.trim()) { say('Write something first.'); $('text').focus(); return; }
		const d = $('date').value || today(), old = editing && D.entries[editing], now = new Date().toISOString();
		const place = $('location').value.trim();
		const entry = { id: editing || uuid(), date: d, title: $('title').value.trim(), text: $('text').value.trim(), emoji, rating, location: place, lat: place ? lat : '', lng: place ? lng : '', logged: old ? old.logged : now, updated: now };
		clearTimeout(draftTimer);
		const same = (a, b) => ['date', 'title', 'text', 'emoji', 'rating', 'location'].every(k => String(a[k] ?? '') === String(b[k] ?? ''));
		if (old && same(old, entry)) { delete D.drafts[d]; keep(); $('draft-status').textContent = ''; loadDate(); return; }  // nothing changed
		D.entries[entry.id] = entry;
		delete D.drafts[d];
		queue({ type: 'save', id: entry.id });
		$('draft-status').textContent = '';
		say(old ? 'Changes saved.' : 'Posted.');
		loadDate();
		sync();
	});
	$('delete').addEventListener('click', () => {
		const e = D.entries[editing];
		if (!e) return;
		delete D.entries[e.id];
		delete D.drafts[e.date];
		queue({ type: 'delete', id: e.id });
		loadDate();
		sync();
		say(`Deleted your entry from ${niceDate(e.date, true)}.`, () => {
			D.entries[e.id] = e;
			queue({ type: 'save', id: e.id });
			loadDate();
			renderAll();
			sync();
			say('It\u2019s back.');
		});
	});

	// On this day
	function renderMemories() {
		const list = J.memories(D.entries, $('date').value || today()).slice(0, 4);
		$('memories').hidden = !list.length;
		$('memory-list').replaceChildren(...list.map(({ e, label }) => {
			const b = el('button', { type: 'button', className: 'memory' },
				el('span', { className: 'muted', textContent: `${label} · ${niceDate(e.date, true)}` }),
				...(e.emoji || e.title ? [el('b', { textContent: [e.emoji, e.title].filter(Boolean).join(' ') })] : e.rating ? [starRow(e.rating)] : []),
				el('span', { className: 'clip', textContent: e.text }));
			b.addEventListener('click', () => read(e));
			return b;
		}));
	}

	// ── Reading one entry ────────────────────────

	let randomMode = false;
	function read(e, random) {
		randomMode = !!random;
		$('reader-title').textContent = niceDate(e.date, true);
		$('reader-body').replaceChildren(
			...(e.emoji || e.rating ? [el('p', { className: 'reader-top' }, ...(e.emoji ? [el('span', { className: 'big-emoji', textContent: e.emoji })] : []), ...(e.rating ? [starRow(e.rating)] : []))] : []),
			...(e.title ? [el('h3', { className: 'reader-heading', textContent: e.title })] : []),
			el('p', { className: 'reader-text', textContent: e.text }),
			...placeLine(e),
			el('p', { className: 'muted', textContent: fullDate(e.date) }));
		$('reader-edit').onclick = () => edit(e.date);
		$('reader-another').hidden = !randomMode;
		if (!$('reader').open) $('reader').showModal();
		$('reader').querySelector('.dialog-body').scrollTop = 0;
	}
	function random() {
		const list = J.newest(D.entries);
		if (!list.length) return;
		const current = $('reader').open && randomMode ? $('reader-title').textContent : '';
		let pick, tries = 0;
		do { pick = list[Math.floor(Math.random() * list.length)]; } while (list.length > 1 && niceDate(pick.date, true) === current && ++tries < 10);
		read(pick, true);
	}
	$('random').addEventListener('click', random);
	$('reader-another').addEventListener('click', random);

	// ── History ──────────────────────────────────

	let count = 30;
	const monthName = m => new Date(m + '-15T12:00').toLocaleDateString('en-CA', { month: 'long', year: 'numeric' });
	function matches() {
		const words = $('search').value.toLowerCase().split(/\s+/).filter(Boolean);
		const pick = $('filter-emoji').value, least = Number($('filter-rating').value);
		return J.newest(D.entries).filter(e => {
			if (pick && e.emoji !== pick) return false;
			if (least && e.rating < least) return false;
			const hay = (e.title + ' ' + e.text + ' ' + (e.location || '')).toLowerCase();
			return words.every(w => hay.includes(w));
		});
	}

	function renderFilters() {
		const used = {};
		for (const e of Object.values(D.entries)) if (e.emoji) used[e.emoji] = (used[e.emoji] || 0) + 1;
		const pick = $('filter-emoji').value;
		$('filter-emoji').replaceChildren(el('option', { value: '', textContent: 'Any emoji' }),
			...Object.keys(used).sort((a, b) => used[b] - used[a]).map(x => el('option', { value: x, textContent: `${x}  ${used[x]}`, selected: x === pick })));
		const months = {};
		for (const e of Object.values(D.entries)) months[e.date.slice(0, 7)] = (months[e.date.slice(0, 7)] || 0) + 1;
		$('jump').replaceChildren(el('option', { value: '', textContent: 'Go to a month' }),
			...Object.keys(months).sort().reverse().map(m => el('option', { value: m, textContent: `${monthName(m)} (${months[m]})` })));
		$('jump').disabled = !Object.keys(months).length;
	}

	function renderHistory() {
		renderFilters();
		const list = matches(), filtering = $('search').value.trim() || $('filter-emoji').value || $('filter-rating').value;
		$('found').textContent = filtering ? (list.length === 1 ? '1 entry' : `${list.length} entries`) : '';
		$('random').disabled = !Object.keys(D.entries).length;
		const shown = list.slice(0, count), out = [];
		let month = '';
		for (const e of shown) {
			if (e.date.slice(0, 7) !== month) {
				month = e.date.slice(0, 7);
				out.push(el('h2', { className: 'month-name', id: 'month-' + month, textContent: monthName(month) }));
			}
			const button = el('button', { type: 'button', className: 'icon-btn', innerHTML: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="M13.5 6.5l4 4"/></svg>' });
			button.setAttribute('aria-label', `Edit ${niceDate(e.date)}`);
			button.addEventListener('click', () => edit(e.date));
			out.push(el('article', { className: 'jentry' },
				el('div', { className: 'jentry-head' },
					el('div', {},
						el('span', { className: 'muted', textContent: niceDate(e.date, true) }),
						...(e.emoji ? [el('span', { className: 'jentry-emoji', textContent: e.emoji })] : []),
						...(e.rating ? [starRow(e.rating)] : [])),
					button),
				...(e.title ? [el('b', { className: 'jentry-title', textContent: e.title })] : []),
				el('p', { textContent: e.text }),
				...placeLine(e)));
		}
		$('history').replaceChildren(...(out.length ? out : [el('p', { className: 'muted', textContent: Object.keys(D.entries).length ? 'Nothing matches.' : 'Nothing written yet.' })]));
		$('more-history').hidden = list.length <= count;
	}
	let searchTimer;
	$('search').addEventListener('input', () => { clearTimeout(searchTimer); searchTimer = setTimeout(() => { count = 30; renderHistory(); }, 150); });
	for (const id of ['filter-emoji', 'filter-rating']) $(id).addEventListener('change', () => { count = 30; renderHistory(); });
	$('more-history').addEventListener('click', () => { count += 30; renderHistory(); });
	$('jump').addEventListener('change', () => {
		const m = $('jump').value;
		if (!m) return;
		$('search').value = '';
		$('filter-emoji').value = $('filter-rating').value = '';
		const list = matches(), at = list.findIndex(e => e.date.slice(0, 7) === m);
		count = Math.max(count, at + 30);
		renderHistory();
		$('jump').value = '';
		const head = $('month-' + m);
		if (head) head.scrollIntoView({ behavior: 'smooth' });
	});

	// ── Progress ─────────────────────────────────

	function renderProgress() {
		const all = J.newest(D.entries).reverse();
		if (!all.length) {
			$('calendar').replaceChildren(el('p', { className: 'muted', textContent: 'Write your first entry to see your progress here.' }));
			for (const id of ['stats', 'chart', 'top-emojis']) $(id).replaceChildren();
			$('chart-box').hidden = $('emoji-box').hidden = $('place-box').hidden = true;
			return;
		}
		const t = today(), width = $('calendar').clientWidth || 600;
		$('calendar').innerHTML = J.calendar(D.entries, t, width);  // only dates and numbers go in

		const s = J.streaks(D.entries, t), year = t.slice(0, 4), days = new Set(all.map(e => e.date));
		const thisYear = [...days].filter(d => d.startsWith(year)).length, sofar = J.day(t) - J.day(year + '-01-01') + 1;
		const rated = all.filter(e => e.rating && J.day(t) - J.day(e.date) < 30);
		const totalWords = all.reduce((n, e) => n + J.words(e.text), 0);
		const stat = (title, value, sub) => el('div', {}, el('dt', { textContent: title }), el('dd', { textContent: value }), el('span', { className: 'muted', textContent: sub }));
		const plural = (n, one, many) => `${n.toLocaleString('en-CA')} ${n === 1 ? one : many}`;
		$('stats').replaceChildren(
			stat('Streak', plural(s.current, 'day', 'days'), s.current ? 'in a row' : 'Write today to start one'),
			stat('Longest streak', plural(s.longest, 'day', 'days'), 'in a row'),
			stat('This year', plural(thisYear, 'day', 'days'), `of ${sofar} so far`),
			stat('Entries', plural(days.size, 'day', 'days'), `since ${niceDate(all[0].date)}`),
			stat('Average rating', rated.length ? `${(rated.reduce((n, e) => n + e.rating, 0) / rated.length).toFixed(1)} of 5` : 'None yet', 'last 30 days'),
			stat('Words', totalWords.toLocaleString('en-CA'), `about ${Math.round(totalWords / days.size)} a day`),
		);

		const range = document.querySelector('[name=range]:checked').value, from = range === 'all' ? '' : J.addDays(t, -Number(range));
		const ratings = all.filter(e => e.rating && e.date >= from);
		$('chart-box').hidden = false;
		if (ratings.length) $('chart').innerHTML = J.chart(ratings, $('chart').clientWidth || 600);
		else $('chart').replaceChildren(el('p', { className: 'muted', textContent: 'No ratings in this time yet.' }));

		const used = {};
		for (const e of all) if (e.emoji) used[e.emoji] = (used[e.emoji] || 0) + 1;
		const top = Object.keys(used).sort((a, b) => used[b] - used[a]).slice(0, 10);
		const where = {};
		for (const e of all) if (e.location) where[e.location] = (where[e.location] || 0) + 1;
		const spots = Object.keys(where).sort((a, b) => where[b] - where[a]).slice(0, 8);
		$('place-box').hidden = !spots.length;
		$('top-places').replaceChildren(...spots.map(x => el('li', {}, el('span', { textContent: x }), el('span', { className: 'muted', textContent: where[x] }))));
		$('emoji-box').hidden = !top.length;
		$('top-emojis').replaceChildren(...top.map(x => el('li', {}, el('span', { className: 'jentry-emoji', textContent: x }), el('span', { textContent: used[x] }))));
	}
	document.querySelectorAll('[name=range]').forEach(r => r.addEventListener('change', renderProgress));
	let resized;
	addEventListener('resize', () => { clearTimeout(resized); resized = setTimeout(() => { if (view() === 'progress') renderProgress(); }, 150); });

	// ── A bubble above Settings until a Sheet is connected ──

	// Closing it hides it until the page is opened again
	let nudgeClosed = false;
	function showNudge() {
		$('nudge').hidden = connected() || nudgeClosed;
	}
	$('nudge-close').addEventListener('click', () => {
		nudgeClosed = true;
		$('nudge').hidden = true;
	});
	$('nudge-settings').addEventListener('click', () => $('open-settings').click());

	// ── Pop-ups ──────────────────────────────────


	// Opening a pop-up focuses the pop-up itself, so Done isn't highlighted
	const showModal = HTMLDialogElement.prototype.showModal;
	HTMLDialogElement.prototype.showModal = function () {
		showModal.call(this);
		this.tabIndex = -1;
		this.focus({ preventScroll: true });
	};

	// iPhone: keep pop-ups above the keyboard, and their header (with Done) in view
	(function () {
		const vv = window.visualViewport;
		if (vv) {
			// With the keyboard up, Safari shifts the page; an open pop-up is placed in what's actually
			// on screen, above the keyboard, so the box you're typing in stays visible
			const fit = () => {
				document.documentElement.style.setProperty('--vh', vv.height + 'px');
				const keyboard = vv.height < innerHeight - 80;
				document.querySelectorAll('dialog[open]').forEach(d => {
					if (keyboard) Object.assign(d.style, { top: vv.offsetTop + 8 + 'px', bottom: 'auto', margin: '0 auto', maxHeight: vv.height - 16 + 'px' });
					else Object.assign(d.style, { top: '', bottom: '', margin: '', maxHeight: '' });
					const f = d.querySelector(':focus');
					if (keyboard && f && f.matches('input, textarea, select')) { d.scrollTop = 0; f.scrollIntoView({ block: 'nearest' }); }
				});
			};
			vv.addEventListener('resize', fit);
			vv.addEventListener('scroll', fit);
			fit();
		}
		document.querySelectorAll('dialog').forEach(d => {
			d.addEventListener('scroll', () => { if (d.scrollTop) d.scrollTop = 0; });
			d.addEventListener('focusin', e => {
				const body = d.querySelector('.dialog-body');
				if (body && body.contains(e.target)) setTimeout(() => { d.scrollTop = 0; e.target.scrollIntoView({ block: 'nearest' }); }, 300);
			});
		});
	})();

	document.querySelectorAll('dialog').forEach(d => {
		d.querySelector('[data-close]').addEventListener('click', () => d.close());
		d.addEventListener('click', e => { if (e.target === d) d.close(); });
	});
	$('open-guide').addEventListener('click', () => $('guide').showModal());
	$('open-settings').addEventListener('click', () => {
		fillConnection();
		$('settings').showModal();
	});

	// ── The Sheet connection ─────────────────────
	// Once connected, the address and key are locked until you tap Edit.

	let editingSheet = false;
	function showConnection(message) {
		const on = connected(), locked = on && !editingSheet;
		for (const id of ['url', 'key']) { $(id).readOnly = locked; $(id).classList.toggle('locked', locked); }
		$('connect').disabled = locked;
		$('edit-sheet').disabled = !on;
		$('edit-sheet').textContent = editingSheet ? 'Cancel' : 'Edit';
		$('disconnect').hidden = !(on && editingSheet);
		$('sheet-state').className = 'sheet-state' + (on ? ' on' : '') + (on && problem && problem !== 'offline' ? ' trouble' : '');
		$('sheet-state-text').textContent = !on ? 'Not connected' : problem === 'key' ? 'Key not accepted' : problem && problem !== 'offline' ? 'Connected, but not syncing' : problem === 'offline' ? 'Connected, offline for now' : 'Sync is on';
		$('connect-status').textContent = message !== undefined ? message : on ? $('sync').textContent : 'Paste in the address and key from setting up sync, then tap Save. The Guide shows how.';
	}
	function fillConnection() {
		const c = C;
		$('url').value = c.url;
		$('key').value = c.key;
		editingSheet = false;
		showConnection();
	}
	// The Guide link in Settings opens the Guide at the Sheet setup
	document.querySelectorAll('[data-open-guide]').forEach(b => b.addEventListener('click', () => {
		$('settings').close();
		$('guide').showModal();
		const at = $(b.dataset.openGuide || 'guide-setup');
		if (at) at.scrollIntoView({ block: 'start' });
	}));
	$('edit-sheet').addEventListener('click', () => {
		if (editingSheet) return fillConnection();  // Cancel puts back what was there
		editingSheet = true;
		showConnection('Change the address or key, then tap Save.');
		$('url').focus();
	});
	$('connect').addEventListener('click', async () => {
		const url = $('url').value.trim(), key = $('key').value.trim();
		if (!/^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/.test(url)) {
			showConnection('That address doesn\u2019t look right. It starts with https://script.google.com/macros/s/ and ends with /exec.');
			return;
		}
		if (!key) { showConnection('Paste in the key too.'); return; }
		C = { url, key };
		keepSheet();
		editingSheet = false;
		showConnection('Connecting…');
		await sync();
		showConnection(problem ? $('sync').textContent : 'Connected. Your entries are syncing.');
	});
	$('disconnect').addEventListener('click', () => {
		C = { url: '', key: '' };
		keepSheet();
		problem = '';
		fillConnection();
		showConnection('Sync is off on this device. Your entries stay here, and in what was already synced.');
		showSync();
	});

	$('copy-script').addEventListener('click', async () => {
		const button = $('copy-script');
		try {
			const text = fetch('../../assets/gs/sheet-script.gs').then(r => { if (!r.ok) throw new Error(); return r.text(); });
			if (window.ClipboardItem) await navigator.clipboard.write([new ClipboardItem({ 'text/plain': text.then(t => new Blob([t], { type: 'text/plain' })) })]);
			else await navigator.clipboard.writeText(await text);
			button.textContent = 'Copied';
		} catch (e) {
			button.textContent = 'Couldn\u2019t copy';
			open('../../assets/gs/sheet-script.gs', '_blank', 'noopener');
		}
		setTimeout(() => { button.textContent = 'Copy the script'; }, 2000);
	});

	$('export').addEventListener('click', () => {
		const cell = v => /[",\n\r]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v);
		const lines = [J.COLUMNS.map(c => c[0])].concat(J.newest(D.entries).reverse().map(J.row));
		const link = el('a', { href: URL.createObjectURL(new Blob(['\ufeff' + lines.map(r => r.map(cell).join(',')).join('\r\n')], { type: 'text/csv' })), download: `journal-${today()}.csv` });
		link.click();
		setTimeout(() => URL.revokeObjectURL(link.href), 60000);
	});

	// ── Importing ────────────────────────────────
	// Pick a CSV in Settings, or drop one anywhere on the page.

	let pending = null;
	function importFile(file) {
		if (!file) return;
		if (!/\.(csv|txt|tsv)$/i.test(file.name) && !/csv|text/.test(file.type)) return showImport('That isn\u2019t a CSV file.');
		if (file.size > 20e6) return showImport('That file is too big to import.');
		const reader = new FileReader();
		reader.onload = () => {
			const got = J.readCSV(String(reader.result), today());
			if (got.error) return showImport(got.error);
			if (!got.entries.length) return showImport('Nothing to import. ' + skipped(got.notes));
			const overlap = got.entries.filter(e => onDate(e.date)).length;
			pending = got;
			const n = got.entries.length, them = n === 1 ? '1 entry' : `${n.toLocaleString('en-CA')} entries`;
			const span = n > 1 ? `, from ${niceDate(got.entries[0].date)} to ${niceDate(got.entries[n - 1].date)}` : '';
			showImport(`Found ${them} in ${file.name}${span}.` + (overlap ? ` ${overlap === 1 ? '1 is for a day' : `${overlap.toLocaleString('en-CA')} are for days`} you've already written.` : ''), skipped(got.notes), overlap);
		};
		reader.onerror = () => showImport('Couldn\u2019t read that file.');
		reader.readAsText(file);
	}

	function skipped(n) {
		const bits = [];
		if (n.noDate) bits.push(`${n.noDate} without a date I could read`);
		if (n.empty) bits.push(`${n.empty} with no entry`);
		if (n.future) bits.push(`${n.future} dated in the future`);
		const out = [];
		if (bits.length) out.push(`Skipping ${bits.join(', ')}.`);
		if (n.repeats) out.push(`${n.repeats} ${n.repeats === 1 ? 'day was' : 'days were'} in the file more than once, so the last one is used.`);
		if (n.emoji) out.push(`${n.emoji} ${n.emoji === 1 ? 'emoji wasn\u2019t' : 'emojis weren\u2019t'} one emoji, so ${n.emoji === 1 ? 'it\u2019s' : 'they\u2019re'} left off.`);
		if (n.rating) out.push(`${n.rating} ${n.rating === 1 ? 'rating wasn\u2019t' : 'ratings weren\u2019t'} 0 to 5, so ${n.rating === 1 ? 'it\u2019s' : 'they\u2019re'} left off.`);
		return out.join(' ');
	}

	// overlap: undefined for a message only, 0 to just import, more to ask what to do with days you've written
	function showImport(text, more, overlap) {
		$('import-text').textContent = text;
		$('import-more').textContent = more || '';
		$('import-go').hidden = overlap === undefined;
		$('import-go').textContent = overlap ? 'Replace' : 'Import';
		$('import-skip').hidden = !overlap;
		$('import-cancel').textContent = overlap === undefined ? 'Done' : 'Cancel';
		if (overlap === undefined) pending = null;
		if (!$('importer').open) $('importer').showModal();
	}

	function runImport(replace) {
		if (!pending) return;
		const now = new Date().toISOString();
		let added = 0, replaced = 0, kept = 0;
		for (const e of pending.entries) {
			const old = onDate(e.date);
			if (old && !replace) { kept++; continue; }
			const entry = Object.assign({ id: old ? old.id : uuid(), logged: old ? old.logged : now, updated: now }, e);
			D.entries[entry.id] = entry;
			queue({ type: 'save', id: entry.id }, true);
			old ? replaced++ : added++;
		}
		pending = null;
		keep();
		const bits = [`Imported ${(added + replaced).toLocaleString('en-CA')} ${added + replaced === 1 ? 'entry' : 'entries'}.`];
		if (replaced) bits.push(`${replaced.toLocaleString('en-CA')} replaced what you'd written.`);
		if (kept) bits.push(`Kept what you'd already written for ${kept.toLocaleString('en-CA')} ${kept === 1 ? 'day' : 'days'}.`);
		showImport(bits.join(' '), connected() ? 'They\u2019re syncing now.' : 'They\u2019re on this device. Turn on sync in Settings to have them on your other devices too.');
		touched = false;
		renderAll();
		sync();
	}
	$('import-go').addEventListener('click', () => runImport(true));
	$('import-skip').addEventListener('click', () => runImport(false));
	$('import-cancel').addEventListener('click', () => { pending = null; $('importer').close(); });
	$('import-pick').addEventListener('click', () => $('import-file').click());
	$('import-file').addEventListener('change', () => { importFile($('import-file').files[0]); $('import-file').value = ''; });

	// Dropping a file anywhere on the page
	let drags = 0;
	const hasFile = e => [...(e.dataTransfer && e.dataTransfer.types || [])].includes('Files');
	addEventListener('dragenter', e => {
		if (!hasFile(e)) return;
		e.preventDefault();
		drags++;
		document.querySelectorAll('dialog[open]').forEach(d => d.close());  // pop-ups would cover the drop area
		$('drop').hidden = false;
	});
	addEventListener('dragover', e => { if (hasFile(e)) { e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; } });
	addEventListener('dragleave', e => { if (!hasFile(e)) return; if (--drags <= 0) { drags = 0; $('drop').hidden = true; } });
	addEventListener('drop', e => {
		if (!hasFile(e)) return;
		e.preventDefault();
		drags = 0;
		$('drop').hidden = true;
		$('settings').close();
		importFile(e.dataTransfer.files[0]);
	});

	// ── Starting up ──────────────────────────────

	function renderAll() {
		if (view() === 'log') { if (touched) { renderEmojis(); renderMemories(); } else loadDate(changing); }  // never wipe what you're typing
		if (view() === 'history') renderHistory();
		if (view() === 'progress') renderProgress();
	}

	$('date').value = today();
	$('date').max = today();
	loadDate();
	showSync();
	sync();
	addEventListener('online', sync);
	addEventListener('pagehide', () => { if (touched) { clearTimeout(draftTimer); saveDraft(); } });
	document.addEventListener('visibilitychange', () => {
		if (document.hidden) { if (touched) { clearTimeout(draftTimer); saveDraft(); } return; }
		if ($('date').max !== today()) $('date').max = today();
		if (Date.now() - D.lastSync > 60000) sync();
	});
})();
		</script>
