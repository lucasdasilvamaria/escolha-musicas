// Escolha de músicas: site do grupo de música, protegido por um código de entrada.
// D1 (DB) guarda as escolhas e as edições; KV (PDFS) guarda as cifras enviadas pelo site.
const COLS = new Set(['cultos', 'musicas']);
const ID = /^[\w.-]{1,120}$/;
const DAY = 864e5, KEEP = 180 * DAY;
const enc = new TextEncoder();

const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function sign(env, msg) {
  const key = await crypto.subtle.importKey('raw', enc.encode('escolha-musicas:' + env.CODIGO), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return b64(await crypto.subtle.sign('HMAC', key, enc.encode(msg)));
}
function same(a, b) {
  if (a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}
async function authed(req, env) {
  const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)em=([^;]+)/);
  if (!m) return false;
  const [exp, sig] = m[1].split('.');
  if (!exp || !sig || !(+exp > Date.now())) return false;
  return same(sig, await sign(env, exp));
}
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function loginPage(msg = '') {
  return new Response(`<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Escolha de músicas</title><meta name="theme-color" content="#0f3b4c"><meta name="robots" content="noindex">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0f3b4c;color:#e9f4f7;font:16px/1.5 Outfit,system-ui,sans-serif;padding:20px}
form{width:min(380px,100%)}h1{font-size:34px;line-height:1.05;margin:0 0 8px;font-weight:800}p{color:#a9c6cf;margin:0 0 22px}
input{width:100%;padding:14px 16px;border-radius:12px;border:0;background:#ffffff1f;color:#fff;font:inherit;font-size:20px;letter-spacing:.05em}
input::placeholder{color:#a9c6cf;letter-spacing:0}button{width:100%;margin-top:12px;padding:14px;border:0;border-radius:12px;background:#ff7a45;color:#1b0d05;font:inherit;font-weight:700;font-size:18px;cursor:pointer}
.err{color:#ffb08f;min-height:1.5em;margin:10px 0 0}</style></head><body>
<form method="post" action="/entrar"><h1>Escolha de músicas</h1><p>Digite o código do grupo de música.</p>
<input name="codigo" type="password" autocomplete="current-password" placeholder="Código de entrada" required autofocus aria-label="Código de entrada">
<button type="submit">Entrar</button><p class="err" role="alert">${esc(msg)}</p></form></body></html>`,
    { status: msg ? 401 : 200, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
}

async function login(req, env) {
  const f = await req.formData().catch(() => null);
  const code = String(f?.get('codigo') || '').trim();
  if (!env.CODIGO || !same(code, String(env.CODIGO))) {
    await new Promise(r => setTimeout(r, 1200)); // freia tentativas
    return loginPage('Código errado. Tente de novo.');
  }
  const exp = String(Date.now() + KEEP);
  return new Response(null, { status: 303, headers: {
    location: '/', 'set-cookie': `em=${exp}.${await sign(env, exp)}; Path=/; Max-Age=${KEEP / 1000}; HttpOnly; Secure; SameSite=Lax` } });
}

async function api(req, env, url) {
  const p = url.pathname.split('/').filter(Boolean); // api, col|doc|blob, ...
  if (p[1] === 'col' && req.method === 'GET' && COLS.has(p[2])) {
    const { results } = await env.DB.prepare('SELECT id, data FROM docs WHERE col = ?').bind(p[2]).all();
    return json(results.map(r => ({ id: r.id, data: JSON.parse(r.data) })));
  }
  if (p[1] === 'doc' && COLS.has(p[2]) && ID.test(decodeURIComponent(p[3] || ''))) {
    const id = decodeURIComponent(p[3]);
    if (req.method === 'PUT') {
      const body = await req.text();
      if (body.length > 64000) return json({ error: 'grande demais' }, 413);
      let data; try { data = JSON.parse(body) } catch { return json({ error: 'json' }, 400) }
      if (!data || typeof data !== 'object' || Array.isArray(data)) return json({ error: 'json' }, 400);
      await env.DB.prepare('INSERT INTO docs (col, id, data, updated) VALUES (?, ?, ?, ?) ON CONFLICT(col, id) DO UPDATE SET data = excluded.data, updated = excluded.updated')
        .bind(p[2], id, JSON.stringify(data), Date.now()).run();
      return json({ ok: true });
    }
    if (req.method === 'DELETE') {
      await env.DB.prepare('DELETE FROM docs WHERE col = ? AND id = ?').bind(p[2], id).run();
      return json({ ok: true });
    }
  }
  if (p[1] === 'blob' && req.method === 'POST') {
    const buf = await req.arrayBuffer();
    if (buf.byteLength > 20e6) return json({ error: 'O PDF passa de 20 MB.' }, 413);
    if (new TextDecoder().decode(buf.slice(0, 5)) !== '%PDF-') return json({ error: 'Não é um PDF.' }, 415);
    const id = crypto.randomUUID();
    await env.PDFS.put(id, buf, { metadata: { type: 'application/pdf', at: Date.now() } });
    return json({ id, url: '/_blob/' + id });
  }
  return json({ error: 'não encontrado' }, 404);
}

// cria a tabela na primeira vez e traz as escolhas do app antigo (seed.json)
let ready = null;
function setup(env, url) {
  return ready ??= (async () => {
    await env.DB.prepare('CREATE TABLE IF NOT EXISTS docs (col TEXT NOT NULL, id TEXT NOT NULL, data TEXT NOT NULL, updated INTEGER NOT NULL, PRIMARY KEY (col, id))').run();
    const n = await env.DB.prepare('SELECT COUNT(*) AS n FROM docs').first('n');
    if (n) return;
    const r = await env.ASSETS.fetch(new Request(new URL('/seed.json', url)));
    if (!r.ok) return;
    const rows = await r.json();
    if (rows.length) await env.DB.batch(rows.map(x => env.DB.prepare('INSERT OR IGNORE INTO docs (col, id, data, updated) VALUES (?, ?, ?, ?)').bind(x.col, x.id, JSON.stringify(x.data), x.data.updated || Date.now())));
  })().catch(e => { ready = null; throw e });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === '/entrar' && req.method === 'POST') return login(req, env);
    if (url.pathname === '/sair') return new Response(null, { status: 303, headers: { location: '/', 'set-cookie': 'em=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax' } });
    if (url.pathname === '/manifest.webmanifest' || url.pathname === '/icon.png') return env.ASSETS.fetch(req);
    if (!(await authed(req, env))) {
      if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/_blob/')) return json({ error: 'entre de novo' }, 401);
      return loginPage();
    }
    if (url.pathname.startsWith('/api/')) { await setup(env, url); return api(req, env, url); }
    if (url.pathname.startsWith('/_blob/')) {
      const id = url.pathname.slice(7);
      if (!ID.test(id)) return new Response('não encontrado', { status: 404 });
      const obj = await env.PDFS.get(id, 'stream');
      if (obj) return new Response(obj, { headers: { 'content-type': 'application/pdf', 'cache-control': 'private, max-age=31536000, immutable' } });
      // cifras que vieram do app antigo ficam junto com o site
      return env.ASSETS.fetch(new Request(new URL('/uploads/' + id + '.pdf', url), req));
    }
    const res = await env.ASSETS.fetch(req);
    if (url.pathname.startsWith('/pdfs/')) { const r = new Response(res.body, res); r.headers.set('cache-control', 'private, max-age=86400'); return r }
    return res;
  }
};
