		<script>
// ═════════════════════════════════════════════
// Weights as data: Sheet rows, averages, trends and goals. Nothing here touches the page.
// ═════════════════════════════════════════════
const B = (function () {
	const KG_PER_LB = 0.45359237, CM_PER_IN = 2.54;
	const ENTRIES = 'Body weight', PROFILE = 'Weight settings';
	const COLUMNS = [
		['Entry ID', '@'], ['Date', 'yyyy-mm-dd'], ['Weight', 'General'], ['Unit', '@'], ['Weight (kg)', 'General'], ['BMI', 'General'],
		['Body fat (%)', 'General'], ['Waist', 'General'], ['Waist unit', '@'], ['Notes', '@'], ['Logged', '@'],
	];
	const PROFILE_COLUMNS = [['Setting', '@'], ['Value', '@']];
	const PROFILE_NAMES = { height: 'Height (cm)', goal: 'Goal weight (kg)', goalDate: 'Goal date', goalSince: 'Goal set on', unit: 'Weight unit', heightUnit: 'Height shown in' };

	const num = v => {
		const s = String(v === null || v === undefined ? '' : v).trim().replace(',', '.');
		if (s === '') return '';
		const n = Number(s);
		return Number.isFinite(n) ? n : '';
	};
	const round = (n, places = 1) => Math.round(n * 10 ** places) / 10 ** places;
	const fmt = (n, places = 1) => n === '' || n === null || n === undefined ? '' : String(round(n, places));
	const toKg = (w, unit) => unit === 'lb' ? w * KG_PER_LB : w;
	const fromKg = (kg, unit) => unit === 'lb' ? kg / KG_PER_LB : kg;
	const bmi = (kg, cm) => kg && cm ? kg / (cm / 100) ** 2 : '';
	const day = d => new Date(d + 'T12:00').getTime() / 86400000;
	const addDays = (d, n) => new Date((day(d) + n) * 86400000).toISOString().slice(0, 10);

	// ── To and from the Sheet ────────────────────

	function row(e, height) {
		const kg = toKg(e.weight, e.unit);
		return [e.id, e.date, e.weight, e.unit, round(kg, 2), height ? round(bmi(kg, height), 1) : '', e.fat, e.waist, e.waist === '' ? '' : e.waistUnit, e.notes, e.logged];
	}

	function fromTable(table) {
		const entries = {};
		if (!table || !table.rows) return entries;
		const at = {};
		table.headers.forEach((name, i) => { at[name] = i; });
		const get = (r, name) => at[name] === undefined ? '' : r[at[name]];
		for (const r of table.rows) {
			const id = String(get(r, 'Entry ID')).trim(), weight = num(get(r, 'Weight'));
			if (!id || weight === '') continue;
			entries[id] = {
				id, date: String(get(r, 'Date')).slice(0, 10), weight, unit: get(r, 'Unit') === 'lb' ? 'lb' : 'kg',
				fat: num(get(r, 'Body fat (%)')), waist: num(get(r, 'Waist')), waistUnit: get(r, 'Waist unit') === 'in' ? 'in' : 'cm',
				notes: String(get(r, 'Notes')), logged: String(get(r, 'Logged')),
			};
		}
		return entries;
	}

	function profileRows(p) {
		return Object.keys(PROFILE_NAMES).map(k => [PROFILE_NAMES[k], p[k] === undefined ? '' : String(p[k])]);
	}
	function profileFrom(table) {
		const p = {};
		if (!table || !table.rows) return null;
		for (const [name, value] of table.rows) {
			const k = Object.keys(PROFILE_NAMES).find(x => PROFILE_NAMES[x] === name);
			if (k === 'unit') { if (value === 'kg' || value === 'lb') p.unit = value; }
			else if (k === 'heightUnit') { if (value === 'cm' || value === 'ft') p.heightUnit = value; }
			else if (k) p[k] = k === 'goalDate' || k === 'goalSince' ? String(value).slice(0, 10) : num(value);
		}
		return Object.keys(p).length ? p : null;
	}

	// ── Working things out ───────────────────────

	// Oldest first, with weights in kg
	const series = entries => Object.values(entries).map(e => ({ ...e, kg: toKg(e.weight, e.unit) })).sort((a, b) => a.date.localeCompare(b.date) || a.logged.localeCompare(b.logged));

	// The average of each day and the six before it, which evens out daily ups and downs
	function averages(list) {
		return list.map((e, i) => {
			let sum = 0, n = 0;
			for (let j = i; j >= 0 && day(e.date) - day(list[j].date) < 7; j--) { sum += list[j].kg; n++; }
			return { date: e.date, kg: sum / n };
		});
	}

	// kg per week, from a straight line through the last four weeks (null if there isn't enough)
	function trend(list) {
		if (!list.length) return null;
		const end = day(list[list.length - 1].date), recent = list.filter(e => end - day(e.date) <= 28);
		if (recent.length < 3 || end - day(recent[0].date) < 7) return null;
		const xs = recent.map(e => day(e.date)), ys = recent.map(e => e.kg);
		const mx = xs.reduce((a, b) => a + b) / xs.length, my = ys.reduce((a, b) => a + b) / ys.length;
		const slope = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0) / xs.reduce((s, x) => s + (x - mx) ** 2, 0);
		return slope * 7;
	}

	function goalStats(list, p, today) {
		if (!p || !p.goal || !list.length) return null;
		const avg = averages(list), now = avg[avg.length - 1].kg;
		const since = p.goalSince || list[0].date;
		// Where you started: your 7-day average when you set the goal
		const before = avg.filter(a => a.date <= since), start = (before.length ? before[before.length - 1] : avg[0]).kg;
		const left = p.goal - now, total = p.goal - start;
		const done = total === 0 ? 1 : Math.max(0, Math.min(1, (now - start) / total));
		const reached = Math.abs(left) < 0.05 || (total < 0 ? now <= p.goal : total > 0 ? now >= p.goal : false);
		const perWeek = trend(list);
		let eta = null;
		if (!reached && perWeek && Math.sign(perWeek) === Math.sign(left) && Math.abs(perWeek) > 0.01) eta = addDays(today, Math.round(left / perWeek * 7));
		let needed = null;
		if (!reached && p.goalDate && p.goalDate > today) needed = left / ((day(p.goalDate) - day(today)) / 7);
		return { now, start, left, done, reached, perWeek, eta, needed };
	}

	// ── Chart ────────────────────────────────────
	// Dots for each weigh-in, a line for the 7-day average and a dashed line for the goal

	function chart(points, line, goal, width, unit) {
		const height = 240, left = 46, right = 12, top = 12, bottom = 28;
		const all = points.map(p => p.v).concat(line.map(p => p.v), goal === '' ? [] : [goal]);
		let lo = Math.min(...all), hi = Math.max(...all);
		if (hi - lo < 1) { lo -= 0.5; hi += 0.5; }
		const pad = (hi - lo) * 0.08;
		lo -= pad; hi += pad;
		const t0 = day(points[0].date), t1 = day(points[points.length - 1].date);
		const x = d => t1 === t0 ? (left + width - right) / 2 : left + (day(d) - t0) / (t1 - t0) * (width - left - right);
		const y = v => top + (hi - v) / (hi - lo) * (height - top - bottom);
		const short = d => new Date(d + 'T12:00').toLocaleDateString('en-CA', { month: 'short', day: 'numeric' });
		const grid = [hi - pad, (hi + lo) / 2, lo + pad].map(v => `<line class="grid" x1="${left}" x2="${width - right}" y1="${y(v)}" y2="${y(v)}"/><text x="${left - 8}" y="${y(v) + 4}" text-anchor="end">${fmt(v, hi - lo < 10 ? 1 : 0)}</text>`).join('');
		const goalLine = goal === '' ? '' : `<line class="goal" x1="${left}" x2="${width - right}" y1="${y(goal)}" y2="${y(goal)}"/><text class="goal-label" x="${width - right}" y="${y(goal) - 6}" text-anchor="end">Goal ${fmt(goal)}</text>`;
		const dots = points.map(p => `<circle cx="${x(p.date)}" cy="${y(p.v)}" r="${points.length > 60 ? 2 : 3.5}"><title>${short(p.date)}: ${fmt(p.v)} ${unit}</title></circle>`).join('');
		const avg = line.length > 1 ? `<polyline class="line" points="${line.map(p => `${x(p.date)},${y(p.v)}`).join(' ')}"/>` : '';
		const dates = `<text x="${left}" y="${height - 6}">${short(points[0].date)}</text>` + (points.length > 1 ? `<text x="${width - right}" y="${height - 6}" text-anchor="end">${short(points[points.length - 1].date)}</text>` : '');
		return `<svg width="${width}" height="${height}" role="img" aria-label="Weight chart">${grid}${goalLine}${dots}${avg}${dates}</svg>`;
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

	function toDate(v) {
		const m = String(v).trim().match(/^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:$|[T\s])/);
		if (!m) return '';
		const d = `${m[1]}-${m[2].padStart(2, '0')}-${m[3].padStart(2, '0')}`;
		return new Date(d + 'T12:00').toISOString().slice(0, 10) === d ? d : '';  // a real day, not Feb 30
	}

	const NAMES = {
		date: ['date', 'day'],
		kg: ['weight (kg)', 'kg'],
		lb: ['weight (lb)', 'weight (lbs)', 'lb', 'lbs'],
		weight: ['weight', 'body weight', 'mass'],
		unit: ['unit', 'units', 'weight unit'],
		fat: ['body fat (%)', 'body fat %', 'body fat', 'fat (%)', 'fat %', 'fat'],
		waist: ['waist', 'waist (cm)', 'waist (in)'],
		waistUnit: ['waist unit'],
		notes: ['notes', 'note', 'comment', 'comments'],
	};
	const unitOf = s => /^(lb|lbs|pound|pounds)$/i.test(s) ? 'lb' : /^(kg|kgs|kilo|kilos|kilograms?)$/i.test(s) ? 'kg' : '';

	// What's in a file, ready to import, with what had to be skipped or left off
	function readCSV(text, today, defaultUnit) {
		const rows = parseCSV(text);
		if (!rows.length) return { error: 'That file is empty.' };
		const head = rows[0].map(h => h.trim().toLowerCase()), at = {};
		for (const k in NAMES) {  // the first name in each list wins
			const name = NAMES[k].find(n => head.includes(n));
			at[k] = name ? head.indexOf(name) : -1;
		}
		if (at.date < 0 || (at.weight < 0 && at.kg < 0 && at.lb < 0)) return { error: 'The first row needs column names, with at least Date and Weight. The Guide shows how.' };
		const got = {}, notes = { noDate: 0, future: 0, noWeight: 0, fat: 0, repeats: 0 };
		for (const r of rows.slice(1)) {
			const cell = k => at[k] < 0 ? '' : (r[at[k]] || '').trim();
			const date = toDate(cell('date'));
			if (!date) { notes.noDate++; continue; }
			if (date > today) { notes.future++; continue; }
			// Weight: "84.2", "185 lb", or from a kg or lb column
			let weight = '', u = '';
			const m = cell('weight').match(/^([\d.,]+)\s*([a-z]*)\.?$/i);
			if (m && num(m[1]) !== '') { weight = num(m[1]); u = unitOf(m[2]) || unitOf(cell('unit')) || (head[at.weight] && /\(lbs?\)/.test(head[at.weight]) ? 'lb' : '') || defaultUnit; }
			else if (num(cell('kg')) !== '') { weight = num(cell('kg')); u = 'kg'; }
			else if (num(cell('lb')) !== '') { weight = num(cell('lb')); u = 'lb'; }
			const kg = weight === '' ? 0 : toKg(weight, u);
			if (!(kg >= 20 && kg <= 400)) { notes.noWeight++; continue; }
			let fat = num(cell('fat').replace('%', ''));
			if (fat !== '' && !(fat > 2 && fat < 75)) { fat = ''; notes.fat++; }
			const waist = num(cell('waist'));
			const wu = /^(in|inch|inches)$/i.test(cell('waistUnit')) || /\(in\)/.test(head[at.waist] || '') ? 'in'
				: /^cm$/i.test(cell('waistUnit')) || /\(cm\)/.test(head[at.waist] || '') ? 'cm' : waist !== '' && waist < 70 ? 'in' : 'cm';
			if (got[date]) notes.repeats++;
			got[date] = { date, weight: round(weight, 2), unit: u, fat, waist: waist > 0 ? waist : '', waistUnit: wu, notes: cell('notes') };
		}
		return { entries: Object.values(got).sort((a, b) => a.date.localeCompare(b.date)), notes };
	}

	// ── Apple Health and Google Health exports ────

	// Apple Health: one <Record ...> per line of export.xml. Weight, body fat and waist, one weigh-in a day.
	const APPLE = { HKQuantityTypeIdentifierBodyMass: 'weight', HKQuantityTypeIdentifierBodyFatPercentage: 'fat', HKQuantityTypeIdentifierWaistCircumference: 'waist' };
	function appleCollector(today) {
		const days = {};  // date → { weight, unit, fat, waist, waistUnit, at }
		let fatOnly = 0;
		return {
			line(line) {
				if (line.indexOf('<Record ') < 0 || line.indexOf('HKQuantityTypeIdentifier') < 0) return;
				const type = (line.match(/ type="([^"]+)"/) || [])[1], kind = APPLE[type];
				if (!kind) return;
				const a = {};
				for (const m of line.matchAll(/ (unit|value|startDate)="([^"]*)"/g)) a[m[1]] = m[2];
				const date = (a.startDate || '').slice(0, 10), v = num(a.value);
				if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || date > today || v === '') return;
				const d = days[date] || (days[date] = {});
				const at = a.startDate;
				if (kind === 'weight') {
					const u = a.unit === 'lb' ? 'lb' : a.unit === 'kg' ? 'kg' : a.unit === 'g' ? 'g' : '';
					if (!u || (d.at && d.at > at)) return;  // the latest reading of the day wins
					d.weight = u === 'g' ? v / 1000 : v; d.unit = u === 'g' ? 'kg' : u; d.at = at;
				} else if (kind === 'fat') d.fat = v <= 1 ? round(v * 100, 1) : round(v, 1);  // Apple stores 24% as 0.24
				else if (kind === 'waist') {
					const u = a.unit === 'in' ? 'in' : a.unit === 'cm' ? 'cm' : a.unit === 'm' ? 'm' : '';
					if (u) { d.waist = u === 'm' ? round(v * 100, 1) : round(v, 1); d.waistUnit = u === 'in' ? 'in' : 'cm'; }
				}
			},
			done() {
				const entries = [];
				for (const date of Object.keys(days).sort()) {
					const d = days[date];
					if (d.weight === undefined) { fatOnly++; continue; }
					const kg = toKg(d.weight, d.unit);
					if (!(kg >= 20 && kg <= 400)) continue;
					entries.push({ date, weight: round(d.weight, 2), unit: d.unit, fat: d.fat > 2 && d.fat < 75 ? d.fat : '', waist: d.waist || '', waistUnit: d.waistUnit || 'cm', notes: '' });
				}
				return { entries, notes: { noDate: 0, future: 0, noWeight: 0, fat: 0, repeats: 0, measureOnly: fatOnly } };
			},
		};
	}

	// Google Health (and Fitbit) Takeout: JSON files of weigh-ins. Old Fitbit files give the weight
	// without a unit, so BMI and your height decide between kg and lb when they can.
	function googleCollector(today, defaultUnit, heightCm) {
		const days = {};
		let guessed = 0, votesKg = 0, votesLb = 0;
		const toIso = s => {
			s = String(s || '').trim();
			let m = s.match(/^(\d{4})-(\d{2})-(\d{2})/);
			if (m) return `${m[1]}-${m[2]}-${m[3]}`;
			m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})/);  // Fitbit's MM/DD/YY
			if (m) return `${m[3].length === 2 ? '20' + m[3] : m[3]}-${m[1].padStart(2, '0')}-${m[2].padStart(2, '0')}`;
			return '';
		};
		return {
			json(text) {
				let data;
				try { data = JSON.parse(text); } catch (e) { return; }
				const list = Array.isArray(data) ? data : Object.values(data || {}).find(Array.isArray) || [];
				for (const x of list) {
					if (!x || typeof x !== 'object') continue;
					const date = toIso(x.date || x.dateTime || x.startTime || x.timestamp || x.sampleTime);
					if (!date || date > today) continue;
					let w = '', u = '';
					if (num(x.weightGrams) !== '') { w = num(x.weightGrams) / 1000; u = 'kg'; }
					else if (num(x.weightKg ?? x.weightKilograms) !== '') { w = num(x.weightKg ?? x.weightKilograms); u = 'kg'; }
					else if (num(x.weight) !== '') {
						w = num(x.weight);
						const bmiNow = num(x.bmi);
						if (bmiNow && heightCm) {  // which unit gives the BMI the file recorded?
							const asKg = bmi(w, heightCm), asLb = bmi(toKg(w, 'lb'), heightCm);
							Math.abs(asKg - bmiNow) < Math.abs(asLb - bmiNow) ? votesKg++ : votesLb++;
						}
						guessed++;
					} else continue;
					const time = String(x.time || '');
					const prev = days[date];
					if (prev && prev.time > time) continue;  // the latest of the day wins
					const fat = num(x.fat ?? x.bodyFatPercentage ?? x.percentage);
					days[date] = { date, weight: w, unit: u, time, fat: fat > 2 && fat < 75 ? round(fat, 1) : '' };
				}
			},
			done() {
				const fileUnit = votesKg || votesLb ? (votesKg >= votesLb ? 'kg' : 'lb') : defaultUnit;
				const entries = Object.keys(days).sort().map(date => {
					const d = days[date], u = d.unit || fileUnit;
					return { date, weight: round(d.weight, 2), unit: u, fat: d.fat, waist: '', waistUnit: 'cm', notes: '' };
				}).filter(e => { const kg = toKg(e.weight, e.unit); return kg >= 20 && kg <= 400; });
				return { entries, notes: { noDate: 0, future: 0, noWeight: 0, fat: 0, repeats: 0 }, unitNote: guessed ? (votesKg || votesLb ? `Weights read as ${fileUnit}, going by the BMI in the file.` : `The file doesn't say kg or lb, so weights are read as ${fileUnit}, your unit in Settings. If that's wrong, switch units in Settings and import again.`) : '' };
			},
		};
	}

	return { appleCollector, googleCollector, readCSV, ENTRIES, PROFILE, COLUMNS, PROFILE_COLUMNS, CM_PER_IN, num, round, fmt, toKg, fromKg, bmi, day, addDays, row, fromTable, profileRows, profileFrom, series, averages, trend, goalStats, chart };
})();
		</script>

		<script>
(function () {
	const $ = id => document.getElementById(id);
	const STORE = 'weight-tracker', SHEET = 'weight-sheet';  // its own Sheet, apart from the workout tracker's
	const today = () => new Date().toLocaleDateString('en-CA');
	const niceDate = (d, long) => new Date(d + 'T12:00').toLocaleDateString('en-CA', { weekday: long ? 'short' : undefined, month: 'short', day: 'numeric', year: d.slice(0, 4) === today().slice(0, 4) ? undefined : 'numeric' });
	const uuid = () => crypto.randomUUID ? crypto.randomUUID() : [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('');
	const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
	const fit = box => { box.style.height = 'auto'; box.style.height = box.scrollHeight + 4 + 'px'; };

	// ── What's kept on this device ───────────────

	let D;
	try { D = JSON.parse(localStorage.getItem(STORE)); } catch (e) {}
	D = Object.assign({ entries: {}, profile: {}, queue: [], lastSync: 0 }, D || {});
	D.settings = Object.assign({ unit: 'kg', heightUnit: 'cm' }, D.settings || {});
	let C = { url: '', key: '' };
	try {
		// Both trackers used to share one connection: carry it over once, so nothing stops syncing
		if (!localStorage.getItem(SHEET) && localStorage.getItem('tools-sheet')) {
			localStorage.setItem(SHEET, localStorage.getItem('tools-sheet'));
			localStorage.removeItem('tools-sheet');
		}
		C = Object.assign(C, JSON.parse(localStorage.getItem(SHEET)));
	} catch (e) {}
	const keep = () => { try { localStorage.setItem(STORE, JSON.stringify(D)); } catch (e) { say('This device is out of room, so this wasn\u2019t saved.'); } };
	const share = () => { try { localStorage.setItem(SHEET, JSON.stringify(C)); } catch (e) {} };
	function queue(op, later) {
		D.queue = D.queue.filter(o => !(o.type === 'profile' && op.type === 'profile') && !(o.id && o.id === op.id));
		D.queue.push(op);
		if (!later) keep();
	}

	const unit = () => D.settings.unit;
	const shown = kg => B.fromKg(kg, unit());
	const height = () => D.profile.height || '';

	// ── Syncing with the Sheet ───────────────────

	let syncing = false, again = false, problem = '';
	const connected = () => !!(C.url && C.key);
	function toSheet(op) {
		const cols = c => c.map(x => x[0]), formats = c => c.map(x => x[1]);
		if (op.type === 'save') return D.entries[op.id] && { action: 'save', table: B.ENTRIES, headers: cols(B.COLUMNS), formats: formats(B.COLUMNS), rows: [B.row(D.entries[op.id], height())] };
		if (op.type === 'delete') return { action: 'delete', table: B.ENTRIES, id: 'Entry ID', ids: [op.id] };
		if (op.type === 'profile') return { action: 'replace', table: B.PROFILE, headers: cols(B.PROFILE_COLUMNS), formats: formats(B.PROFILE_COLUMNS), rows: B.profileRows(Object.assign({}, D.profile, { unit: D.settings.unit, heightUnit: D.settings.heightUnit })) };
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
			const answer = await reach(C.url, { method: 'POST', body: JSON.stringify({ key: C.key, ops: batch.concat(ops.filter(o => o.action !== 'save')), pull: [B.ENTRIES, B.PROFILE] }) }).then(r => r.json());
			if (!answer.ok) throw new Error(answer.error === 'key' ? 'key' : 'sheet: ' + answer.error);
			D.queue = D.queue.filter(op => !sent.includes(op));
			const fresh = B.fromTable(answer.tables[B.ENTRIES]);
			for (const op of D.queue) {
				if (op.type === 'save' && D.entries[op.id]) fresh[op.id] = D.entries[op.id];
				if (op.type === 'delete') delete fresh[op.id];
			}
			D.entries = fresh;
			const profile = B.profileFrom(answer.tables[B.PROFILE]);
			if (profile && !D.queue.some(op => op.type === 'profile')) {
				const { unit: u, heightUnit: hu, ...rest } = profile;
				D.profile = rest;
				if (hu) D.settings.heightUnit = hu;
				if (u && u !== unit()) {  // another device switched units: convert what's in the box
					if (value !== '') value = B.round(B.fromKg(B.toKg(value, unit()), u), 1);
					D.settings.unit = u;
					$('weight').value = B.fmt(value);
					$('weight-unit').textContent = u;
				}
				if (!u || !hu) { queue({ type: 'profile' }); again = true; }  // a Sheet from before these synced
			} else if (!profile) { queue({ type: 'profile' }); again = true; }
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
	document.querySelectorAll('[name=view]').forEach(r => r.addEventListener('change', showView));

	// ── Log ──────────────────────────────────────
	// One weigh-in a day: picking a day you've logged opens it to change.

	let editing = null, value = '', touched = false;  // touched: you've changed something since it loaded
	const step = () => unit() === 'lb' ? 0.2 : 0.1;
	const latest = except => B.series(D.entries).filter(e => e.id !== except).pop();
	const onDate = d => Object.values(D.entries).find(e => e.date === d);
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

	function loadDate() {
		const d = $('date').value || today(), e = onDate(d);
		editing = e ? e.id : null;
		touched = false;
		const from = e || latest();
		value = from ? B.round(e && e.unit === unit() ? e.weight : shown(B.toKg(from.weight, from.unit)), 1) : '';
		$('weight').value = B.fmt(value);
		$('fat').value = e ? B.fmt(e.fat) : '';
		$('waist').value = e ? B.fmt(e.waist) : '';
		if (e && e.waist !== '') document.querySelector(`[name=waist-unit][value=${e.waistUnit}]`).checked = true;
		$('notes').value = e ? e.notes : '';
		$('more').open = !!(e && (e.fat !== '' || e.waist !== ''));
		requestAnimationFrame(() => fit($('notes')));
		$('editing').hidden = !e;
		if (e) $('editing-text').textContent = `You weighed in on ${niceDate(d, true)}. Saving changes it.`;
		$('save').textContent = e ? 'Save changes' : 'Save';
		$('delete').hidden = !e;
		$('weight-unit').textContent = unit();
		live();
	}

	// BMI and change, as you type
	function live() {
		const kg = value === '' ? '' : B.toKg(value, unit()), prev = latest(editing);
		const bits = [];
		if (kg !== '' && height()) bits.push(`BMI ${B.fmt(B.bmi(kg, height()))}`);
		if (kg !== '' && !height()) bits.push('Add your height in Settings to see your BMI.');
		if (kg !== '' && prev && prev.date <= ($('date').value || today())) {
			const change = B.round(shown(kg) - shown(B.toKg(prev.weight, prev.unit)), 1);
			bits.push(change === 0 ? `Same as ${niceDate(prev.date)}` : `${change > 0 ? '+' : '−'}${B.fmt(Math.abs(change))} ${unit()} since ${niceDate(prev.date)}`);
		}
		$('live').textContent = bits.join(' · ');
		renderGoalNote();
	}

	const bump = sign => {
		const now = B.num($('weight').value);
		value = now === '' ? (latest() ? B.round(shown(B.toKg(latest().weight, latest().unit)), 1) : (unit() === 'lb' ? 170 : 75)) : Math.max(0, B.round(now + sign * step(), 2));
		$('weight').value = B.fmt(value);
		touched = true;
		live();
	};
	$('minus').addEventListener('click', () => bump(-1));
	$('plus').addEventListener('click', () => bump(1));
	$('weight').addEventListener('input', () => { value = B.num($('weight').value); touched = true; live(); });
	for (const id of ['fat', 'waist', 'notes']) $(id).addEventListener('input', () => { touched = true; });
	$('weight').addEventListener('focus', () => $('weight').select());
	$('date').addEventListener('change', () => { say(''); loadDate(); });
	$('notes').addEventListener('input', () => fit($('notes')));
	document.querySelectorAll('[name=unit]').forEach(r => r.addEventListener('change', () => {
		// Switching units converts what's in the box
		if (value !== '') value = B.round(B.fromKg(B.toKg(value, unit()), r.value), 1);
		// and the goal box in Settings
		const g = B.num($('goal').value);
		if (g !== '') $('goal').value = B.fmt(B.round(B.fromKg(B.toKg(g, unit()), r.value), 1));
		D.settings.unit = r.value;
		queue({ type: 'profile' });
		sync();
		$('weight').value = B.fmt(value);
		$('weight-unit').textContent = $('goal-unit').textContent = unit();
		renderAll();
	}));

	$('save').addEventListener('click', () => {
		if (value === '' || value <= 0) return say('Fill in your weight first.');
		const old = editing && D.entries[editing];
		const entry = {
			id: editing || uuid(), date: $('date').value || today(), weight: value, unit: unit(),
			fat: B.num($('fat').value), waist: B.num($('waist').value), waistUnit: document.querySelector('[name=waist-unit]:checked').value,
			notes: $('notes').value.trim(), logged: old ? old.logged : new Date().toISOString(),
		};
		const same = (a, b) => ['date', 'weight', 'unit', 'fat', 'waist', 'waistUnit', 'notes'].every(k => String(a[k] ?? '') === String(b[k] ?? ''));
		if (old && same(old, entry)) { loadDate(); return; }  // nothing changed
		D.entries[entry.id] = entry;
		queue({ type: 'save', id: entry.id });
		say(old ? 'Changes saved.' : `Saved ${B.fmt(value)} ${unit()}.`);
		loadDate();
		sync();
	});
	$('delete').addEventListener('click', () => {
		const e = D.entries[editing];
		if (!e) return;
		delete D.entries[e.id];
		queue({ type: 'delete', id: e.id });
		loadDate();
		renderAll();
		sync();
		say(`Deleted your weigh-in from ${niceDate(e.date, true)}.`, () => {
			D.entries[e.id] = e;
			queue({ type: 'save', id: e.id });
			loadDate();
			renderAll();
			sync();
			say('It\u2019s back.');
		});
	});

	function renderGoalNote() {
		const g = B.goalStats(B.series(D.entries), D.profile, today());
		$('goal-note').hidden = !g;
		if (!g) return;
		$('goal-note').textContent = g.reached ? `You've reached your goal of ${B.fmt(shown(D.profile.goal))} ${unit()}.` : `${B.fmt(Math.abs(shown(g.now) - shown(D.profile.goal)))} ${unit()} to your goal of ${B.fmt(shown(D.profile.goal))} ${unit()}, going by your 7-day average.`;
	}

	// ── History ──────────────────────────────────

	let count = 20;
	function renderHistory() {
		const list = B.series(D.entries);
		const rows = list.map((e, i) => ({ e, prev: list[i - 1] })).reverse();
		$('history').replaceChildren(...(rows.length ? rows.slice(0, count).map(({ e, prev }) => {
			const kg = B.toKg(e.weight, e.unit), change = prev ? B.round(shown(kg) - shown(prev.kg), 1) : null;
			const details = [height() && `BMI ${B.fmt(B.bmi(kg, height()))}`, e.fat !== '' && `${B.fmt(e.fat)}% body fat`, e.waist !== '' && `${B.fmt(e.waist)} ${e.waistUnit} waist`].filter(Boolean).join(' · ');
			const button = el('button', { type: 'button', className: 'icon-btn', innerHTML: '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="M13.5 6.5l4 4"/></svg>' });
			button.setAttribute('aria-label', `Edit ${niceDate(e.date)}`);
			button.addEventListener('click', () => {
				document.querySelector('[name=view][value=log]').checked = true;
				showView();
				$('date').value = e.date;
				say('');
				loadDate();
				scrollTo({ top: 0, behavior: 'smooth' });
			});
			return el('div', { className: 'entry' },
				el('div', {},
					el('span', { className: 'muted', textContent: niceDate(e.date, true) }),
					el('b', { textContent: `${B.fmt(shown(kg))} ${unit()}` }, ...(change === null ? [] : [el('span', { className: 'change muted', textContent: change === 0 ? ' no change' : ` ${change > 0 ? '+' : '−'}${B.fmt(Math.abs(change))}` })])),
					...(details ? [el('span', { className: 'muted', textContent: details })] : []),
					...(e.notes ? [el('span', { className: 'muted', textContent: e.notes })] : [])),
				button);
		}) : [el('p', { className: 'muted', textContent: 'Nothing logged yet.' })]));
		$('more-history').hidden = rows.length <= count;
	}
	$('more-history').addEventListener('click', () => { count += 20; renderHistory(); });

	// ── Progress ─────────────────────────────────

	function renderProgress() {
		const all = B.series(D.entries), range = document.querySelector('[name=range]:checked').value;
		if (!all.length) {
			$('chart').replaceChildren(el('p', { className: 'muted', textContent: 'Log a weigh-in to see your progress here.' }));
			$('stats').replaceChildren();
			$('goal-stats').replaceChildren();
			return;
		}
		const end = all[all.length - 1].date, from = range === 'all' ? '' : B.addDays(end, -Number(range));
		const avg = B.averages(all), list = all.filter(e => e.date >= from), line = avg.filter(a => a.date >= from);
		const goal = D.profile.goal ? B.round(shown(D.profile.goal), 1) : '';
		$('chart').innerHTML = B.chart(list.map(e => ({ date: e.date, v: shown(e.kg) })), line.map(a => ({ date: a.date, v: shown(a.kg) })), goal, $('chart').clientWidth || 600, unit());  // only numbers and dates go in

		const u = ` ${unit()}`, signed = v => `${v > 0 ? '+' : v < 0 ? '−' : ''}${B.fmt(Math.abs(v))}${u}`;
		const last = list[list.length - 1], per = B.trend(all);
		const stat = (t, v, s) => el('div', {}, el('dt', { textContent: t }), el('dd', { textContent: v }), el('span', { className: 'muted', textContent: s }));
		$('stats').replaceChildren(
			stat('Latest', B.fmt(shown(last.kg)) + u, niceDate(last.date)),
			stat('7-day average', B.fmt(shown(line[line.length - 1].kg)) + u, height() ? `BMI ${B.fmt(B.bmi(line[line.length - 1].kg, height()))}` : 'Add your height for BMI'),
			stat('Change', signed(B.round(shown(last.kg) - shown(list[0].kg), 1)), list.length > 1 ? `since ${niceDate(list[0].date)}` : 'Only one weigh-in'),
			stat('Weekly trend', per === null ? 'Not enough yet' : `${signed(B.round(shown(per), 2))}`, per === null ? 'Needs a week or more of weigh-ins' : 'per week, last 4 weeks'),
			stat('Lowest', B.fmt(shown(Math.min(...list.map(e => e.kg)))) + u, niceDate(list.reduce((a, b) => b.kg < a.kg ? b : a).date)),
			stat('Highest', B.fmt(shown(Math.max(...list.map(e => e.kg)))) + u, niceDate(list.reduce((a, b) => b.kg > a.kg ? b : a).date)),
		);

		const g = B.goalStats(all, D.profile, today());
		if (!g) {
			$('goal-stats').replaceChildren(el('p', { className: 'muted', textContent: 'Set a goal weight in Settings to see how you\u2019re doing.' }));
			return;
		}
		const deadline = D.profile.goalDate ? ` by ${niceDate(D.profile.goalDate)}` : '';
		$('goal-stats').replaceChildren(
			el('p', { className: 'goal-head' }, el('b', { textContent: `Goal: ${B.fmt(shown(D.profile.goal))}${u}${deadline}` })),
			el('div', { className: 'meter' }, el('span', { style: `width: ${Math.round(g.done * 100)}%` })),
			el('dl', { className: 'stats' },
				stat('To go', g.reached ? 'Reached' : B.fmt(Math.abs(shown(g.now) - shown(D.profile.goal))) + u, 'from your 7-day average'),
				stat('Done', `${Math.round(g.done * 100)}%`, `of the way from ${B.fmt(shown(g.start))}${u}`),
				stat('At this rate', g.reached ? 'You\u2019re there' : g.eta ? niceDate(g.eta) : 'No date yet', g.reached ? '' : g.eta ? 'when you\u2019d reach it' : 'trend isn\u2019t heading there'),
				...(g.needed === null ? [] : [stat('Needed', `${signed(B.round(shown(g.needed), 2))}`, `per week to make ${niceDate(D.profile.goalDate)}`)]),
			));
	}
	document.querySelectorAll('[name=range]').forEach(r => r.addEventListener('change', renderProgress));

	// Beside the form on a computer: the last month at a glance
	function renderLately() {
		const all = B.series(D.entries);
		$('lately').hidden = !all.length;
		if (!all.length) return;
		const end = all[all.length - 1].date, from = B.addDays(end, -30);
		const avg = B.averages(all), list = all.filter(e => e.date >= from), line = avg.filter(a => a.date >= from);
		const goal = D.profile.goal ? B.round(shown(D.profile.goal), 1) : '';
		$('side-chart').innerHTML = B.chart(list.map(e => ({ date: e.date, v: shown(e.kg) })), line.map(a => ({ date: a.date, v: shown(a.kg) })), goal, $('side-chart').clientWidth || 320, unit());  // only numbers and dates go in
		const u = ` ${unit()}`, signed = v => `${v > 0 ? '+' : v < 0 ? '−' : ''}${B.fmt(Math.abs(v))}${u}`;
		const last = all[all.length - 1], per = B.trend(all);
		const stat = (t, v, s) => el('div', {}, el('dt', { textContent: t }), el('dd', { textContent: v }), el('span', { className: 'muted', textContent: s }));
		$('side-stats').replaceChildren(
			stat('Latest', B.fmt(shown(last.kg)) + u, niceDate(last.date)),
			stat('Weekly trend', per === null ? 'Not enough yet' : signed(B.round(shown(per), 2)), per === null ? 'Needs a week or more' : 'per week'),
		);
		const g = B.goalStats(all, D.profile, today());
		$('side-goal').replaceChildren(...(g ? [
			el('p', { className: 'goal-head' }, el('b', { textContent: `Goal: ${B.fmt(shown(D.profile.goal))}${u}` }), el('span', { className: 'muted', textContent: g.reached ? ' · reached' : ` · ${B.fmt(Math.abs(shown(g.now) - shown(D.profile.goal)))}${u} to go` })),
			el('div', { className: 'meter' }, el('span', { style: `width: ${Math.round(g.done * 100)}%` })),
		] : []));
	}
	let resized;
	addEventListener('resize', () => { clearTimeout(resized); resized = setTimeout(() => { if (view() === 'progress') renderProgress(); if (view() === 'log') renderLately(); }, 150); });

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

	function showHeight() {
		const cm = height(), imperial = D.settings.heightUnit === 'ft';
		document.querySelector(`[name=height-unit][value=${D.settings.heightUnit}]`).checked = true;
		$('height-cm-box').hidden = imperial;
		$('height-ft-box').hidden = !imperial;
		$('height-cm').value = cm ? B.fmt(cm, 0) : '';
		const inches = cm ? Math.round(cm / B.CM_PER_IN) : '';
		$('height-ft').value = inches === '' ? '' : Math.floor(inches / 12);
		$('height-in').value = inches === '' ? '' : inches % 12;
	}

	$('open-settings').addEventListener('click', () => {
		fillConnection();
		document.querySelector(`[name=unit][value=${unit()}]`).checked = true;
		showHeight();
		fillGoal();
		editingHeight = editingGoal = false;
		showLocks();
		$('goal-status').textContent = $('height-status').textContent = '';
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
		share();
		editingSheet = false;
		showConnection('Connecting…');
		await sync();
		showConnection(problem ? $('sync').textContent : 'Connected. Your weigh-ins are syncing.');
	});
	$('disconnect').addEventListener('click', () => {
		C = { url: '', key: '' };
		share();
		problem = '';
		fillConnection();
		showConnection('Sync is off on this device. Your weigh-ins stay here, and in what was already synced.');
		showSync();
	});

	function setProfile(changes) {
		Object.assign(D.profile, changes);
		queue({ type: 'profile' });
		renderAll();
		sync();
	}
	document.querySelectorAll('[name=height-unit]').forEach(r => r.addEventListener('change', () => { D.settings.heightUnit = r.value; queue({ type: 'profile' }); sync(); showHeight(); }));
	// Height and goal: once saved, locked until you tap Edit (like the Sheet connection)
	let editingHeight = false, editingGoal = false;
	function lock(ids, locked) {
		for (const id of ids) { $(id).readOnly = locked; $(id).classList.toggle('locked', locked); }
	}
	function showLocks() {
		const hasHeight = !!D.profile.height, hasGoal = !!D.profile.goal;
		lock(['height-cm', 'height-ft', 'height-in'], hasHeight && !editingHeight);
		$('save-height').disabled = hasHeight && !editingHeight;
		$('edit-height').disabled = !hasHeight;
		$('edit-height').textContent = editingHeight ? 'Cancel' : 'Edit';
		lock(['goal', 'goal-date'], hasGoal && !editingGoal);
		$('save-goal').disabled = hasGoal && !editingGoal;
		$('edit-goal').disabled = !hasGoal;
		$('edit-goal').textContent = editingGoal ? 'Cancel' : 'Edit';
		$('clear-goal').hidden = !(hasGoal && editingGoal);
	}
	function fillGoal() {
		$('goal').value = D.profile.goal ? B.fmt(shown(D.profile.goal)) : '';
		$('goal-unit').textContent = unit();
		$('goal-date').value = D.profile.goalDate || '';
	}
	// Saving shouldn't depend on drawing: if anything goes wrong redrawing, the save still counts
	function saveProfile(changes) {
		try { setProfile(changes); } catch (e) { console.error(e); queue({ type: 'profile' }); sync(); }
	}

	$('save-height').addEventListener('click', () => {
		let cm;
		if (D.settings.heightUnit === 'ft') {
			const ft = B.num($('height-ft').value) || 0, inch = B.num($('height-in').value) || 0;
			cm = B.round((ft * 12 + inch) * B.CM_PER_IN, 1);
		} else cm = B.num($('height-cm').value);
		if (!(cm > 50 && cm < 260)) { $('height-status').textContent = 'That height doesn\u2019t look right. Check it and try again.'; return; }
		editingHeight = false;
		saveProfile({ height: cm });
		showHeight();
		showLocks();
		$('height-status').textContent = 'Height saved.';
	});
	$('edit-height').addEventListener('click', () => {
		editingHeight = !editingHeight;
		if (!editingHeight) showHeight();  // Cancel puts back what was saved
		showLocks();
		$('height-status').textContent = '';
		if (editingHeight) $(D.settings.heightUnit === 'ft' ? 'height-ft' : 'height-cm').focus();
	});
	$('save-goal').addEventListener('click', () => {
		const v = B.num($('goal').value), d = $('goal-date').value;
		if (!(v > 0)) { $('goal-status').textContent = 'Fill in a goal weight first.'; return; }
		if (d && d <= today()) { $('goal-status').textContent = 'Pick a date in the future, or leave it blank.'; return; }
		const kg = B.round(B.toKg(v, unit()), 2), changed = !D.profile.goal || Math.abs(kg - D.profile.goal) > 0.01;
		editingGoal = false;
		saveProfile({ goal: kg, goalDate: d, goalSince: changed ? today() : D.profile.goalSince || today() });
		showLocks();
		$('goal-status').textContent = 'Goal saved.';
	});
	$('edit-goal').addEventListener('click', () => {
		editingGoal = !editingGoal;
		if (!editingGoal) fillGoal();
		showLocks();
		$('goal-status').textContent = '';
		if (editingGoal) $('goal').focus();
	});
	$('clear-goal').addEventListener('click', () => {
		editingGoal = false;
		saveProfile({ goal: '', goalDate: '', goalSince: '' });
		fillGoal();
		showLocks();
		$('goal-status').textContent = 'Goal cleared.';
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
		const cell = v => /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v);
		const lines = [B.COLUMNS.map(c => c[0])].concat(B.series(D.entries).map(e => B.row(e, height())));
		const link = el('a', { href: URL.createObjectURL(new Blob([lines.map(r => r.map(cell).join(',')).join('\r\n')], { type: 'text/csv' })), download: `weight-${today()}.csv` });
		link.click();
		setTimeout(() => URL.revokeObjectURL(link.href), 60000);
	});

	// ── Importing ────────────────────────────────
	// Pick a CSV in Settings, or drop one anywhere on the page.

	let pending = null;
	let reading = false;
	async function importFile(file) {
		if (!file || reading) return;
		const name = file.name.toLowerCase();
		let got, from = file.name;
		reading = true;
		try {
			if (name.endsWith('.zip')) [got, from] = await fromZip(file);
			else if (name.endsWith('.xml')) { got = await fromApple(file.stream(), file.size); from = 'your Apple Health export'; }
			else if (name.endsWith('.json')) { const g = B.googleCollector(today(), unit(), height()); g.json(await file.text()); got = g.done(); }
			else if (/\.(csv|txt|tsv)$/.test(name) || /csv|text/.test(file.type)) {
				if (file.size > 20e6) throw new Error('That file is too big to import.');
				got = B.readCSV(await file.text(), today(), unit());
			} else throw new Error('That isn\u2019t a file I can import. Try a CSV, or an Apple Health or Google Health export.');
		} catch (e) {
			reading = false;
			return showImport(e.message && !/^(TypeError|RangeError)/.test(e.name) ? e.message : 'Couldn\u2019t read that file.');
		}
		reading = false;
		if (got.error) return showImport(got.error);
		if (!got.entries.length) return showImport('Nothing to import. ' + (skipped(got.notes) || 'No weigh-ins were in that file.'));
		const overlap = got.entries.filter(e => onDate(e.date)).length;
		pending = got;
		const n = got.entries.length, them = n === 1 ? '1 weigh-in' : `${n.toLocaleString('en-CA')} weigh-ins`;
		const span = n > 1 ? `, from ${niceDate(got.entries[0].date)} to ${niceDate(got.entries[n - 1].date)}` : '';
		showImport(`Found ${them} in ${from}${span}.` + (overlap ? ` ${overlap === 1 ? '1 is for a day' : `${overlap.toLocaleString('en-CA')} are for days`} you've already logged.` : ''), [got.unitNote, skipped(got.notes)].filter(Boolean).join(' '), overlap);
	}

	// Apple's export.xml can be over a gigabyte, so it's read a piece at a time, line by line
	async function fromApple(stream, size) {
		const apple = B.appleCollector(today());
		let seen = 0, shown = 0, rest = '';
		const counted = stream.pipeThrough(new TransformStream({ transform(chunk, c) { seen += chunk.byteLength; c.enqueue(chunk); } }));
		const reader = counted.pipeThrough(new TextDecoderStream()).getReader();
		showImport('Reading your Apple Health export…');
		for (;;) {
			const { value, done } = await reader.read();
			if (done) break;
			const lines = (rest + value).split('\n');
			rest = lines.pop();
			for (const line of lines) apple.line(line);
			const pct = Math.floor(seen / size * 100);
			if (pct >= shown + 5) { shown = pct; $('import-text').textContent = `Reading your Apple Health export… ${Math.min(pct, 99)}%`; }
		}
		apple.line(rest);
		return apple.done();
	}

	// A zip, read straight from the file: Apple's export.zip, or a Google Takeout zip
	async function fromZip(file) {
		const entries = await zipList(file);
		const apple = entries.find(e => /(^|\/)export\.xml$/i.test(e.name));
		if (apple) return [await fromApple(await zipStream(file, apple), apple.size || apple.packed), 'your Apple Health export'];
		const jsons = entries.filter(e => /weight[^/]*\.json$/i.test(e.name) || /(body|weight)[^/]*\/[^/]*\.json$/i.test(e.name));
		if (!jsons.length) throw new Error('That zip has no Apple Health or Google Health weigh-ins in it. If Google Takeout split your export into several zips, try the others.');
		showImport('Reading your Google Health export…');
		const g = B.googleCollector(today(), unit(), height());
		for (const e of jsons) g.json(await new Response(await zipStream(file, e)).text());
		return [g.done(), 'your Google Health export'];
	}

	// The zip's table of contents, from the end of the file (with ZIP64 for big exports)
	async function zipList(file) {
		const bytes = async (from, to) => new DataView(await file.slice(from, to).arrayBuffer());
		const tailFrom = Math.max(0, file.size - 65557), tail = await bytes(tailFrom, file.size);
		let at = -1;
		for (let i = tail.byteLength - 22; i >= 0; i--) if (tail.getUint32(i, true) === 0x06054b50) { at = i; break; }
		if (at < 0) throw new Error('That zip file looks damaged.');
		let count = tail.getUint16(at + 10, true), dirSize = tail.getUint32(at + 12, true), dirAt = tail.getUint32(at + 16, true);
		if (dirAt === 0xffffffff || count === 0xffff) {
			const loc = at - 20;
			if (loc >= 0 && tail.getUint32(loc, true) === 0x07064b50) {
				const z = await bytes(Number(tail.getBigUint64(loc + 8, true)), Number(tail.getBigUint64(loc + 8, true)) + 56);
				count = Number(z.getBigUint64(32, true)); dirSize = Number(z.getBigUint64(40, true)); dirAt = Number(z.getBigUint64(48, true));
			}
		}
		const dir = await bytes(dirAt, dirAt + dirSize), out = [], text = new TextDecoder();
		for (let p = 0, i = 0; i < count && p + 46 <= dir.byteLength; i++) {
			if (dir.getUint32(p, true) !== 0x02014b50) break;
			const method = dir.getUint16(p + 10, true), nameLen = dir.getUint16(p + 28, true), extraLen = dir.getUint16(p + 30, true), noteLen = dir.getUint16(p + 32, true);
			let packed = dir.getUint32(p + 20, true), size = dir.getUint32(p + 24, true), local = dir.getUint32(p + 42, true);
			const name = text.decode(new Uint8Array(dir.buffer, dir.byteOffset + p + 46, nameLen));
			for (let x = p + 46 + nameLen; x < p + 46 + nameLen + extraLen; ) {  // ZIP64 sizes, for files over 4 GB
				const id = dir.getUint16(x, true), len = dir.getUint16(x + 2, true);
				if (id === 1) {
					let y = x + 4;
					if (size === 0xffffffff) { size = Number(dir.getBigUint64(y, true)); y += 8; }
					if (packed === 0xffffffff) { packed = Number(dir.getBigUint64(y, true)); y += 8; }
					if (local === 0xffffffff) { local = Number(dir.getBigUint64(y, true)); }
				}
				x += 4 + len;
			}
			out.push({ name, method, packed, size, local });
			p += 46 + nameLen + extraLen + noteLen;
		}
		return out;
	}
	async function zipStream(file, e) {
		const head = new DataView(await file.slice(e.local, e.local + 30).arrayBuffer());
		const start = e.local + 30 + head.getUint16(26, true) + head.getUint16(28, true);
		const raw = file.slice(start, start + e.packed).stream();
		if (e.method === 0) return raw;
		if (e.method !== 8 || !window.DecompressionStream) throw new Error('This browser can\u2019t open that zip. Unzip it first and choose the file inside.');
		return raw.pipeThrough(new DecompressionStream('deflate-raw'));
	}

	function skipped(n) {
		const bits = [];
		if (n.noDate) bits.push(`${n.noDate} without a date I could read`);
		if (n.noWeight) bits.push(`${n.noWeight} without a weight I could read`);
		if (n.future) bits.push(`${n.future} dated in the future`);
		const out = [];
		if (bits.length) out.push(`Skipping ${bits.join(', ')}.`);
		if (n.measureOnly) out.push(`${n.measureOnly} ${n.measureOnly === 1 ? 'day had' : 'days had'} body fat or waist but no weight, so ${n.measureOnly === 1 ? 'it\u2019s' : 'they\u2019re'} left out.`);
		if (n.repeats) out.push(`${n.repeats} ${n.repeats === 1 ? 'day was' : 'days were'} in the file more than once, so the last one is used.`);
		if (n.fat) out.push(`${n.fat} body fat ${n.fat === 1 ? 'figure didn\u2019t' : 'figures didn\u2019t'} look like a percentage, so ${n.fat === 1 ? 'it\u2019s' : 'they\u2019re'} left off.`);
		return out.join(' ');
	}

	// overlap: undefined for a message only, 0 to just import, more to ask what to do with days you've logged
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
			const entry = Object.assign({ id: old ? old.id : uuid(), logged: old ? old.logged : now }, e);
			D.entries[entry.id] = entry;
			queue({ type: 'save', id: entry.id }, true);
			old ? replaced++ : added++;
		}
		pending = null;
		keep();
		const bits = [`Imported ${(added + replaced).toLocaleString('en-CA')} ${added + replaced === 1 ? 'weigh-in' : 'weigh-ins'}.`];
		if (replaced) bits.push(`${replaced.toLocaleString('en-CA')} replaced what you'd logged.`);
		if (kept) bits.push(`Kept what you'd already logged for ${kept.toLocaleString('en-CA')} ${kept === 1 ? 'day' : 'days'}.`);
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
		if (view() === 'log') { if (touched) live(); else loadDate(); renderLately(); }  // never wipe what you're typing
		if (view() === 'history') renderHistory();
		if (view() === 'progress') renderProgress();
	}

	$('date').value = today();
	loadDate();
	renderLately();
	showSync();
	sync();
	addEventListener('online', sync);
	document.addEventListener('visibilitychange', () => { if (!document.hidden && Date.now() - D.lastSync > 60000) sync(); });
})();
		</script>
