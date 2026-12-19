import sys;sys.path.insert(0,'/home/claude/build')
from mkhead import make
css='''			.fields { margin: 1.2rem 0; }
			.fields > * + * { margin-top: 1rem; }
			.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
			.tick { display: flex !important; align-items: center; gap: 0.6rem; font-weight: 400 !important; }
			.tick input { flex: none; width: 1.4rem; height: 1.4rem; margin: 0; accent-color: var(--brand); }

			/* The preview sits on white in both modes, like paper, unless you pick another background */
			.preview { display: flex; justify-content: center; margin: 1.5rem 0 1rem; padding: 1rem; border-radius: 20px; background: var(--pill-bg); }
			.preview svg { display: block; width: 100%; max-width: 280px; height: auto; border-radius: 8px; }
			.preview p { margin: 5.5rem 1rem; text-align: center; }
			.preview.clear svg { background: repeating-conic-gradient(#d4d4d4 0 25%, #ffffff 0 50%) 0 0 / 20px 20px; }  /* see-through */

			.look { display: grid; gap: 1.2rem; margin: 1.5rem 0 0; }
			.colours { display: flex; flex-wrap: wrap; align-items: center; gap: 0.8rem 1.6rem; }
			.colours label { display: flex; align-items: center; gap: 0.6rem; margin: 0; font-weight: 400; }
			.colours input[type="color"] { width: 44px; height: 44px; padding: 3px; border: 2px solid var(--brand); border-radius: 14px; background: none; cursor: pointer; }
			.colours input[type="color"]::-webkit-color-swatch-wrapper { padding: 0; }
			.colours input[type="color"]::-webkit-color-swatch { border: 1px solid rgba(128, 128, 128, 0.5); border-radius: 8px; }
'''
body='''		<nav class="nav" id="site-nav" data-logo></nav>

		<main class="tool">
			<h1>QR code</h1>

			<form id="form">
				<fieldset>
					<legend>What's it for?</legend>
					<div class="choices">
						<label><input type="radio" name="kind" value="text" checked><span>Link or text</span></label>
						<label><input type="radio" name="kind" value="wifi"><span>Wi-Fi</span></label>
						<label><input type="radio" name="kind" value="contact"><span>Contact</span></label>
						<label><input type="radio" name="kind" value="email"><span>Email</span></label>
					</div>
				</fieldset>

				<div class="fields" data-kind="text">
					<div><label for="text">Link or text</label><textarea id="text" rows="3" placeholder="https://example.com" autocapitalize="off" autocorrect="off" spellcheck="false"></textarea></div>
				</div>

				<div class="fields" data-kind="wifi" hidden>
					<div><label for="ssid">Network name</label><input id="ssid" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div id="wifi-pass"><label for="pass">Password</label><input id="pass" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div><label for="security">Security</label><select id="security"><option value="WPA">WPA, WPA2 or WPA3 (most networks)</option><option value="WEP">WEP (very old)</option><option value="nopass">No password</option></select></div>
					<label class="tick"><input type="checkbox" id="hidden-net"> Hidden network</label>
				</div>

				<div class="fields" data-kind="contact" hidden>
					<div class="pair">
						<div><label for="first">First name</label><input id="first" type="text" autocomplete="off"></div>
						<div><label for="last">Last name</label><input id="last" type="text" autocomplete="off"></div>
					</div>
					<div><label for="phone">Phone</label><input id="phone" type="tel" autocomplete="off"></div>
					<div><label for="mail">Email</label><input id="mail" type="email" autocomplete="off"></div>
					<div><label for="org">Company</label><input id="org" type="text" autocomplete="off"></div>
					<div><label for="job">Job title</label><input id="job" type="text" autocomplete="off"></div>
					<div><label for="site">Website</label><input id="site" type="url" autocomplete="off"></div>
				</div>

				<div class="fields" data-kind="email" hidden>
					<div><label for="to">Send to</label><input id="to" type="email" autocomplete="off"></div>
					<div><label for="subject">Subject</label><input id="subject" type="text" autocomplete="off"></div>
					<div><label for="message">Message</label><textarea id="message" rows="3"></textarea></div>
				</div>

				<div class="preview" id="preview"><p class="muted">Your QR code will show up here.</p></div>
				<p class="status" id="status" role="status"></p>

				<div class="row">
					<button type="button" class="main" id="svg" disabled>Save SVG</button>
					<button type="button" id="png" disabled>Save PNG</button>
				</div>
				<div class="row">
					<button type="button" id="copy" disabled>Copy image</button>
					<button type="button" id="share" hidden disabled>Share</button>
				</div>

				<div class="look">
					<fieldset>
						<legend>Shape</legend>
						<div class="choices">
							<label><input type="radio" name="shape" value="square" checked><span>Square</span></label>
							<label><input type="radio" name="shape" value="round"><span>Rounded</span></label>
							<label><input type="radio" name="shape" value="dots"><span>Dots</span></label>
						</div>
					</fieldset>
					<fieldset>
						<legend>Colours</legend>
						<div class="colours">
							<label><input type="color" id="fg" value="#000000"> Code</label>
							<label id="bg-label"><input type="color" id="bg" value="#ffffff"> Background</label>
							<label class="tick"><input type="checkbox" id="clear"> No background</label>
						</div>
					</fieldset>
					<fieldset>
						<legend>Toughness</legend>
						<div class="choices">
							<label><input type="radio" name="level" value="L"><span>Low</span></label>
							<label><input type="radio" name="level" value="M" checked><span>Medium</span></label>
							<label><input type="radio" name="level" value="H"><span>High</span></label>
						</div>
					</fieldset>
				</div>
			</form>

			<details class="guide">
				<summary><span>Guide</span></summary>
				<h2>SVG or PNG?</h2>
				<p>Use SVG for printing and design work, since it stays sharp at any size. Use PNG (2048 pixels) for texts, documents and social media.</p>
				<h2>Making sure it scans</h2>
				<dl>
					<dt>Colours</dt><dd>Keep the code dark and the background light. With no background, put it on something light.</dd>
					<dt>Space</dt><dd>Leave the blank border around it.</dd>
					<dt>Toughness</dt><dd>How much can be dirty or damaged and still scan. Low is about 7%, medium 15% and high 30%. Higher makes a busier code.</dd>
					<dt>Size</dt><dd>On paper, go for at least 2 cm across, and bigger if there's a lot in it or people will scan from a distance.</dd>
				</dl>
				<p>Always scan it with your phone before you print a stack of them.</p>
				<h2>They don't expire</h2>
				<p>Your link or text is in the code itself, so it works for as long as the link does. Nobody can track or switch it off, but you can't change it later either.</p>
				<h2>Privacy</h2>
				<p>Everything happens on your device. What you type, including Wi-Fi passwords, is never sent or saved. Anyone who scans a Wi-Fi code can read the password.</p>
				<h2>Credits</h2>
				<p>Codes are worked out by <a href="https://github.com/kazuhikoarase/qrcode-generator" target="_blank" rel="noopener">QR Code Generator for JavaScript</a> by Kazuhiko Arase (<a href="qrcode-LICENSE.txt" target="_blank" rel="noopener">MIT License</a>). QR Code is a registered trademark of Denso Wave.</p>
			</details>
		</main>

'''
js=r'''		<script src="qrcode.js"></script>  <!-- works out the pattern -->
		<script>
// ═════════════════════════════════════════════
// What goes in the code, and drawing it. Nothing in this part touches the page.
// ═════════════════════════════════════════════
const QR = (function () {
	// ── The text for each kind ───────────────────

	const wifiEscape = s => s.replace(/([\\;,:"])/g, '\\$1');
	const cardEscape = s => s.replace(/([\\;,])/g, '\\$1').replace(/\r?\n/g, '\\n');

	function wifi({ ssid, pass, security, hidden }) {
		if (!ssid) return '';
		const open = security === 'nopass';
		return `WIFI:T:${security};S:${wifiEscape(ssid)};${open ? '' : `P:${wifiEscape(pass)};`}${hidden ? 'H:true;' : ''};`;
	}

	function contact(c) {
		const name = [c.first, c.last].filter(Boolean).join(' ') || c.org;
		if (!name) return '';
		return ['BEGIN:VCARD', 'VERSION:3.0', `N:${cardEscape(c.last)};${cardEscape(c.first)};;;`, `FN:${cardEscape(name)}`,
			c.org && `ORG:${cardEscape(c.org)}`, c.job && `TITLE:${cardEscape(c.job)}`, c.phone && `TEL;TYPE=CELL:${c.phone}`,
			c.mail && `EMAIL:${c.mail}`, c.site && `URL:${c.site}`, 'END:VCARD'].filter(Boolean).join('\r\n');
	}

	function email({ to, subject, message }) {
		if (!to) return '';
		const extra = [subject && 'subject=' + encodeURIComponent(subject), message && 'body=' + encodeURIComponent(message.replace(/\r?\n/g, '\r\n'))].filter(Boolean);
		return 'mailto:' + to + (extra.length ? '?' + extra.join('&') : '');
	}

	// ── The pattern: rows of true (dark) and false ──

	function pattern(text, level) {
		qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8'];
		const code = qrcode(0, level);  // 0: the smallest size that fits
		code.addData(text, /^\d+$/.test(text) ? 'Numeric' : /^[0-9A-Z $%*+\-./:]+$/.test(text) ? 'Alphanumeric' : 'Byte');
		code.make();
		const size = code.getModuleCount();
		return Array.from({ length: size }, (_, y) => Array.from({ length: size }, (_, x) => code.isDark(y, x)));
	}

	// ── One SVG path for the whole pattern ───────
	// Used for the SVG and, through Path2D, for the PNG, so they always match.

	const BORDER = 4;  // blank squares around it, which scanners rely on

	// A box with its own radius on each corner (top left, top right, bottom right, bottom left)
	function box(x, y, w, [a, b, c, d]) {
		const arc = (r, dx, dy) => r ? `a${r} ${r} 0 0 1 ${dx} ${dy}` : '';
		return `M${x + a} ${y}h${w - a - b}${arc(b, b, b)}v${w - b - c}${arc(c, -c, c)}h${-(w - c - d)}${arc(d, -d, -d)}v${-(w - d - a)}${arc(a, a, -a)}z`;
	}
	// The same box the other way around, which cuts a hole
	function hole(x, y, w, r) {
		return `M${x + r} ${y}a${r} ${r} 0 0 0 ${-r} ${r}v${w - 2 * r}a${r} ${r} 0 0 0 ${r} ${r}h${w - 2 * r}a${r} ${r} 0 0 0 ${r} ${-r}v${-(w - 2 * r)}a${r} ${r} 0 0 0 ${-r} ${-r}z`;
	}

	function path(rows, shape) {
		const size = rows.length, dark = (x, y) => x >= 0 && y >= 0 && x < size && y < size && rows[y][x];
		let d = '';
		if (shape === 'square') {
			// Runs of dark squares as single bars
			for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
				if (!rows[y][x]) continue;
				let run = 1;
				while (dark(x + run, y)) run++;
				d += `M${x + BORDER} ${y + BORDER}h${run}v1h${-run}z`;
				x += run;
			}
			return d;
		}
		// The three big corner eyes are drawn whole, so they stay easy to find
		const eyes = [[0, 0], [size - 7, 0], [0, size - 7]], inEye = (x, y) => eyes.some(([a, b]) => x >= a && x < a + 7 && y >= b && y < b + 7);
		// and only slightly rounded: rounder ones look nice, but some scanners miss them
		const r = [0.9, 0.4, 0.5], all = v => [v, v, v, v];
		for (const [x, y] of eyes) d += box(x + BORDER, y + BORDER, 7, all(r[0])) + hole(x + BORDER + 1, y + BORDER + 1, 5, r[1]) + box(x + BORDER + 2, y + BORDER + 2, 3, all(r[2]));
		for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
			if (!rows[y][x] || inEye(x, y)) continue;
			if (shape === 'dots') { d += box(x + BORDER, y + BORDER, 1, all(0.5)); continue; }
			// A corner is round only where nothing touches it on either side
			const up = dark(x, y - 1), down = dark(x, y + 1), left = dark(x - 1, y), right = dark(x + 1, y), c = (a, b) => a || b ? 0 : 0.5;
			d += box(x + BORDER, y + BORDER, 1, [c(up, left), c(up, right), c(down, right), c(down, left)]);
		}
		return d;
	}

	function svg(rows, { shape, fg, bg }) {
		const side = rows.length + BORDER * 2;
		return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${side} ${side}" width="${side * 10}" height="${side * 10}"${shape === 'square' ? ' shape-rendering="crispEdges"' : ''}>`
			+ (bg ? `<rect width="${side}" height="${side}" fill="${bg}"/>` : '') + `<path fill="${fg}" d="${path(rows, shape)}"/></svg>`;
	}

	// How different two colours look, from 1 (the same) to 21 (black on white). lighter: is a lighter than b?
	function contrast(a, b) {
		const light = hex => {
			const [r, g, c] = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255).map(v => v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
			return 0.2126 * r + 0.7152 * g + 0.0722 * c;
		};
		const x = light(a), y = light(b);
		return { ratio: (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05), lighter: x > y };
	}

	return { wifi, contact, email, pattern, path, svg, contrast, BORDER };
})();
		</script>

		<script>
(function () {
	const $ = id => document.getElementById(id), form = $('form').elements, value = id => $(id).value.trim();
	let now = null;  // the code on screen

	function content() {
		switch (form.kind.value) {
			case 'wifi': return QR.wifi({ ssid: $('ssid').value, pass: $('pass').value, security: $('security').value, hidden: $('hidden-net').checked });
			case 'contact': return QR.contact({ first: value('first'), last: value('last'), phone: value('phone'), mail: value('mail'), org: value('org'), job: value('job'), site: value('site') });
			case 'email': return QR.email({ to: value('to'), subject: value('subject'), message: $('message').value.trim() });
			default: return value('text');
		}
	}

	function update() {
		const kind = form.kind.value;
		document.querySelectorAll('[data-kind]').forEach(el => { el.hidden = el.dataset.kind !== kind; });
		$('wifi-pass').hidden = $('security').value === 'nopass';
		const clear = $('clear').checked, look = { shape: form.shape.value, fg: $('fg').value, bg: clear ? null : $('bg').value };
		$('bg-label').hidden = clear;

		const text = content();
		now = null;
		let note = '';
		if (text) {
			try {
				const rows = QR.pattern(text, form.level.value);
				now = { rows, look };
				const c = QR.contrast(look.fg, look.bg || '#ffffff');
				if (c.lighter) note = 'Many phones can\u2019t scan a light code on a dark background. Try swapping the colours.';
				else if (c.ratio < 4) note = 'These colours are close together, so it may not scan. Try a darker code or a lighter background.';
				else if (rows.length > 73) note = 'There\u2019s a lot in this code, so print it large. Less text makes it easier to scan.';
				else if (kind === 'wifi' && $('security').value !== 'nopass' && !$('pass').value) note = 'Add the password too, or set Security to No password.';
			} catch (e) {
				note = 'That\u2019s too much to fit in a QR code. Shorten it, or lower the toughness.';
			}
		}
		$('status').textContent = note;
		$('preview').classList.toggle('clear', clear && !!now);
		if (now) {
			$('preview').innerHTML = QR.svg(now.rows, now.look);  // only numbers and checked colours go in, never what you typed
			const image = $('preview').firstChild;
			image.setAttribute('role', 'img');
			image.setAttribute('aria-label', 'QR code preview');
		} else {
			$('preview').innerHTML = '<p class="muted">Your QR code will show up here.</p>';
		}
		for (const id of ['svg', 'png', 'copy', 'share']) $(id).disabled = !now;
	}

	// ── Saving ───────────────────────────────────

	const PIXELS = 2048;
	function png() {
		const side = now.rows.length + QR.BORDER * 2, canvas = document.createElement('canvas');
		// Whole pixels per square keeps the edges sharp
		const scale = Math.max(1, Math.round(PIXELS / side));
		canvas.width = canvas.height = side * scale;
		const ctx = canvas.getContext('2d');
		if (now.look.bg) { ctx.fillStyle = now.look.bg; ctx.fillRect(0, 0, canvas.width, canvas.height); }
		ctx.scale(scale, scale);
		ctx.fillStyle = now.look.fg;
		ctx.fill(new Path2D(QR.path(now.rows, now.look.shape)));
		return new Promise(done => canvas.toBlob(done, 'image/png'));
	}

	function save(blob, name) {
		const link = document.createElement('a');
		link.href = URL.createObjectURL(blob);
		link.download = name;
		link.click();
		setTimeout(() => URL.revokeObjectURL(link.href), 60000);
	}
	const flash = (button, text) => {
		const usual = button.dataset.usual = button.dataset.usual || button.textContent;
		button.textContent = text;
		setTimeout(() => { button.textContent = usual; }, 1500);
	};

	$('svg').addEventListener('click', () => save(new Blob([QR.svg(now.rows, now.look)], { type: 'image/svg+xml' }), 'qr-code.svg'));
	$('png').addEventListener('click', async () => save(await png(), 'qr-code.png'));
	$('copy').addEventListener('click', async () => {
		try {
			// Safari needs the promise itself, started while it still counts as your tap
			await navigator.clipboard.write([new ClipboardItem({ 'image/png': png() })]);
			flash($('copy'), 'Copied');
		} catch (e) {
			flash($('copy'), 'Couldn\u2019t copy');
		}
	});

	// Phones: share the picture, which is also how to save it to Photos on an iPhone
	const canShare = navigator.canShare && navigator.canShare({ files: [new File([''], 'qr-code.png', { type: 'image/png' })] });
	$('share').hidden = !canShare;
	let ready = null;  // made ahead of time: sharing has to start right at the tap
	if (canShare) {
		$('share').addEventListener('click', async () => {
			if (!ready) return;
			try { await navigator.share({ files: [new File([ready], 'qr-code.png', { type: 'image/png' })] }); } catch (e) {}  // closing the share sheet lands here too
		});
	}

	let timer;
	function changed() {
		update();
		ready = null;
		clearTimeout(timer);
		if (canShare && now) timer = setTimeout(async () => { ready = await png(); }, 250);
	}
	$('form').addEventListener('input', changed);
	$('form').addEventListener('submit', e => e.preventDefault());
	changed();
})();
		</script>
'''
make('qr-code-maker','QR Code Maker','Make a QR code and save it as an SVG or PNG, right on your device.','#b3206e','#ff8fc4','''	QR Code Maker: raiwet.ca/tools/qr-code-maker/
	Makes QR codes for links, text, Wi-Fi, contacts and emails, and saves them as
	SVG or PNG.

	Everything happens on your device. What you type is never sent or saved, and
	the Content-Security-Policy below stops the page from making data requests.

	qrcode.js works out the pattern (MIT License, see qrcode-LICENSE.txt). The
	drawing is done here.''',css,body,js)
