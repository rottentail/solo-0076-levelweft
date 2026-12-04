export const $ = id => document.getElementById(id);

export function node(tag, options = {}) {
  const result = document.createElement(tag);
  if (options.className) result.className = options.className;
  if (options.text !== undefined) result.textContent = options.text;
  return result;
}

export function svgNode(tag, fields) {
  const result = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [key, value] of Object.entries(fields)) result.setAttribute(key, String(value));
  return result;
}

export function numericField(label, value, change) {
  const row = node('label', {text: label});
  const input = node('input');
  input.type = 'number';
  input.step = 'any';
  input.value = value;
  input.addEventListener('input', () => change(input.value === '' ? null : input.valueAsNumber));
  row.append(input);
  return row;
}

export function concise(value, decimals = 3) {
  return value === null ? '—' : String(Number(value.toFixed(decimals)));
}
