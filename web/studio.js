import {$, node} from './dom.js';
import {Editor} from './editor.js';
import {Inspector} from './inspection.js';
import {paintLevels, selectLevel} from './levels.js';
import {get, postJson} from './network.js';
import {Picture} from './picture.js';
import {bindTransfers} from './transfers.js';

const PHASE_TEXT = {idle: '等待版样', dirty: '有未校样修改', rendering: '正在生成', ready: '校样已就绪', error: '生成失败'};
let proof = null;
let editRevision = 0;
let renderSequence = 0;
let recipeSequence = 0;
let activeSample = null;
const editor = new Editor(() => {
  editRevision += 1;
  phase('dirty');
  showError('');
});
const picture = new Picture(point => inspector.inspect(point));
const inspector = new Inspector(point => picture.setMark(point), chooseLevel);

function phase(state) {
  $('status').dataset.phase = state;
  $('status').textContent = PHASE_TEXT[state];
}

function showError(message) {
  $('error').textContent = message;
  $('error').hidden = !message;
}

function chooseLevel(index) {
  selectLevel(index);
  inspector.level(index);
}

async function render() {
  if (!editor.draft) return;
  const request = ++renderSequence;
  const revision = editRevision;
  const draft = editor.read();
  phase('rendering');
  showError('');
  $('render').disabled = true;
  try {
    const payload = await postJson('proof', draft);
    if (request !== renderSequence) return;
    proof = payload;
    picture.show(proof);
    paintLevels(proof, chooseLevel);
    inspector.reset(proof);
    chooseLevel(0);
    for (const id of ['save-recipe', 'save-svg', 'save-png']) $(id).disabled = false;
    phase(revision === editRevision ? 'ready' : 'dirty');
  } catch (error) {
    if (request === renderSequence && revision === editRevision) {
      phase('error');
      showError(error.message);
    }
  } finally {
    if (request === renderSequence) $('render').disabled = false;
  }
}

function sampleSelection(id) {
  activeSample = id;
  for (const control of $('samples').children) {
    const selected = control.dataset.sample === id;
    control.setAttribute('aria-pressed', String(selected));
    control.lastElementChild.textContent = selected ? '•' : '';
  }
}

async function applyRecipe(recipe, sample) {
  editRevision += 1;
  sampleSelection(sample);
  editor.fill(recipe);
  await render();
}

async function loadSample(id) {
  const request = ++recipeSequence;
  try {
    const recipe = await get(`examples/${id}`);
    if (request === recipeSequence) await applyRecipe(recipe, id);
  } catch (error) {
    if (request === recipeSequence) showError(error.message);
  }
}

async function startup() {
  phase('idle');
  try {
    const samples = await get('examples');
    for (const sample of samples) {
      const control = node('button', {className: 'sample'});
      control.type = 'button';
      control.dataset.sample = sample.id;
      control.setAttribute('aria-pressed', String(sample.id === activeSample));
      const marker = node('span');
      marker.setAttribute('aria-hidden', 'true');
      control.append(node('strong', {text: sample.title}), node('small', {text: sample.description}), marker);
      control.addEventListener('click', () => loadSample(sample.id));
      $('samples').append(control);
    }
    if (samples.length && !editor.draft && recipeSequence === 0) await loadSample(samples[0].id);
  } catch (error) {
    phase('error');
    showError(error.message);
  }
}

$('editor').addEventListener('submit', event => {
  event.preventDefault();
  render();
});
bindTransfers(() => proof, () => {
  const request = ++recipeSequence;
  return {
    apply: recipe => request === recipeSequence && applyRecipe(recipe, null),
    error: message => {
      if (request === recipeSequence) showError(message);
    },
  };
}, showError);
startup();
