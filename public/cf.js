// Liga o app às rotas do próprio site (no lugar do Claude).
(() => {
  const subs = {};
  async function pull(c) {
    const r = await fetch('/api/col/' + c, { cache: 'no-store' });
    if (r.status === 401) { location.reload(); return }
    if (!r.ok) throw new Error('ler');
    const list = await r.json();
    const snap = { docs: list.map(x => ({ id: x.id, data: () => x.data })) };
    (subs[c] || []).forEach(f => f(snap));
  }
  const pullAll = () => Object.keys(subs).forEach(c => pull(c).catch(() => {}));
  setInterval(() => { if (!document.hidden) pullAll() }, 15000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) pullAll() });
  const db = {
    collection: c => ({ onSnapshot(f, err) { (subs[c] = subs[c] || []).push(f); pull(c).catch(e => err && err(e)); return () => {} } }),
    doc: path => {
      const [c, id] = path.split('/'); const u = '/api/doc/' + c + '/' + encodeURIComponent(id);
      return {
        async set(d) { const r = await fetch(u, { method: 'PUT', headers: { 'content-type': 'application/json' }, body: JSON.stringify(d) }); if (r.status === 401) location.reload(); if (!r.ok) throw new Error('salvar'); pull(c).catch(() => {}) },
        async delete() { await fetch(u, { method: 'DELETE' }); pull(c).catch(() => {}) }
      };
    }
  };
  const assets = {
    async upload(b) { const r = await fetch('/api/blob', { method: 'POST', headers: { 'content-type': 'application/pdf' }, body: b }); if (!r.ok) throw new Error('enviar'); return r.json() }
  };
  const downloads = {
    async save({ filename, data }) {
      const blob = data instanceof Blob ? data : new Blob([data], { type: 'application/pdf' });
      const file = new File([blob], filename, { type: 'application/pdf' });
      // no celular, abre o menu de compartilhar (salvar em Arquivos, mandar no WhatsApp...)
      if (matchMedia('(pointer:coarse)').matches && navigator.canShare?.({ files: [file] })) {
        try { await navigator.share({ files: [file], title: filename }); return { status: 'saved' } } catch (e) { if (e?.name === 'AbortError') return { status: 'saved' } }
      }
      const u = URL.createObjectURL(blob); const a = document.createElement('a');
      a.href = u; a.download = filename; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(u), 30000); return { status: 'saved' };
    }
  };
  window.claude = { use: async k => ({ db, assets, downloads })[k] || null };
})();
