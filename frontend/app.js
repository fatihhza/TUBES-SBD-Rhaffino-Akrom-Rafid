const $ = (s) => document.querySelector(s);
const state = { token: sessionStorage.getItem('token'), role: sessionStorage.getItem('role'), user: sessionStorage.getItem('user') };
const rupiah = (n) => 'Rp ' + Number(n).toLocaleString('id-ID');

function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) e.append(k instanceof Node ? k : document.createTextNode(k ?? ''));
  return e;
}

async function api(path, opts = {}) {
  const res = await fetch('/api' + path, {
    method: opts.method || 'GET',
    headers: { 'Content-Type': 'application/json', ...(state.token ? { Authorization: 'Bearer ' + state.token } : {}) },
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && state.token) { logout(); throw new Error('Sesi berakhir'); }
  if (!res.ok) throw new Error(data.error || 'Permintaan gagal');
  return data;
}

function qs(obj) {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(obj)) if (v !== '' && v != null) p.set(k, v);
  return p.toString();
}

function table(cols, rows) {
  return el('table', {},
    el('thead', {}, el('tr', {}, cols.map((c) => el('th', {}, c.label)))),
    el('tbody', {}, rows.map((r) => el('tr', {}, cols.map((c) => {
      const v = c.render ? c.render(r) : r[c.key];
      return el('td', { class: c.num ? 'num' : '' }, v);
    })))));
}

function pagedList({ load, cols, filtersBox }) {
  const box = el('div');
  const stack = [];
  let cursor = '';
  let next = null;
  const body = el('div');
  const prev = el('button', { class: 'ghost' }, '‹ Sebelumnya');
  const nxt = el('button', { class: 'ghost' }, 'Berikutnya ›');
  const info = el('span', { class: 'muted' });
  async function refresh() {
    try {
      const r = await load(cursor);
      next = r.next_cursor;
      body.replaceChildren(table(cols, r.data));
      info.textContent = `Halaman ${stack.length + 1} · ${r.data.length} baris`;
      prev.disabled = stack.length === 0;
      nxt.disabled = !next;
    } catch (e) { body.replaceChildren(el('p', { class: 'error' }, e.message)); }
  }
  prev.onclick = () => { cursor = stack.pop() ?? ''; refresh(); };
  nxt.onclick = () => { stack.push(cursor); cursor = next; refresh(); };
  box.append(body, el('div', { class: 'pager' }, prev, nxt, info));
  return { box, reset: () => { stack.length = 0; cursor = ''; return refresh(); }, refresh };
}

function formBox(fields, onSubmit, submitText) {
  const msg = el('p', { class: 'error' });
  const inputs = fields.map((f) => {
    const input = f.options
      ? el('select', { name: f.name }, f.options.map((o) => el('option', { value: o }, o)))
      : el('input', { name: f.name, type: f.type || 'text', placeholder: f.placeholder || '', required: true });
    return el('label', {}, f.label, input);
  });
  const form = el('form', { class: 'row', onsubmit: async (e) => {
    e.preventDefault(); msg.className = 'error'; msg.textContent = '';
    const body = Object.fromEntries(new FormData(form));
    try { const out = await onSubmit(body); msg.className = 'ok'; msg.textContent = out || 'Berhasil'; }
    catch (err) { msg.textContent = err.message; }
  } }, inputs, el('button', { type: 'submit' }, submitText));
  return el('div', {}, form, msg);
}

const views = {
  async tamu() {
    const canWrite = ['admin', 'resepsionis'].includes(state.role);
    const f = { nama: el('input', { placeholder: 'Nama diawali…' }), alamat: el('input', { placeholder: 'Alamat memuat…' }) };
    const list = pagedList({
      load: (c) => api('/tamu?' + qs({ nama: f.nama.value, alamat: f.alamat.value, cursor: c })),
      cols: [
        { label: 'ID', key: 'id_tamu' }, { label: 'Nama', key: 'nama_lengkap' }, { label: 'Alamat', key: 'alamat' },
        { label: 'Email', key: 'email' }, { label: 'Poin', key: 'poin_reward', num: true },
        { label: 'Aksi', render: (r) => el('span', { class: 'row' },
          el('button', { class: 'ghost', onclick: async () => { const d = await api('/tamu/' + r.id_tamu); alert(`Telepon: ${d.telepon}`); } }, 'Telepon'),
          canWrite ? el('button', { class: 'ghost', onclick: async () => {
            const nama = prompt('Nama baru', r.nama_lengkap); if (nama == null) return;
            try { await api('/tamu/' + r.id_tamu, { method: 'PUT', body: { nama_lengkap: nama, alamat: r.alamat, email: r.email } }); list.refresh(); } catch (e) { alert(e.message); }
          } }, 'Ubah') : '',
          state.role === 'admin' ? el('button', { class: 'ghost', onclick: async () => {
            if (!confirm('Hapus tamu ' + r.nama_lengkap + '?')) return;
            try { await api('/tamu/' + r.id_tamu, { method: 'DELETE' }); list.refresh(); } catch (e) { alert(e.message); }
          } }, 'Hapus') : '') },
      ],
    });
    const root = el('div', { class: 'card' }, el('h2', {}, 'Data Tamu'),
      el('div', { class: 'row' }, el('label', {}, 'Nama', f.nama), el('label', {}, 'Alamat', f.alamat),
        el('button', { onclick: () => list.reset() }, 'Cari')), list.box);
    if (canWrite) {
      root.prepend(el('div', { class: 'card' }, el('h2', {}, 'Tambah tamu'), formBox([
        { name: 'nama_lengkap', label: 'Nama' }, { name: 'alamat', label: 'Alamat' },
        { name: 'nomor_telepon', label: 'Telepon' }, { name: 'email', label: 'Email', type: 'email' },
      ], async (b) => { const r = await api('/tamu', { method: 'POST', body: b }); list.reset(); return `Tamu #${r.id_tamu} ditambahkan`; }, 'Simpan')));
    }
    await list.reset();
    return root;
  },

  async kamar() {
    const admin = state.role === 'admin';
    const f = { tipe: el('select', {}, ['', 'Standard', 'Superior', 'Deluxe', 'Suite', 'Presidential'].map((o) => el('option', { value: o }, o || 'Semua tipe'))),
      status: el('select', {}, ['', 'Tersedia', 'Terisi', 'Perawatan'].map((o) => el('option', { value: o }, o || 'Semua status'))) };
    const list = pagedList({
      load: (c) => api('/kamar?' + qs({ tipe: f.tipe.value, status: f.status.value, cursor: c })),
      cols: [
        { label: 'ID', key: 'id_kamar' }, { label: 'Nomor', key: 'nomor_kamar' }, { label: 'Tipe', key: 'tipe_kamar' },
        { label: 'Harga/malam', render: (r) => rupiah(r.harga_per_malam), num: true }, { label: 'Status', key: 'status_kamar' },
        { label: 'Total reservasi', key: 'total_reservasi', num: true },
        admin ? { label: 'Aksi', render: (r) => el('span', { class: 'row' },
          el('button', { class: 'ghost', onclick: async () => {
            const h = prompt('Harga per malam', r.harga_per_malam); if (h == null) return;
            try { await api('/kamar/' + r.id_kamar, { method: 'PUT', body: { ...r, harga_per_malam: Number(h) } }); list.refresh(); } catch (e) { alert(e.message); }
          } }, 'Ubah harga'),
          el('button', { class: 'ghost', onclick: async () => {
            if (!confirm('Hapus kamar ' + r.nomor_kamar + '?')) return;
            try { await api('/kamar/' + r.id_kamar, { method: 'DELETE' }); list.refresh(); } catch (e) { alert(e.message); }
          } }, 'Hapus')) } : { label: '', render: () => '' },
      ],
    });
    const root = el('div', { class: 'card' }, el('h2', {}, 'Data Kamar'),
      el('div', { class: 'row' }, f.tipe, f.status, el('button', { onclick: () => list.reset() }, 'Terapkan')), list.box);
    if (admin) {
      root.prepend(el('div', { class: 'card' }, el('h2', {}, 'Tambah kamar'), formBox([
        { name: 'nomor_kamar', label: 'Nomor (A-0101)' },
        { name: 'tipe_kamar', label: 'Tipe', options: ['Standard', 'Superior', 'Deluxe', 'Suite', 'Presidential'] },
        { name: 'harga_per_malam', label: 'Harga/malam', type: 'number' },
      ], async (b) => { const r = await api('/kamar', { method: 'POST', body: { ...b, harga_per_malam: Number(b.harga_per_malam) } }); list.reset(); return `Kamar #${r.id_kamar} ditambahkan`; }, 'Simpan')));
    }
    await list.reset();
    return root;
  },

  async reservasi() {
    const canWrite = ['admin', 'resepsionis'].includes(state.role);
    const f = {
      status: el('select', {}, ['', 'Dipesan', 'Check-in', 'Selesai', 'Dibatalkan'].map((o) => el('option', { value: o }, o || 'Semua status'))),
      id_tamu: el('input', { type: 'number', placeholder: 'ID tamu' }), dari: el('input', { type: 'date' }), sampai: el('input', { type: 'date' }),
    };
    const list = pagedList({
      load: (c) => api('/reservasi?' + qs({ status: f.status.value, id_tamu: f.id_tamu.value, dari: f.dari.value, sampai: f.sampai.value, cursor: c })),
      cols: [
        { label: 'ID', key: 'id_reservasi' }, { label: 'Tamu', render: (r) => `${r.nama_lengkap} (#${r.id_tamu})` },
        { label: 'Kamar', key: 'nomor_kamar' }, { label: 'Check-in', key: 'tanggal_checkin' }, { label: 'Check-out', key: 'tanggal_checkout' },
        { label: 'Total', render: (r) => rupiah(r.total_biaya), num: true }, { label: 'Status', key: 'status_reservasi' },
        canWrite ? { label: 'Aksi', render: (r) => r.status_reservasi === 'Dipesan' ? el('button', { class: 'ghost', onclick: async () => {
          if (!confirm('Batalkan reservasi #' + r.id_reservasi + '?')) return;
          try { await api(`/reservasi/${r.id_reservasi}/status`, { method: 'PATCH', body: { status_reservasi: 'Dibatalkan' } }); list.refresh(); } catch (e) { alert(e.message); }
        } }, 'Batalkan') : '' } : { label: '', render: () => '' },
      ],
    });
    const root = el('div', { class: 'card' }, el('h2', {}, 'Pencarian Reservasi (1 juta baris, paginasi)'),
      el('div', { class: 'row' }, el('label', {}, 'Status', f.status), el('label', {}, 'ID tamu', f.id_tamu),
        el('label', {}, 'Check-in dari', f.dari), el('label', {}, 'sampai', f.sampai), el('button', { onclick: () => list.reset() }, 'Cari')), list.box);
    if (canWrite) {
      root.prepend(el('div', { class: 'card' }, el('h2', {}, 'Buat reservasi + pembayaran (satu transaksi)'), formBox([
        { name: 'id_tamu', label: 'ID tamu', type: 'number' }, { name: 'id_kamar', label: 'ID kamar', type: 'number' },
        { name: 'tanggal_checkin', label: 'Check-in', type: 'date' }, { name: 'tanggal_checkout', label: 'Check-out', type: 'date' },
        { name: 'metode_pembayaran', label: 'Metode', options: ['Transfer Bank', 'Kartu Kredit', 'Tunai', 'E-Wallet', 'Poin Reward'] },
      ], async (b) => {
        const r = await api('/reservasi', { method: 'POST', body: b });
        list.reset();
        return `Reservasi #${r.id_reservasi} dan pembayaran #${r.id_pembayaran} tercatat, total ${rupiah(r.total_biaya)}`;
      }, 'Pesan')));
    }
    await list.reset();
    return root;
  },

  async laporan() {
    const tahun = el('select', {}, [2022, 2023, 2024, 2025, 2026, 2027].map((y) => el('option', { value: y, selected: y === 2025 }, y)));
    const metode = el('select', {}, ['', 'Transfer Bank', 'Kartu Kredit', 'Tunai', 'E-Wallet', 'Poin Reward'].map((o) => el('option', { value: o }, o || 'Semua metode')));
    const out = el('div');
    const top = el('div');
    async function load() {
      try {
        const r = await api('/laporan/pendapatan?' + qs({ tahun: tahun.value, metode: metode.value }));
        const max = Math.max(...r.data.map((d) => d.total_pendapatan), 1);
        out.replaceChildren(table([
          { label: 'Bulan', key: 'bulan' }, { label: 'Transaksi', key: 'jumlah_transaksi', num: true },
          { label: 'Pendapatan', render: (d) => rupiah(d.total_pendapatan), num: true },
          { label: '', render: (d) => el('div', { class: 'bar', style: `width:${Math.round(d.total_pendapatan / max * 160)}px` }) },
        ], r.data));
      } catch (e) { out.replaceChildren(el('p', { class: 'error' }, e.message)); }
    }
    async function loadTop() {
      try {
        const r = await api('/laporan/top-tamu?limit=10');
        top.replaceChildren(table([{ label: '#', render: (d) => r.data.indexOf(d) + 1 }, { label: 'Tamu', key: 'nama_lengkap' }, { label: 'Reservasi', key: 'jumlah_reservasi', num: true }], r.data));
      } catch (e) { top.replaceChildren(el('p', { class: 'error' }, e.message)); }
    }
    await Promise.all([load(), loadTop()]);
    return el('div', { class: 'grid2' },
      el('div', { class: 'card' }, el('h2', {}, 'Pendapatan per bulan'), el('div', { class: 'row' }, tahun, metode, el('button', { onclick: load }, 'Tampilkan')), out),
      el('div', { class: 'card' }, el('h2', {}, '10 tamu dengan reservasi terbanyak'), top));
  },
};

const menu = { admin: ['tamu', 'kamar', 'reservasi', 'laporan'], resepsionis: ['tamu', 'kamar', 'reservasi'], manajer: ['tamu', 'kamar', 'reservasi', 'laporan'] };
const labels = { tamu: 'Tamu', kamar: 'Kamar', reservasi: 'Reservasi', laporan: 'Laporan' };

async function show(name) {
  document.querySelectorAll('#nav button').forEach((b) => b.classList.toggle('on', b.dataset.v === name));
  $('#main').replaceChildren(el('p', { class: 'muted' }, 'Memuat…'));
  $('#main').replaceChildren(await views[name]());
}

function enter() {
  $('#login-view').hidden = true; $('#app-view').hidden = false;
  $('#who').textContent = `${state.user} · ${state.role}`;
  $('#nav').replaceChildren(...menu[state.role].map((v) => el('button', { 'data-v': v, onclick: () => show(v) }, labels[v])));
  show(menu[state.role][0]);
}

function logout() {
  sessionStorage.clear(); state.token = null;
  $('#app-view').hidden = true; $('#login-view').hidden = false;
}

$('#logout').onclick = logout;
$('#login-form').onsubmit = async (e) => {
  e.preventDefault();
  $('#login-error').textContent = '';
  try {
    const r = await api('/login', { method: 'POST', body: Object.fromEntries(new FormData(e.target)) });
    Object.assign(state, { token: r.token, role: r.role, user: r.username });
    sessionStorage.setItem('token', r.token); sessionStorage.setItem('role', r.role); sessionStorage.setItem('user', r.username);
    enter();
  } catch (err) { $('#login-error').textContent = err.message; }
};
if (state.token) enter();
