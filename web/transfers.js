import {$} from './dom.js';
import {post, postJson} from './network.js';

function download(blob, name) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = name;
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function bindTransfers(getProof, startImport, showError) {
  $('import-recipe').addEventListener('click', () => $('file-input').click());
  $('file-input').addEventListener('change', async event => {
    const [file] = event.target.files;
    event.target.value = '';
    if (!file) return;
    const transfer = startImport();
    try {
      if (file.size > 32768) throw new Error('配方文件超过 32 KiB。');
      const text = await file.text();
      // Submit the original text so the backend can reject duplicate fields.
      const recipe = await validateRaw(text);
      await transfer.apply(recipe);
    } catch (error) {
      transfer.error(error.message);
    }
  });
  $('save-recipe').addEventListener('click', () => {
    const proof = getProof();
    if (!proof) return;
    const blob = new Blob([JSON.stringify(proof.recipe, null, 2) + '\n'], {type: 'application/json'});
    download(blob, `levelweft-${proof.proof_id.slice(0, 12)}.json`);
  });
  for (const format of ['svg', 'png']) {
    const button = $(`save-${format}`);
    button.addEventListener('click', async () => {
      const proof = getProof();
      if (!proof) return;
      button.disabled = true;
      try {
        const response = await post(`print.${format}`, proof.recipe);
        if (response.headers.get('X-Levelweft-Proof') !== proof.proof_id) {
          throw new Error('下载的版号与此次校样不一致。');
        }
        download(await response.blob(), `levelweft-${proof.proof_id.slice(0, 12)}.${format}`);
      } catch (error) {
        showError(error.message);
      } finally {
        button.disabled = false;
      }
    });
  }
}

async function validateRaw(text) {
  const response = await fetch('/levelweft/api/recipe', {method: 'POST',
    headers: {'Content-Type': 'application/json'}, body: text});
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.message ?? '配方无法载入。');
  }
  return response.json();
}
