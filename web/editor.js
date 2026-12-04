import {$} from './dom.js';
import {makeAdds, paintComponents} from './components.js';

const VECTORS = ['bounds', 'grid', 'thresholds', 'sheet', 'view'];
const COLORS = ['paper', 'light', 'dark'];

function numbers(text) {
  const clean = text.trim();
  if (!clean) return [];
  return clean.split(/[\s,，]+/).map(value => (/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(value) ? Number(value) : null));
}

export class Editor {
  constructor(changed) {
    this.changed = changed;
    for (const id of ['title', ...VECTORS, ...COLORS, 'ink-width', 'accent-every']) {
      $(id).addEventListener('input', changed);
    }
    $('reset-view').addEventListener('click', () => {
      if ($('view').value !== '') {
        $('view').value = '';
        changed();
      }
    });
    makeAdds(this, changed);
  }

  fill(recipe) {
    this.draft = structuredClone(recipe);
    $('title').value = recipe.title;
    for (const key of VECTORS) $(key).value = recipe[key]?.join(', ') ?? '';
    for (const color of COLORS) $(color).value = recipe.ink[color];
    $('ink-width').value = recipe.ink.width;
    $('accent-every').value = recipe.ink.accent_every;
    this.paintComponents({});
  }

  paintComponents(focus) {
    paintComponents(this, focus, this.changed);
  }

  read() {
    const draft = structuredClone(this.draft);
    draft.title = $('title').value;
    for (const key of VECTORS) draft[key] = numbers($(key).value);
    if (!draft.view.length) draft.view = null;
    for (const color of COLORS) draft.ink[color] = $(color).value;
    draft.ink.width = $('ink-width').valueAsNumber;
    draft.ink.accent_every = $('accent-every').valueAsNumber;
    return draft;
  }
}
