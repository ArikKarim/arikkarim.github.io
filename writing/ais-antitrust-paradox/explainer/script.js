const outcomes = {
  signal: {
    label: 'TECHNICAL INFORMATION',
    title: 'Share the warning. Keep release decisions independent.',
    copy: 'A reproducible failure and a fix help rivals prevent the same mistake. The article argues that this kind of technical exchange can advance safety without a commitment about when anyone releases a model. The details still matter: avoid commercial plans and unnecessary sensitive data.'
  },
  test: {
    label: 'JOINT RESEARCH',
    title: 'A useful collaboration, with a boundary.',
    copy: 'A neutral evaluator can review full records while limiting what competitors see. Joint testing can be legitimate, but a separate promise to limit each lab's independent development needs its own justification. Even a short model-specific hold depends on its necessity and effects.'
  },
  pace: {
    label: 'RECIPROCAL RESTRAINT',
    title: 'The safety purpose does not settle the antitrust question.',
    copy: 'The labs have agreed to restrict future models and training resources. That can reduce innovation, including the development of safer alternatives. The note argues broad pacing is likely unlawful; a court would examine the agreement, its connection to any genuine collaboration, and its competitive effects.'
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
  agent: ['AI agent', 'AI software that can take a series of actions toward a goal, often by using tools such as a browser or code.'],
  containment: ['Containment test', 'A test of whether a system remains within its assigned technical limits instead of reaching systems or data outside them.']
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

