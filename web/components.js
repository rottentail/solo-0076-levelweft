import {$, node, numericField} from './dom.js';

const SOURCE_FIELDS = {
  ripple: {name: '涟漪', fields: {x: '中心横坐标', y: '中心纵坐标', amplitude: '振幅', frequency: '频率', twist: '横向相位变化', phase: '相位'}},
  ridge: {name: '山脊', fields: {x: '中心横坐标', y: '中心纵坐标', amplitude: '振幅', spread_x: '横向展宽', spread_y: '纵向展宽'}},
  slope: {name: '斜坡', fields: {dx: '横向斜率', dy: '纵向斜率', bias: '基准'}},
  wave: {name: '平面波', fields: {kx: '横向频率', ky: '纵向频率', amplitude: '振幅', phase: '相位'}},
};
const NEW_SOURCES = {
  ripple: {x: 0, y: 0, amplitude: 0.5, frequency: 1, twist: 0, phase: 0},
  ridge: {x: 0, y: 0, amplitude: 0.5, spread_x: 0.5, spread_y: 0.5},
  slope: {dx: 0.1, dy: 0, bias: 0},
  wave: {kx: 0.3, ky: 0.2, amplitude: 0.5, phase: 0},
};
const WINDOW_FIELDS = {x: '中心横坐标', y: '中心纵坐标', radius: '半径'};

export function makeAdds(editor, changed) {
  $('add-source').addEventListener('click', () => {
    const kind = $('source-kind').value;
    if (editor.draft.sources.length >= 8) return;
    editor.draft.sources.push({kind, ...NEW_SOURCES[kind]});
    editor.paintComponents({sources: editor.draft.sources.length - 1});
    changed();
  });
  $('add-window').addEventListener('click', () => {
    if (editor.draft.windows.length >= 6) return;
    editor.draft.windows.push({x: 0, y: 0, radius: 0.3});
    editor.paintComponents({windows: editor.draft.windows.length - 1});
    changed();
  });
}

function component(title, values, fields, open, remove, removable, changed) {
  const panel = node('details', {className: 'component'});
  panel.open = open;
  panel.append(node('summary', {text: title}));
  const form = node('div', {className: 'component-body'});
  for (const [key, caption] of Object.entries(fields)) {
    form.append(numericField(caption, values[key], value => {
      values[key] = value;
      changed();
    }));
  }
  const discard = node('button', {text: '移除'});
  discard.type = 'button';
  discard.disabled = !removable;
  discard.addEventListener('click', remove);
  form.append(discard);
  panel.append(form);
  return panel;
}

export function paintComponents(editor, focus, changed) {
  for (const [key, id, cap, minimum] of [['sources', 'source', 8, 1], ['windows', 'window', 6, 0]]) {
    const items = editor.draft[key];
    $(`${id}-count`).textContent = `${items.length} / ${cap}`;
    $(`add-${id}`).disabled = items.length >= cap;
    const children = items.map((item, index) => {
      const definition = key === 'sources' ? SOURCE_FIELDS[item.kind] : {name: '圆形留白窗', fields: WINDOW_FIELDS};
      return component(`${definition.name} ${index + 1}`, item, definition.fields, focus[key] === index, () => {
        items.splice(index, 1);
        editor.paintComponents({[key]: Math.min(index, items.length - 1)});
        changed();
      }, items.length > minimum, changed);
    });
    $(`${id}-editor`).replaceChildren(...children);
  }
}
