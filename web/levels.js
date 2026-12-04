import {$, concise, node, svgNode} from './dom.js';

function levelButton(level, index, onPick) {
  const button = node('button', {className: 'level-pick', text: concise(level.value, 7)});
  button.type = 'button';
  button.setAttribute('aria-pressed', 'false');
  button.setAttribute('aria-label', `检查等值级 ${level.value}`);
  const swatch = svgNode('svg', {viewBox: '0 0 17 8', 'aria-hidden': true});
  swatch.append(svgNode('line', {x1: 1, y1: 4, x2: 16, y2: 4, stroke: level.color,
    'stroke-width': Math.min(5, level.width), 'stroke-linecap': 'round'}));
  button.prepend(swatch);
  button.addEventListener('click', () => onPick(index));
  return button;
}

export function paintLevels(payload, onPick) {
  const rows = payload.levels.map((level, index) => {
    const row = node('tr');
    const label = node('td');
    label.append(levelButton(level, index, onPick));
    row.append(label);
    for (const value of [level.closed, level.open, level.window_ends, level.saddles,
      `${concise(level.paper_length_px, 1)} 像素`]) row.append(node('td', {text: value}));
    return row;
  });
  $('levels-body').replaceChildren(...rows);
  $('probe-level').replaceChildren(...payload.levels.map((level, index) => {
    const option = node('option', {text: level.value});
    option.value = index;
    return option;
  }));
  const {included, excluded, min, max} = payload.grid;
  const range = min === null ? '没有可用采样' : `${concise(min)} 至 ${concise(max)}`;
  $('grid-summary').textContent = `${included} 个格点 · ${excluded} 个遮罩 · ${range}`;
}

export function selectLevel(index) {
  $('probe-level').value = index;
  Array.from($('levels-body').rows).forEach((row, i) => {
    row.classList.toggle('selected', i === index);
    row.querySelector('button').setAttribute('aria-pressed', String(i === index));
  });
}
