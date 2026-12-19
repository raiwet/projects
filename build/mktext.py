import sys;sys.path.insert(0,'/home/claude/build')
from mkhead import make
css='''			#text { min-height: 15rem; }
			.counts { margin: 0.6rem 0 0; }
			.sticky { position: sticky; top: 0; z-index: 1; margin: 0 -25px; padding: 0.3rem 25px; background: var(--bg); }  /* stays in reach while you scroll the buttons */
			.sticky .row { flex-wrap: nowrap; margin: 0.5rem 0; gap: 0.5rem; }
			.sticky button { min-width: 0; padding: 0.3rem 0.4rem; }
			.group { margin: 1.6rem 0 0 !important; }
			.group .choices button { min-height: 42px; padding: 0.3rem 1rem; font-weight: 400; }
			.replace { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; margin-bottom: 0.7rem; }
			.tick { display: flex !important; align-items: center; gap: 0.5rem; margin: 0 !important; font-weight: 400 !important; }
			.tick input { flex: none; width: 1.4rem; height: 1.4rem; margin: 0; accent-color: var(--brand); }
			.ticks { display: flex; flex-wrap: wrap; align-items: center; gap: 0.6rem 1.4rem; }
'''
G=[('Spaces and lines',[('trim','Trim'),('spaces','Single spaces'),('tabs','Tabs to spaces'),('noblank','Remove blank lines'),('oneblank','One blank line at most'),('unwrap','Join broken lines'),('oneline','All on one line'),('nospaces','Remove all spaces')]),
('Capitals',[('sentence','Sentence case'),('title','Title Case'),('lower','lowercase'),('upper','UPPERCASE'),('swap','sWAP cASE'),('camel','camelCase'),('snake','snake_case'),('kebab','kebab-case')]),
('Characters',[('hidden','Remove hidden characters'),('straight','Straight quotes and dashes'),('curly','Curly quotes and dashes'),('accents','Remove accents'),('emoji','Remove emoji'),('punctuation','Remove punctuation'),('numbers','Remove numbers'),('html','Remove HTML'),('markdown','Remove Markdown')]),
('Lists',[('sort','Sort A to Z'),('unsort','Sort Z to A'),('dedupe','Remove duplicates'),('reverse','Reverse order'),('shuffle','Shuffle'),('number','Number the lines'),('bullet','Add bullets'),('unbullet','Remove bullets and numbers'),('commas','Lines to commas'),('lines','Commas to lines')])]
groups=''.join(f'''			<fieldset class="group">
				<legend>{n}</legend>
				<div class="choices">
'''+''.join(f'					<button type="button" data-do="{k}">{l}</button>\n' for k,l in b)+'''				</div>
			</fieldset>

''' for n,b in G)
body='''		<nav class="nav" id="site-nav" data-logo></nav>

		<main class="tool">
			<h1>Text</h1>

			<label for="text">Your text</label>
			<textarea id="text" placeholder="Paste or type something" spellcheck="false"></textarea>
			<p class="counts muted" id="counts"></p>

			<div class="sticky">
				<div class="row">
					<button type="button" class="main" id="quick" data-do="quick">Quick clean</button>
					<button type="button" id="copy">Copy</button>
				</div>
				<div class="row">
					<button type="button" id="undo" disabled>Undo</button>
					<button type="button" id="redo" disabled>Redo</button>
					<button type="button" id="paste">Paste</button>
					<button type="button" id="clear">Clear</button>
				</div>
			</div>
			<p class="status" id="status" role="status"></p>

'''+groups+'''			<form class="group" id="replace-form">
				<div class="replace">
					<div><label for="find">Find</label><input id="find" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
					<div><label for="with">Replace with</label><input id="with" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></div>
				</div>
				<div class="ticks">
					<button>Replace all</button>
					<label class="tick"><input type="checkbox" id="case"> Match capitals</label>
					<label class="tick"><input type="checkbox" id="regex"> Pattern (regex)</label>
				</div>
			</form>

			<details class="guide">
				<summary><span>Guide</span></summary>
				<h2>How it works</h2>
				<p>Each button changes the text in the box, and you can use as many as you like. Undo takes you back a step at a time.</p>
				<p>To change only part of the text, select it first.</p>
				<h2>Quick clean</h2>
				<p>The usual fixes in one tap: removes hidden characters, spaces at the ends of lines, double spaces and extra blank lines.</p>
				<h2>Some that need explaining</h2>
				<dl>
					<dt>Join broken lines</dt><dd>For text copied from PDFs and emails, where every line ends early. Paragraphs, lists and blank lines stay.</dd>
					<dt>Remove hidden characters</dt><dd>Invisible ones that come along when you copy from websites and cause odd problems, like zero-width spaces.</dd>
					<dt>Sentence and Title Case</dt><dd>Words in all capitals, like NASA, stay that way unless everything is in capitals. Sentence case can't recognize names, so check those.</dd>
					<dt>Lines to commas</dt><dd>Turns a column from a spreadsheet into a list like <code>a, b, c</code>.</dd>
					<dt>Pattern (regex)</dt><dd>For advanced searches, like <code>\\d+</code> for any number. In the replacement, <code>$1</code> is the first group, <code>\\n</code> a new line and <code>\\t</code> a tab.</dd>
				</dl>
				<h2>Privacy</h2>
				<p>Everything happens on your device. Your text is never sent or saved, so it's gone when you close the page.</p>
			</details>
		</main>

'''
js=r'''		<script>
// ═════════════════════════════════════════════
// What each button does: text in, text out. Nothing in this part touches the page.
// ═════════════════════════════════════════════
const Text = (function () {
	const lines = fn => s => fn(s.split('\n')).join('\n');
	const eachLine = fn => lines(all => all.map(fn));
	const BULLET = /^(\s*)(?:[-*+•‣◦▪●–—]|\(?\d{1,3}[.)]|\(?[a-zA-Z][.)])\s+/;
	const compare = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' }).compare;  // 2 before 10, and a next to A

	// Words for camelCase and friends: "myFile name-2" is my, file, name, 2
	const words = s => s.replace(/['’]/g, '').replace(/(\p{Ll}|\d)(\p{Lu})/gu, '$1 $2').replace(/(\p{Lu})(\p{Lu}\p{Ll})/gu, '$1 $2').match(/[\p{L}\p{M}\p{N}]+/gu) || [];
	const capital = w => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase();

	// Words in all capitals are probably short forms, unless everything is
	const WORD = /\p{L}[\p{L}\p{M}\p{N}'’]*/gu;
	const shouting = s => !/\p{Ll}/u.test(s);
	const isShort = (w, shout) => !shout && w.length > 1 && w === w.toUpperCase() && w !== w.toLowerCase();

	const SMALL = new Set('a an and as at but by for from in into nor of off on onto or out over per so the to up via vs with yet'.split(' '));
	const title = eachLine(line => {
		const shout = shouting(line), all = [...line.matchAll(WORD)];
		let i = -1;
		return line.replace(WORD, (w, at) => {
			i++;
			if (isShort(w, shout)) return w;
			const before = line.slice(0, at).trimEnd(), edge = i === 0 || i === all.length - 1 || /[:.?!–—]$/.test(before);
			return SMALL.has(w.toLowerCase()) && !edge ? w.toLowerCase() : capital(w);
		});
	});

	const ABBREVIATION = /(?:^|[^\p{L}])(?:\p{L}\.\p{L}|etc|vs|approx|dr|mr|mrs|ms|st|fig|no|cf|al)\.$/iu;  // a full stop that doesn't end a sentence
	function sentence(s) {
		const shout = shouting(s);
		return s.replace(WORD, w => isShort(w, shout) ? w : w.toLowerCase())
			.replace(/(^|[.!?…]["'”’)\]]*\s+|\n\s*(?:[-*•]\s+|\d+[.)]\s+)?)(["'“‘(\[]*)(\p{Ll})/gu, (m, a, b, c, at, all) => ABBREVIATION.test(all.slice(Math.max(0, at - 12), at + 1)) ? m : a + b + c.toUpperCase())
			.replace(/(^|[^\p{L}\p{N}'’.])i(?=$|[^\p{L}\p{N}.]|['’](?:m|d|ll|ve|s)\b)(?![’']\p{L}{3})/gu, '$1I');
	}

	const hidden = s => s
		.replace(/\r\n?|\u2028|\u2029/g, '\n')
		.replace(/[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]/g, ' ')  // odd spaces become plain ones
		// Zero-width joiners hold some emoji and scripts together, so those stay
		.replace(/(?<![\p{Extended_Pictographic}\ufe0f\u{1f3fb}-\u{1f3ff}\p{Script=Arabic}\p{Script=Devanagari}\p{Script=Bengali}\p{Script=Sinhala}\p{Script=Malayalam}\p{Script=Kannada}\p{Script=Telugu}\p{M}])[\u200c\u200d]/gu, '')
		.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u00ad\u061c\u180e\u200b\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u206f\ufeff\ufff9-\ufffc]/g, '');
	const trim = s => s.split('\n').map(l => l.trim()).join('\n').replace(/^\n+|\n+$/g, '');
	const trimEnds = s => s.replace(/[ \t]+$/gm, '').replace(/^\n+|\s+$/g, '');  // keeps indents
	const spaces = s => s.replace(/(\S)[ \t]{2,}(?=\S)/g, '$1 ');  // between words; indents stay
	const oneblank = s => s.replace(/\n(?:[ \t]*\n){2,}/g, '\n\n');

	// Lines that were cut short become paragraphs again
	function unwrap(s) {
		return s.split(/\n[ \t]*\n/).map(block => block.split('\n').reduce((out, line) => {
			const last = out[out.length - 1];
			if (last === undefined || !last.trim() || BULLET.test(line) || /^\s*(#|>|\|)/.test(line)) out.push(line);
			else if (/\p{Ll}-$/u.test(last) && /^\s*\p{Ll}/u.test(line)) out[out.length - 1] = last.slice(0, -1) + line.trim();  // a word split over two lines
			else out[out.length - 1] = last.trimEnd() + ' ' + line.trim();
			return out;
		}, []).join('\n')).join('\n\n');
	}

	const straight = s => s.replace(/[\u2018\u2019\u201a\u201b\u2032\u00b4]/g, "'").replace(/[\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb]/g, '"')
		.replace(/\s*\u2014\s*/g, ' - ').replace(/[\u2010-\u2013\u2212]/g, '-').replace(/\u2026/g, '...');
	const curly = s => s.replace(/(^|[\s(\[{<\u2014\u2013"“])'(?=\S)(?!\d0s)/g, '$1\u2018').replace(/'/g, '\u2019')
		.replace(/(^|[\s(\[{<\u2014\u2013\u2018])"(?=\S)/g, '$1\u201c').replace(/"/g, '\u201d')
		.replace(/\s*(?<!-)--(?!-)\s*/g, '\u2014').replace(/(\d)-(?=\d)/g, '$1\u2013').replace(/(?<!\.)\.\.\.(?!\.)/g, '\u2026');

	const accents = s => s.normalize('NFD').replace(/(\p{Script=Latin})\p{M}+/gu, '$1').normalize('NFC')
		.replace(/[ßẞæÆœŒøØłŁđĐðÐþÞı]/g, c => ({ ß: 'ss', ẞ: 'SS', æ: 'ae', Æ: 'AE', œ: 'oe', Œ: 'OE', ø: 'o', Ø: 'O', ł: 'l', Ł: 'L', đ: 'd', Đ: 'D', ð: 'd', Ð: 'D', þ: 'th', Þ: 'Th', ı: 'i' })[c]);
	// © ® ™ count as pictures too, but people mean the colourful ones
	const emoji = s => s.replace(/(?:\p{Regional_Indicator}{2}|[0-9#*]\ufe0f?\u20e3|(?![©®™])\p{Extended_Pictographic}(?:\ufe0f|\p{Emoji_Modifier})?(?:[\u{e0020}-\u{e007f}]+)?(?:\u200d\p{Extended_Pictographic}(?:\ufe0f|\p{Emoji_Modifier})?)*)[ \t]?/gu, '').replace(/[ \t]+$/gm, '');
	const punctuation = s => s.replace(/(?<=\p{L})['’](?=\p{L})/gu, '').replace(/[\p{P}\p{S}]+/gu, m => /\p{Extended_Pictographic}/u.test(m) ? m : ' ').replace(/[ \t]{2,}/g, ' ').replace(/^ | $/gm, '');

	const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', ndash: '–', mdash: '—', hellip: '…', lsquo: '‘', rsquo: '’', ldquo: '“', rdquo: '”', bull: '•', copy: '©', reg: '®', trade: '™', deg: '°', eacute: 'é', egrave: 'è', agrave: 'à', ccedil: 'ç' };
	const html = s => trimEnds(oneblank(s.replace(/<!--[\s\S]*?-->/g, '').replace(/<(script|style|head)\b[\s\S]*?<\/\1\s*>/gi, '')
		.replace(/<br\s*\/?>[ \t]*\n?/gi, '\n').replace(/<li\b[^>]*>\s*/gi, '- ').replace(/<\/(li|tr)\s*>\s*/gi, '\n').replace(/<\/(p|div|h[1-6]|ul|ol|table|blockquote|section|article)\s*>\s*/gi, '\n\n').replace(/<\/t[dh]\s*>\s*(?=<t[dh])/gi, '\t')
		.replace(/<\/?[a-z][^<>]*>/gi, '')
		.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) => {
			if (e[0] !== '#') return ENTITIES[e.toLowerCase()] || m;
			const n = /^#x/i.test(e) ? parseInt(e.slice(2), 16) : +e.slice(1);
			return n > 0 && n <= 0x10ffff ? String.fromCodePoint(n) : m;
		})));
	const markdown = s => s.replace(/^```.*\n?/gm, '').replace(/^ {0,3}#{1,6}\s+(.*?)\s*#*$/gm, '$1').replace(/^(\s*)>\s?/gm, '$1').replace(/^ {0,3}([-*_])(?:\s*\1){2,}\s*$/gm, '')
		.replace(/^\|?[\s:|-]*-{3}[\s:|-]*\|?$\n?/gm, '').replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/\[([^\]]+)\]\(<?([^)\s>]+)>?(?:\s+"[^"]*")?\)/g, '$1 ($2)')
		.replace(/(\*\*\*|___)(?=\S)(.+?)(?<=\S)\1/g, '$2').replace(/(\*\*|__)(?=\S)(.+?)(?<=\S)\1/g, '$2').replace(/(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])/g, '$1').replace(/(?<![\w_])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w_])/g, '$1')
		.replace(/~~(?=\S)(.+?)~~/g, '$1').replace(/`([^`\n]+)`/g, '$1').replace(/^(\s*[-*+]\s+)\[[ xX]\]\s+/gm, '$1').replace(/\\([\\`*_{}\[\]()#+\-.!~>|])/g, '$1');

	// Lists leave blank lines at the end alone
	const list = fn => s => { const end = s.match(/\n*$/)[0]; return fn(s.slice(0, s.length - end.length).split('\n')).join('\n') + end; };
	function shuffle(all) {
		const out = [...all];
		for (let i = out.length - 1; i > 0; i--) {
			const limit = Math.floor(0x100000000 / (i + 1)) * (i + 1), n = new Uint32Array(1);
			do { crypto.getRandomValues(n); } while (n[0] >= limit);
			const j = n[0] % (i + 1);
			[out[i], out[j]] = [out[j], out[i]];
		}
		return out;
	}
	const isFilled = l => l.trim() !== '';

	const actions = {
		quick: s => trimEnds(oneblank(spaces(hidden(s)))).trimStart(),
		trim, spaces, unwrap, oneblank, sentence, title, hidden, straight, curly, accents, emoji, punctuation, html, markdown,
		tabs: s => s.replace(/\t/g, '    '),
		noblank: lines(all => all.filter(isFilled)),
		oneline: s => s.split('\n').map(l => l.trim()).filter(Boolean).join(' '),
		nospaces: s => s.replace(/[^\S\n]+/g, ''),
		lower: s => s.toLowerCase(),
		upper: s => s.toUpperCase(),
		swap: s => s.replace(/\p{L}/gu, c => c === c.toUpperCase() ? c.toLowerCase() : c.toUpperCase()),
		camel: eachLine(l => words(l).map((w, i) => i ? capital(w) : w.toLowerCase()).join('')),
		snake: eachLine(l => words(l).join('_').toLowerCase()),
		kebab: eachLine(l => words(l).join('-').toLowerCase()),
		numbers: s => s.replace(/\p{Nd}+(?:[.,]\p{Nd}+)*/gu, '').replace(/(\S)[ \t]{2,}(?=\S)/g, '$1 '),
		sort: list(all => all.filter(isFilled).sort(compare)),
		unsort: list(all => all.filter(isFilled).sort((a, b) => compare(b, a))),
		dedupe: list(all => { const seen = new Set(); return all.filter(l => { const k = l.trim(); if (!k) return true; if (seen.has(k)) return false; seen.add(k); return true; }); }),
		reverse: list(all => all.reverse()),
		shuffle: list(all => shuffle(all.filter(isFilled))),
		number: list(all => { let n = 0; return all.map(l => isFilled(l) ? `${++n}. ${l}` : l); }),
		bullet: list(all => all.map(l => isFilled(l) ? `- ${l}` : l)),
		unbullet: eachLine(l => l.replace(BULLET, '$1')),
		commas: s => s.split('\n').map(l => l.trim()).filter(Boolean).join(', '),
		lines: s => s.split(/[,;\n]/).map(l => l.trim()).filter(Boolean).join('\n'),
	};

	function replace(s, find, put, { regex, matchCase }) {
		const pattern = new RegExp(regex ? find : find.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gmu' + (matchCase ? '' : 'i'));
		const count = [...s.matchAll(pattern)].length;
		const escapes = { n: '\n', t: '\t', '\\': '\\' };
		return { text: regex ? s.replace(pattern, put.replace(/\\([nt\\])/g, (m, c) => escapes[c])) : s.replace(pattern, () => put), count };
	}

	function count(s) {
		const chars = typeof Intl.Segmenter === 'function' && s.length < 50000 ? [...new Intl.Segmenter().segment(s)].length : [...s].length;
		return { words: (s.match(/[\p{L}\p{N}][\p{L}\p{M}\p{N}'’\-.@_]*/gu) || []).length, chars, lines: s ? s.split('\n').length : 0 };
	}

	return { actions, replace, count };
})();
		</script>

		<script>
(function () {
	const $ = id => document.getElementById(id), box = $('text');
	const past = [], future = [], LIMIT = 100;
	const many = (n, one, more) => `${n.toLocaleString()} ${n === 1 ? one : more || one + 's'}`;

	function refresh() {
		const c = Text.count(box.value);
		$('counts').textContent = [many(c.words, 'word'), many(c.chars, 'character'), many(c.lines, 'line')].join(' · ');
		$('undo').disabled = !past.length;
		$('redo').disabled = !future.length;
	}

	function put(text) {
		past.push(box.value);
		if (past.length > LIMIT) past.shift();
		future.length = 0;
		box.value = text;
		refresh();
	}

	// Changes the selected part, or everything when nothing is selected
	function change(fn) {
		const { value, selectionStart: a, selectionEnd: b } = box, some = b > a && !(a === 0 && b === value.length);
		const before = some ? value.slice(a, b) : value, after = fn(before);
		if (after === before) return { changed: false, some };
		const top = box.scrollTop;
		put(some ? value.slice(0, a) + after + value.slice(b) : after);
		box.setSelectionRange(some ? a : 0, some ? a + after.length : 0);
		box.scrollTop = top;
		return { changed: true, some };
	}

	function say(text) { $('status').textContent = text; }

	document.querySelectorAll('[data-do]').forEach(button => button.addEventListener('click', () => {
		if (!box.value) return say('Add some text first.');
		const r = change(Text.actions[button.dataset.do]), name = button.textContent;
		say(r.changed ? `${name}: done${r.some ? ' for the selected part' : ''}.` : `${name}: nothing to change${r.some ? ' in the selected part' : ''}.`);
	}));

	$('replace-form').addEventListener('submit', e => {
		e.preventDefault();
		const find = $('find').value;
		if (!find) return say('Type what to find first.');
		let count = 0;
		try {
			change(s => {
				const r = Text.replace(s, find, $('with').value, { regex: $('regex').checked, matchCase: $('case').checked });
				count = r.count;
				return r.text;
			});
			say(count ? `Replaced ${many(count, 'match', 'matches')}.` : 'No matches.');
		} catch (err) {
			say("That pattern isn't valid.");
		}
	});

	const step = (from, to) => {
		if (!from.length) return;
		to.push(box.value);
		box.value = from.pop();
		say('');
		refresh();
	};
	$('undo').addEventListener('click', () => step(past, future));
	$('redo').addEventListener('click', () => step(future, past));
	$('clear').addEventListener('click', () => { if (box.value) put(''); say(''); box.focus(); });
	$('paste').addEventListener('click', async () => {
		try {
			const text = await navigator.clipboard.readText();
			if (text) put(text);
			say('');
		} catch (e) {
			say("Couldn't read the clipboard. Paste into the box instead.");
		}
	});
	$('copy').addEventListener('click', async () => {
		try {
			await navigator.clipboard.writeText(box.value);
			$('copy').textContent = 'Copied';
		} catch (e) {
			$('copy').textContent = "Couldn't copy";
		}
		setTimeout(() => { $('copy').textContent = 'Copy'; }, 1500);
	});
	box.addEventListener('input', () => { future.length = 0; say(''); refresh(); });
	refresh();
})();
		</script>
'''
make('text-cleaner','Text Cleaner','Trim, change case and tidy up text, right on your device.','#1b7a46','#5fd394','''	Text Cleaner: raiwet.ca/tools/text-cleaner/
	Trims, changes capitals, fixes characters, sorts lists, and finds and replaces.

	Everything happens on your device. Text is never sent or saved, and the
	Content-Security-Policy below stops the page from making data requests.

	To add a button: write what it does in `actions`, then add a <button> with
	the same name in data-do.''',css,body,js)
