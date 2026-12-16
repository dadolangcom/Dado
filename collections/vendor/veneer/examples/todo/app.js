// The TODO list, in JavaScript: renders the list from an array, adds sample
// tasks with "+ Add" (the subset renders no text inputs), toggles an item on
// click (event delegation on the list), removes done items with
// "Clear done", keeps the "N tasks left" counter and flashes "Saved ✓" for a
// second after every change. Stats.dados (DadoScript) listens to the same
// clicks on the document and updates the stats line and the progress bar.
'use strict';

const SAMPLES = [
  ['Reply to Sam', 'work'],
  ['Fix the bike light', 'home'],
  ['Book the dentist', 'errand'],
  ['Read chapter 4', 'home'],
  ['Back up the photos', 'home'],
  ['Review the layout patch', 'work'],
];

const state = {
  items: [
    { id: 1, text: 'Draft the release notes', tag: 'work', done: false },
    { id: 2, text: 'Buy oat milk', tag: 'errand', done: false },
    { id: 3, text: 'Water the basil', tag: 'home', done: true },
  ],
  next: 4,
  sample: 0,
};

const list = document.querySelector('#list');
let flashTimer = 0;

function itemElement(it) {
  const li = document.createElement('li');
  li.className = 'item';
  li.classList.toggle('done', it.done);
  li.setAttribute('data-id', String(it.id));
  const check = document.createElement('span');
  check.className = 'check';
  const label = document.createElement('span');
  label.className = 'label';
  label.textContent = it.text;
  const tag = document.createElement('span');
  tag.className = 'tag';
  tag.textContent = it.tag;
  li.append(check, label, tag);
  return li;
}

function render() {
  list.textContent = '';
  for (const it of state.items) list.appendChild(itemElement(it));
  if (state.items.length === 0) {
    const li = document.createElement('li');
    li.className = 'empty';
    li.textContent = 'Nothing left to do.';
    list.appendChild(li);
  }
  updateCount();
}

function updateCount() {
  const left = state.items.filter(it => !it.done).length;
  document.getElementById('count').textContent =
    left === 1 ? '1 task left' : `${left} tasks left`;
}

function flashSaved() {
  const saved = document.querySelector('.saved');
  saved.classList.add('show');
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => {
    saved.classList.remove('show');
    console.log(`flash hidden at ${Math.round(performance.now())} ms`);
  }, 1000);
}

// One listener for every item, present and future.
list.addEventListener('click', ev => {
  const li = ev.target.closest('li.item');
  if (!li) return;
  const id = Number(li.getAttribute('data-id'));
  const it = state.items.find(x => x.id === id);
  if (!it) return;
  it.done = !it.done;
  li.classList.toggle('done', it.done);
  updateCount();
  flashSaved();
  console.log(`toggle "${it.text}": ${it.done ? 'done' : 'open'}`);
});

document.getElementById('add').addEventListener('click', () => {
  const [text, tag] = SAMPLES[state.sample % SAMPLES.length];
  state.sample += 1;
  state.items.push({ id: state.next++, text, tag, done: false });
  render();
  flashSaved();
  console.log(`add "${text}" (${state.items.length} items)`);
});

document.getElementById('clear').addEventListener('click', () => {
  const before = state.items.length;
  state.items = state.items.filter(it => !it.done);
  render();
  flashSaved();
  console.log(`clear done: removed ${before - state.items.length}`);
});

render();
console.log(`app.js ready: ${state.items.length} items, readyState ${document.readyState}`);
