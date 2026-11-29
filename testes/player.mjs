// Teste do player no navegador (Playwright/Chromium): troca clima e ferramenta, confere o vídeo carregado e a música tocando.
// Uso: node testes/player.mjs <url-do-player>   (ex.: http://127.0.0.1:18767/player/) · precisa do pacote playwright.
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const URL = process.argv[2] || 'http://127.0.0.1:18767/player/';
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
let falhou = 0; const ok = (n, c) => { console.log((c ? 'ok    ' : 'FALHOU ') + n); if (!c) falhou++; };
const st = () => p.evaluate(() => ({ src: document.getElementById('v').currentSrc.split('/').pop(), rs: document.getElementById('v').readyState }));
await p.goto(URL); await p.waitForTimeout(1500);
let s = await st(); ok('abre com Foco · Kling e o vídeo carrega (' + s.src + ')', s.src.startsWith('foco-kling') && s.rs >= 2);
await p.click('[data-ferr=agnes]'); await p.click('[data-clima=relaxar]'); await p.waitForTimeout(1500);
s = await st(); ok('troca para Relaxar · Agnes (' + s.src + ')', s.src.startsWith('relaxar-agnes') && s.rs >= 2);
await p.click('#play'); await p.waitForTimeout(1500);
ok('a música toca', await p.evaluate(() => !document.getElementById('a').paused && document.getElementById('a').currentTime > 0));
await b.close(); process.exitCode = falhou ? 1 : 0;
