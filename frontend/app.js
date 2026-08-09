'use strict';

const promptEl    = document.getElementById('prompt');
const charCount   = document.getElementById('char-count');
const genBtn      = document.getElementById('generate-btn');
const output      = document.getElementById('output');
const lyricsDiv   = document.getElementById('lyrics-output');
const errorDiv    = document.getElementById('error-msg');
const copyBtn     = document.getElementById('copy-btn');
const pronunBtn   = document.getElementById('pronun-btn');
const pronunSec   = document.getElementById('pronun-section');
const pronunDiv   = document.getElementById('pronun-output');

let controller = null;
let pronunLoaded = false;   // true once pronunciation has been fetched
let pronunVisible = false;  // current toggle state

promptEl.addEventListener('input', () => {
  charCount.textContent = promptEl.value.length;
});

promptEl.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') generateLyrics();
});

function setExample(btn) {
  promptEl.value = btn.textContent.trim();
  charCount.textContent = promptEl.value.length;
  promptEl.focus();
}

function showError(msg) {
  errorDiv.textContent = msg;
  errorDiv.classList.remove('hidden');
}

function clearOutput() {
  output.classList.add('hidden');
  lyricsDiv.innerHTML = '';
  errorDiv.classList.add('hidden');
  // reset pronunciation state
  pronunDiv.innerHTML = '';
  pronunSec.classList.add('hidden');
  pronunBtn.textContent = 'Show English Pronunciation';
  pronunBtn.disabled = false;
  pronunLoaded = false;
  pronunVisible = false;
}

async function copyLyrics() {
  await navigator.clipboard.writeText(lyricsDiv.innerText.trim());
  copyBtn.textContent = 'Copied!';
  setTimeout(() => copyBtn.textContent = 'Copy', 2000);
}

function renderText(el, text, streaming) {
  const escaped = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  const withLabels = escaped.replace(
    /\[([^\]]+)\]/g,
    '<span class="section-label">[$1]</span>'
  );

  el.innerHTML = withLabels + (streaming ? '▌' : '');
}

async function streamInto(el, url, body) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });

  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let buf = '';
  let text = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buf += dec.decode(value, { stream: true });
    const parts = buf.split('\n\n');
    buf = parts.pop() || '';

    for (const part of parts) {
      if (!part.startsWith('data: ')) continue;
      try {
        const e = JSON.parse(part.slice(6));
        if (e.type === 'chunk') {
          text += e.text;
          renderText(el, text, true);
        } else if (e.type === 'done') {
          renderText(el, text, false);
        } else if (e.type === 'error') {
          throw new Error(e.message);
        }
      } catch (err) {
        if (err instanceof SyntaxError) continue;
        throw err;
      }
    }
  }

  return text;
}

async function generateLyrics() {
  const prompt = promptEl.value.trim();
  if (!prompt) { showError('Please enter a description.'); return; }

  if (controller) controller.abort();
  controller = new AbortController();

  // reset everything
  errorDiv.classList.add('hidden');
  output.classList.remove('hidden');
  lyricsDiv.innerHTML = 'Generating...';
  pronunDiv.innerHTML = '';
  pronunSec.classList.add('hidden');
  pronunBtn.textContent = 'Show English Pronunciation';
  pronunBtn.disabled = true;
  pronunLoaded = false;
  pronunVisible = false;

  genBtn.disabled = true;
  genBtn.textContent = 'Generating...';

  try {
    await streamInto(lyricsDiv, '/api/generate', { prompt });
  } catch (err) {
    if (err.name === 'AbortError') return;
    showError(err.message || 'Something went wrong.');
    output.classList.add('hidden');
  } finally {
    genBtn.disabled = false;
    genBtn.textContent = 'Generate Lyrics';
    pronunBtn.disabled = false;
    controller = null;
  }
}

async function applyFollowup() {
  const instruction = document.getElementById('followup-input').value.trim();
  if (!instruction) return;

  const lyrics = lyricsDiv.innerText.trim();
  if (!lyrics) return;

  const followupBtn = document.getElementById('followup-btn');
  followupBtn.disabled = true;
  followupBtn.textContent = 'Applying...';

  // reset pronunciation since lyrics will change
  pronunDiv.innerHTML = '';
  pronunSec.classList.add('hidden');
  pronunBtn.textContent = 'Show English Pronunciation';
  pronunBtn.disabled = true;
  pronunLoaded = false;
  pronunVisible = false;

  lyricsDiv.innerHTML = 'Updating...';

  try {
    await streamInto(lyricsDiv, '/api/followup', { lyrics, instruction });
    document.getElementById('followup-input').value = '';
  } catch (err) {
    showError(err.message || 'Failed to apply change.');
  } finally {
    followupBtn.disabled = false;
    followupBtn.textContent = 'Apply';
    pronunBtn.disabled = false;
  }
}

async function togglePronunciation() {
  // If already loaded, just toggle visibility
  if (pronunLoaded) {
    pronunVisible = !pronunVisible;
    pronunSec.classList.toggle('hidden', !pronunVisible);
    pronunBtn.textContent = pronunVisible ? 'Hide English Pronunciation' : 'Show English Pronunciation';
    return;
  }

  // First time — fetch it
  const lyrics = lyricsDiv.innerText.trim();
  if (!lyrics) return;

  pronunBtn.disabled = true;
  pronunBtn.textContent = 'Loading...';
  pronunSec.classList.remove('hidden');
  pronunDiv.innerHTML = 'Generating pronunciation...';

  try {
    await streamInto(pronunDiv, '/api/pronounce', { lyrics });
    pronunLoaded = true;
    pronunVisible = true;
    pronunBtn.textContent = 'Hide English Pronunciation';
  } catch (err) {
    pronunDiv.innerHTML = 'Failed to load pronunciation.';
    pronunBtn.textContent = 'Show English Pronunciation';
  } finally {
    pronunBtn.disabled = false;
  }
}
