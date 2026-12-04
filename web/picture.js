import {$, concise} from './dom.js';

export class Picture {
  #objectUrl = null;
  #proof = null;

  constructor(inspect) {
    $('proof-image').addEventListener('click', event => {
      const point = this.fromClick(event);
      if (point) inspect(point);
    });
  }

  show(proof) {
    const previous = this.#objectUrl;
    this.#proof = proof;
    this.#objectUrl = URL.createObjectURL(new Blob([proof.svg], {type: 'image/svg+xml'}));
    $('proof-image').src = this.#objectUrl;
    if (previous) URL.revokeObjectURL(previous);
    const [width, height] = proof.recipe.sheet;
    $('marker-layer').setAttribute('viewBox', `0 0 ${width} ${height}`);
    $('picture').hidden = false;
    $('placeholder').hidden = true;
    $('current-title').textContent = proof.recipe.title;
    $('proof-image').alt = `${proof.recipe.title}，等值线图版`;
    $('proof-detail').textContent = `${width} × ${height} 像素 · ${proof.recipe.grid.join(' × ')} 格点 · ${proof.levels.length} 级`;
    $('proof-id').textContent = `版号 ${proof.proof_id.slice(0, 12)}`;
    $('proof-id').title = proof.proof_id;
    $('view-summary').textContent = `${proof.recipe.view ? '局部取景' : '全幅'} [${proof.projection.view.map(n => concise(n)).join(', ')}]`;
    this.setMark(null);
  }

  fromClick(event) {
    if (!this.#proof || !$('proof-image').complete || !$('proof-image').naturalWidth) return null;
    const box = $('proof-image').getBoundingClientRect();
    const [width, height] = this.#proof.recipe.sheet;
    const px = (event.clientX - box.left) * width / box.width;
    const py = (event.clientY - box.top) * height / box.height;
    const {view, aperture, scale} = this.#proof.projection;
    if (px < aperture[0] || py < aperture[1] || px > aperture[2] || py > aperture[3]) return null;
    return [Math.min(view[2], view[0] + (px - aperture[0]) / scale),
      Math.min(view[3], view[1] + (py - aperture[1]) / scale)];
  }

  setMark(point) {
    if (point === null) {
      $('marker').setAttribute('hidden', '');
      return;
    }
    const {view, aperture, scale} = this.#proof.projection;
    const x = aperture[0] + (point[0] - view[0]) * scale;
    const y = aperture[1] + (point[1] - view[1]) * scale;
    $('marker').setAttribute('transform', `translate(${x} ${y})`);
    $('marker').removeAttribute('hidden');
  }
}
