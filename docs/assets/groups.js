// ─────────────────────────────────────────────
// The descriptions of each group of projects, kept in one place. They show
// on the Projects page and at the top of each group's own page, wherever a
// page has an element like <p data-group="work"></p>.
// ─────────────────────────────────────────────

const groups = {
	personal: 'A journal, and trackers for weight and workouts, each saved to my own Google Sheet.',
	work: 'Tools for geology in the field, and my resume.',
	tools: 'Small tools for everyday things, like passwords, links, QR codes and text.',
};

document.querySelectorAll('[data-group]').forEach(el => {
	el.textContent = groups[el.dataset.group] || '';
});
