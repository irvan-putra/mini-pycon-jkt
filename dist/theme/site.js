'use strict';
const nav = document.querySelector('#nav');
const menu = document.querySelector('.menu');
function showNav(state) {
  nav.classList.toggle('open', state);
  menu.setAttribute('aria-expanded', String(state));
}
menu.addEventListener('click', () => showNav(!nav.classList.contains('open')));
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) showNav(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    showNav(false);
    menu.focus();
  }
});
const langLink = document.querySelector('.switch');
function keepSection() {
  const url = new URL(langLink.href);
  url.hash = location.hash;
  langLink.href = url.href;
}
window.addEventListener('hashchange', keepSection);
keepSection();
document.querySelectorAll('[data-open]').forEach(button => {
  button.addEventListener('click', () => document.getElementById(button.dataset.open).showModal());
});
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelectorAll('[data-close]').forEach(button => button.addEventListener('click', () => dialog.close()));
  dialog.addEventListener('click', e => {
    if (e.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom) dialog.close();
  });
});
const draft = document.getElementById('draftForm');
if (draft) {
  draft.addEventListener('submit', e => {
    e.preventDefault();
    const content = [...draft.querySelectorAll('input, select, textarea')].map(field => {
      const label = field.closest('label').firstChild.textContent.trim();
      return label + '\n' + field.value.trim();
    }).join('\n\n') + '\n';
    const file = new Blob([content], { type: 'text/plain;charset=utf-8' });
    const anchor = document.createElement('a');
    anchor.href = URL.createObjectURL(file);
    anchor.download = 'talk-proposal.txt';
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(anchor.href), 30000);
  });
}
const agenda = document.getElementById('agenda');
if (agenda) {
  const storageKey = 'minipycon-jakarta:' + document.body.dataset.edition;
  const note = document.querySelector('#saveNote');
  const rows = Array.from(agenda.querySelectorAll('.slot'));
  const filters = document.querySelectorAll('[data-filter]');
  let active = 'all';
  let saved = new Set();
  let temporary = false;
  try {
    const last = JSON.parse(localStorage.getItem(storageKey) || '[]');
    if (Array.isArray(last)) saved = new Set(last.filter(key => rows.some(row => row.dataset.key === key)));
  } catch { temporary = true; }
  function render() {
    filters.forEach(button => button.setAttribute('aria-pressed', String(active === button.dataset.filter)));
    rows.forEach(row => {
      const chosen = saved.has(row.dataset.key);
      row.hidden = !(active === 'all' || active === row.dataset.kind || (active === 'saved' && chosen));
      const bookmark = row.querySelector('.bookmark');
      const meaning = chosen ? agenda.dataset.remove : agenda.dataset.save;
      bookmark.setAttribute('aria-pressed', String(chosen));
      bookmark.setAttribute('aria-label', meaning + ' · ' + row.querySelector('.session').textContent);
      bookmark.title = meaning;
    });
    document.querySelector('#count').textContent = saved.size;
    document.querySelector('#empty').hidden = rows.some(row => !row.hidden);
    if (temporary) note.textContent = agenda.dataset.temporary;
    note.hidden = !temporary && active !== 'saved' && !saved.size;
  }
  filters.forEach(button => button.addEventListener('click', () => {
    active = button.dataset.filter;
    render();
  }));
  document.querySelector('[data-reset]').addEventListener('click', () => {
    filters[0].click();
    filters[0].focus();
  });
  rows.forEach(row => row.querySelector('.bookmark').addEventListener('click', () => {
    const key = row.dataset.key;
    if (!saved.delete(key)) saved.add(key);
    try { localStorage.setItem(storageKey, JSON.stringify([...saved])); }
    catch { temporary = true; }
    render();
    if (row.hidden) document.querySelector('[data-filter=saved]').focus();
  }));
  render();
}
