// Runs sheet-script.gs against an in-memory spreadsheet that behaves like Google Sheets
const fs = require('fs'), http = require('http'), vm = require('vm');
const sheets = {};
function Sheet(name) {
	const s = { name, cells: [], fmt: {}, frozen: 0 };
	const lastRow = () => { for (let r = s.cells.length; r > 0; r--) if ((s.cells[r - 1] || []).some(v => v !== '' && v !== undefined)) return r; return 0; };
	const lastCol = () => Math.max(0, ...s.cells.map(row => { let c = row.length; while (c && (row[c - 1] === '' || row[c - 1] === undefined)) c--; return c; }));
	const range = (r, c, nr = 1, nc = 1) => ({
		getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => { const v = (s.cells[r - 1 + i] || [])[c - 1 + j]; return v === undefined ? '' : v; })),
		setValues(v) {
			if (v.length !== nr || v.some(row => row.length !== nc)) throw new Error('size mismatch');
			v.forEach((row, i) => row.forEach((x, j) => {
				const rr = r - 1 + i, cc = c - 1 + j, f = s.fmt[cc + 1];
				if (typeof x === 'string' && f !== '@' && /^\d{4}-\d\d-\d\d$/.test(x)) x = new (vm.runInContext('Date', ctx))(x + 'T00:00:00-06:00');  // Sheets reads it as a date
				else if (typeof x === 'string' && f !== '@' && x !== '' && !isNaN(x)) x = Number(x);
				(s.cells[rr] = s.cells[rr] || [])[cc] = x;
			}));
			return this;
		},
		setValue(x) { return this.setValues([[x]]); },
		clearContent() { for (let i = 0; i < nr; i++) for (let j = 0; j < nc; j++) if (s.cells[r - 1 + i]) s.cells[r - 1 + i][c - 1 + j] = ''; return this; },
		setNumberFormat(f) { for (let j = 0; j < nc; j++) s.fmt[c + j] = f; return this; },
		setFontWeight() { return this; },
	});
	return Object.assign(s, { getLastRow: lastRow, getLastColumn: lastCol, getRange: range, getMaxRows: () => 1000, setFrozenRows(n) { s.frozen = n; }, getDataRange: () => range(1, 1, lastRow() || 1, lastCol() || 1) });
}
const props = { KEY: 'test-key-123' }, logs = [];
const ctx = {
	SpreadsheetApp: { getActiveSpreadsheet: () => ({ getSheetByName: n => sheets[n] || null, insertSheet: n => (sheets[n] = Sheet(n)), getSpreadsheetTimeZone: () => 'America/Regina' }) },
	PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] || null, setProperty: (k, v) => { props[k] = v; }, deleteProperty: k => { delete props[k]; } }) },
	LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
	Utilities: { getUuid: () => require('crypto').randomUUID(), formatDate: (d, tz, f) => d.toLocaleDateString('en-CA', { timeZone: tz }) },
	ContentService: { MimeType: { JSON: 'json' }, createTextOutput: t => ({ text: t, setMimeType() { return this; } }) },
	Logger: { log: m => logs.push(m) },
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[2], 'utf8'), ctx);
http.createServer((req, res) => {
	let body = '';
	req.on('data', d => { body += d; });
	req.on('end', () => {
		if (req.url === '/dump') { res.end(JSON.stringify(Object.fromEntries(Object.entries(sheets).map(([k, v]) => [k, v.getDataRange().getValues()])))); return; }
		if (req.url === '/setup') { delete props.KEY; ctx.setup(); res.end(logs.join('\n')); return; }
		const out = req.method === 'GET' ? ctx.doGet() : ctx.doPost({ postData: { contents: body } });
		res.writeHead(200, { 'content-type': 'application/json', 'access-control-allow-origin': '*' });
		res.end(out.text);
	});
}).listen(8171, () => console.log('fake sheet ready'));
