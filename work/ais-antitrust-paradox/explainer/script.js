const outcomes = {
  signal: {
    label: 'SHARE THE WARNING',
    title: 'Others can learn from the mistake.',
    copy: 'A test showing what failed and how to fix it can help other companies prevent the same problem. Each company still chooses when to release a model. The warning focuses on the safety issue while keeping future business plans and unnecessary private information confidential.'
  },
  test: {
    label: 'TEST TOGETHER',
    title: 'A neutral tester can keep details private.',
    copy: 'The tester can study full records and give each company the safety finding it needs, while keeping the full records private. Working together on a test can be useful. A separate promise to slow other work would need its own legal justification.'
  },
  pace: {
    label: 'AGREE TO SLOW DOWN',
    title: 'Now the rivals are limiting one another.',
    copy: 'They have promised to delay new models and limit the resources used to build them. That could keep better products, including safer ones, from reaching people. The article argues that a broad deal like this is likely unlawful. The exact outcome would depend on what the companies agreed to and why.'
  }
};

const result = document.getElementById('choice-result');
document.querySelectorAll('[data-choice]').forEach(button => {
  button.addEventListener('click', () => {
    document.querySelectorAll('[data-choice]').forEach(other => other.setAttribute('aria-pressed', String(other === button)));
    const item = outcomes[button.dataset.choice];
    result.replaceChildren();
    const grid = document.createElement('div');
    grid.className = 'result-grid';
    const label = document.createElement('span');
    label.className = 'result-label';
    label.textContent = item.label;
    const body = document.createElement('div');
    const heading = document.createElement('h3');
    heading.textContent = item.title;
    const paragraph = document.createElement('p');
    paragraph.textContent = item.copy;
    body.append(heading, paragraph);
    grid.append(label, body);
    result.append(grid);
  });
});

const tabs = [...document.querySelectorAll('[role="tab"]')];
function activateTab(tab, focus = false) {
  tabs.forEach(item => {
    const active = item === tab;
    item.setAttribute('aria-selected', String(active));
    item.tabIndex = active ? 0 : -1;
    document.getElementById(item.getAttribute('aria-controls')).hidden = !active;
  });
  if (focus) tab.focus();
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => activateTab(tab));
  tab.addEventListener('keydown', event => {
    let next;
    if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = tabs.length - 1;
    if (next !== undefined) { event.preventDefault(); activateTab(tabs[next], true); }
  });
});

const definitions = {
  agent: ['AI agent', 'An AI program that can take steps toward a goal, such as searching the web or using other tools.'],
  containment: ['Containment test', 'A check of whether the program stays in the test environment and follows the limits set for it.']
};
const dialog = document.getElementById('term-dialog');
document.querySelectorAll('[data-term]').forEach(button => button.addEventListener('click', () => {
  const [title, copy] = definitions[button.dataset.term];
  document.getElementById('term-title').textContent = title;
  document.getElementById('term-copy').textContent = copy;
  dialog.showModal();
}));
dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });

const progress = document.getElementById('reading-progress');
let ticking = false;
function updateProgress() {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  progress.style.width = `${scrollable > 0 ? Math.min(100, window.scrollY / scrollable * 100) : 100}%`;
  ticking = false;
}
window.addEventListener('scroll', () => {
  if (!ticking) { requestAnimationFrame(updateProgress); ticking = true; }
}, { passive: true });
window.addEventListener('resize', updateProgress);
updateProgress();
