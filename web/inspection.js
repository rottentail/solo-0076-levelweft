import {$, concise, node} from './dom.js';
import {postJson} from './network.js';

const CELL_STATES = {masked: '遮罩格', uniform: '同侧格', crossing: '普通交叉格', saddle: '鞍格'};
const EDGE_LABELS = ['上', '右', '下', '左'];
const CORNERS = ['左上', '右上', '右下', '左下'];

function measure(data) {
  const layout = node('dl', {className: 'reading'});
  const pairs = data.pairs.map(p => p.map(index => EDGE_LABELS[index]).join('—')).join('、');
  for (const [label, value] of [
    ['格号（列，行）', data.cell.join(', ')], ['等值级', concise(data.threshold, 7)],
    ['解析场值', concise(data.analytic, 5)], ['格内插值', concise(data.interpolated, 5)],
    ['格边相连', pairs || '—'], ['鞍格判别量', concise(data.determinant, 7)],
  ]) layout.append(node('dt', {text: label}), node('dd', {text: value}));
  const corners = node('ul', {className: 'corner-grid'});
  for (const i of [0, 1, 3, 2]) {
    const value = data.corners[i];
    const item = node('li', {className: value === null ? 'missing' : '', text: `${CORNERS[i]} ${concise(value, 4)}`});
    corners.append(item);
  }
  return [node('h3', {text: CELL_STATES[data.state]}), layout, corners];
}

export class Inspector {
  #request = null;
  #proof = null;
  #point = null;
  #level = 0;

  constructor(mark, changeLevel) {
    this.mark = mark;
    $('probe-form').addEventListener('submit', event => {
      event.preventDefault();
      this.inspect([$('probe-x').valueAsNumber, $('probe-y').valueAsNumber]);
    });
    $('probe-level').addEventListener('change', () => changeLevel(Number($('probe-level').value)));
  }

  reset(proof) {
    this.#request?.abort();
    this.#request = null;
    this.#proof = proof;
    this.#level = 0;
    this.#point = null;
    $('probe-x').value = $('probe-y').value = '';
    $('probe').disabled = $('probe-level').disabled = false;
    $('probe-reading').replaceChildren(node('p', {className: 'hint', text: '尚未取点。'}));
  }

  level(index) {
    this.#level = index;
    if (this.#point) this.inspect(this.#point);
  }

  async inspect(point) {
    if (!this.#proof) return;
    this.#request?.abort();
    const controller = new AbortController();
    this.#request = controller;
    this.#point = point;
    $('probe-x').value = Number.isFinite(point[0]) ? concise(point[0], 7) : '';
    $('probe-y').value = Number.isFinite(point[1]) ? concise(point[1], 7) : '';
    $('probe-reading').replaceChildren(node('p', {className: 'hint', text: '读取本次取点…'}));
    this.mark(null);
    try {
      const payload = await postJson('probe', {recipe: this.#proof.recipe,
        probe: {point, threshold_index: this.#level}}, controller.signal);
      if (this.#request !== controller || payload.proof_id !== this.#proof.proof_id) return;
      $('probe-reading').replaceChildren(...measure(payload));
      this.mark(payload.point);
    } catch (error) {
      if (error.name !== 'AbortError' && this.#request === controller) {
        $('probe-reading').replaceChildren(node('p', {className: 'error', text: error.message}));
      }
    }
  }
}
