// Gera abertura.gif e social.png. Requer macOS, Google Chrome, ffmpeg e Node 22+.
// node docs/assets/fonte/gerar.mjs
import { execFileSync, spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const aqui = import.meta.dirname;
const saida = join(aqui, '..');
const tmp = mkdtempSync(join(tmpdir(), 'abertura-'));
const FPS = 15, DURACAO = 12.9;

const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
  '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${join(tmp, 'perfil')}`,
  '--hide-scrollbars', '--window-size=1280,640', `file://${join(aqui, 'abertura.html')}`,
]);
try {
  const porta = await new Promise((ok, erro) => {
    let texto = '';
    chrome.stderr.on('data', d => {
      texto += d;
      const achou = texto.match(/ws:\/\/127\.0\.0\.1:(\d+)/);
      if (achou) ok(achou[1]);
    });
    chrome.on('exit', () => erro(new Error(texto)));
  });
  let pagina;
  while (!pagina) {
    const abas = await (await fetch(`http://127.0.0.1:${porta}/json`)).json();
    pagina = abas.find(a => a.type === 'page' && a.url.startsWith('file:'));
  }
  const ws = new WebSocket(pagina.webSocketDebuggerUrl);
  await new Promise(ok => { ws.onopen = ok; });
  const espera = new Map();
  let id = 0;
  ws.onmessage = m => {
    const r = JSON.parse(m.data);
    espera.get(r.id)?.(r.result);
  };
  const cdp = (method, params = {}) => new Promise(ok => {
    espera.set(++id, ok);
    ws.send(JSON.stringify({ id, method, params }));
  });
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1280, height: 640, deviceScaleFactor: 1, mobile: false });
  await cdp('Runtime.evaluate', { expression: 'document.fonts.ready', awaitPromise: true });
  const foto = async (t, arquivo) => {
    await cdp('Runtime.evaluate', { expression: `seek(${t})` });
    const { data } = await cdp('Page.captureScreenshot', { format: 'png' });
    writeFileSync(arquivo, Buffer.from(data, 'base64'));
  };
  const total = Math.round(FPS * DURACAO);
  for (let i = 0; i < total; i++) await foto(i / FPS, join(tmp, `${String(i).padStart(4, '0')}.png`));
  await foto(11.5, join(saida, 'social.png'));
  ws.close();
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', `${FPS}`, '-i', join(tmp, '%04d.png'), '-vf',
    'split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
    join(saida, 'abertura.gif')]);
} finally {
  chrome.removeAllListeners('exit');
  const saiu = new Promise(ok => chrome.once('exit', ok));
  chrome.kill();
  await saiu;
  rmSync(tmp, { recursive: true, force: true, maxRetries: 5 });
}
