const path = require('path');
const crypto = require('crypto');
const express = require('express');
const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');

const {
  PORT = 3000,
  JWT_SECRET,
  HOTEL_AES_KEY,
  DB_HOST = '127.0.0.1',
  DB_PORT = 3306,
  DB_USER = 'app_hotel',
  DB_PASSWORD,
  DB_NAME = 'hotel',
  DB_SOCKET,
  POOL_SIZE = 20,
  LAPORAN_CACHE_TTL_MS: CACHE_RAW = 0,
} = process.env;

if (!JWT_SECRET || !HOTEL_AES_KEY || DB_PASSWORD === undefined) {
  console.error('Wajib mengisi JWT_SECRET, HOTEL_AES_KEY, dan DB_PASSWORD lewat environment variable.');
  process.exit(1);
}

const LAPORAN_CACHE_TTL_MS = +CACHE_RAW || 0;
const poolCfg = {
  user: DB_USER,
  password: DB_PASSWORD,
  database: DB_NAME,
  connectionLimit: +POOL_SIZE,
  queueLimit: 0,
  waitForConnections: true,
  dateStrings: true,
  decimalNumbers: true,
  allowPublicKeyRetrieval: true,
};
if (DB_SOCKET) poolCfg.socketPath = DB_SOCKET;
else { poolCfg.host = DB_HOST; poolCfg.port = +DB_PORT; }
const pool = mysql.createPool(poolCfg);
pool.pool.on('connection', (c) => c.query("SET SESSION block_encryption_mode='aes-256-cbc'"));

const METODE = ['Transfer Bank', 'Kartu Kredit', 'Tunai', 'E-Wallet', 'Poin Reward'];
const STATUS_RES = ['Dipesan', 'Check-in', 'Selesai', 'Dibatalkan'];
const TIPE = ['Standard', 'Superior', 'Deluxe', 'Suite', 'Presidential'];
const STATUS_KAMAR = ['Tersedia', 'Terisi', 'Perawatan'];
const DUMMY_HASH = bcrypt.hashSync('dummy-password', 10);

const app = express();
app.use(express.json({ limit: '50kb' }));
app.use(express.static(path.join(__dirname, '..', 'frontend')));

const wrap = (fn) => (req, res) => fn(req, res).catch((e) => {
  if (e.status) return res.status(e.status).json({ error: e.message });
  console.error(e);
  res.status(500).json({ error: 'Terjadi kesalahan pada server' });
});
const fail = (status, message) => Object.assign(new Error(message), { status });

function auth(...roles) {
  return (req, res, next) => {
    const h = req.headers.authorization || '';
    try {
      req.user = jwt.verify(h.replace(/^Bearer /, ''), JWT_SECRET);
    } catch {
      return res.status(401).json({ error: 'Token tidak valid atau kedaluwarsa' });
    }
    if (roles.length && !roles.includes(req.user.role)) {
      return res.status(403).json({ error: 'Role tidak memiliki akses' });
    }
    next();
  };
}

const toInt = (v, def, min, max) => {
  const n = Number.parseInt(v, 10);
  if (Number.isNaN(n)) return def;
  return Math.min(Math.max(n, min), max);
};
const isDate = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s || '') && !Number.isNaN(Date.parse(s));
const likeEscape = (s) => s.replace(/[\\%_]/g, '\\$&');

async function withTx(user, fn) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const conn = await pool.getConnection();
    try {
      await conn.query('SET @app_user = ?', [user]);
      await conn.beginTransaction();
      const out = await fn(conn);
      await conn.commit();
      return out;
    } catch (e) {
      await conn.rollback().catch(() => {});
      if (e.errno === 1213 && attempt < 2) continue;
      throw e;
    } finally {
      conn.release();
    }
  }
}

app.get('/api/health', wrap(async (req, res) => {
  await pool.query('SELECT 1');
  res.json({ status: 'ok' });
}));

app.post('/api/login', wrap(async (req, res) => {
  const { username, password } = req.body || {};
  if (typeof username !== 'string' || typeof password !== 'string' || !username || username.length > 50) {
    throw fail(400, 'username dan password wajib diisi');
  }
  const [rows] = await pool.execute(
    'SELECT id_pengguna, username, password_hash, role FROM pengguna WHERE username = ? AND aktif = 1', [username]);
  const u = rows[0];
  const ok = await bcrypt.compare(password, u ? u.password_hash : DUMMY_HASH);
  if (!u || !ok) throw fail(401, 'Username atau password salah');
  const token = jwt.sign({ id: u.id_pengguna, username: u.username, role: u.role }, JWT_SECRET, { expiresIn: '8h' });
  res.json({ token, username: u.username, role: u.role });
}));

app.get('/api/me', auth(), (req, res) => res.json(req.user));

app.get('/api/tamu', auth(), wrap(async (req, res) => {
  const limit = toInt(req.query.limit, 20, 1, 100);
  const cursor = toInt(req.query.cursor, 0, 0, 2 ** 31 - 1);
  const where = ['id_tamu > ?'];
  const params = [cursor];
  if (req.query.nama) { where.push('nama_lengkap LIKE ?'); params.push(`${likeEscape(String(req.query.nama))}%`); }
  if (req.query.alamat) { where.push('alamat LIKE ?'); params.push(`%${likeEscape(String(req.query.alamat))}%`); }
  const [rows] = await pool.query(
    `SELECT id_tamu, nama_lengkap, alamat, email, tanggal_daftar, poin_reward FROM tamu
     WHERE ${where.join(' AND ')} ORDER BY id_tamu LIMIT ?`, [...params, limit + 1]);
  const hasNext = rows.length > limit;
  if (hasNext) rows.pop();
  res.json({ data: rows, next_cursor: hasNext ? rows[rows.length - 1].id_tamu : null });
}));

app.get('/api/tamu/:id', auth(), wrap(async (req, res) => {
  const full = req.user.role === 'admin';
  const [rows] = await pool.execute(
    `SELECT id_tamu, nama_lengkap, alamat, email, tanggal_daftar, poin_reward,
            CAST(AES_DECRYPT(nomor_telepon, UNHEX(SHA2(?,256)), telepon_iv) AS CHAR) AS telepon
     FROM tamu WHERE id_tamu = ?`, [HOTEL_AES_KEY, +req.params.id]);
  if (!rows[0]) throw fail(404, 'Tamu tidak ditemukan');
  const t = rows[0];
  if (!full && t.telepon) t.telepon = `${'*'.repeat(Math.max(t.telepon.length - 4, 0))}${t.telepon.slice(-4)}`;
  res.json(t);
}));

function validTamu(b) {
  const nama = String(b.nama_lengkap || '').trim();
  const alamat = String(b.alamat || '').trim();
  const telp = String(b.nomor_telepon || '').trim();
  const email = String(b.email || '').trim();
  if (!nama || nama.length > 100) throw fail(400, 'nama_lengkap wajib (maks 100 karakter)');
  if (!alamat || alamat.length > 255) throw fail(400, 'alamat wajib (maks 255 karakter)');
  if (!/^\+?\d{8,15}$/.test(telp)) throw fail(400, 'nomor_telepon harus 8-15 digit');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || email.length > 120) throw fail(400, 'email tidak valid');
  return { nama, alamat, telp, email };
}

app.post('/api/tamu', auth('admin', 'resepsionis'), wrap(async (req, res) => {
  const v = validTamu(req.body || {});
  const iv = crypto.randomBytes(16);
  try {
    const [r] = await pool.execute(
      `INSERT INTO tamu (nama_lengkap, alamat, nomor_telepon, telepon_iv, email, tanggal_daftar)
       VALUES (?, ?, AES_ENCRYPT(?, UNHEX(SHA2(?,256)), ?), ?, ?, CURDATE())`,
      [v.nama, v.alamat, v.telp, HOTEL_AES_KEY, iv, iv, v.email]);
    res.status(201).json({ id_tamu: r.insertId });
  } catch (e) {
    if (e.errno === 1062) throw fail(409, 'Email sudah terdaftar');
    throw e;
  }
}));

app.put('/api/tamu/:id', auth('admin', 'resepsionis'), wrap(async (req, res) => {
  const b = req.body || {};
  const nama = String(b.nama_lengkap || '').trim();
  const alamat = String(b.alamat || '').trim();
  const email = String(b.email || '').trim();
  if (!nama || !alamat || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) throw fail(400, 'Data tidak valid');
  try {
    const [r] = await pool.execute(
      'UPDATE tamu SET nama_lengkap=?, alamat=?, email=? WHERE id_tamu=?', [nama, alamat, email, +req.params.id]);
    if (!r.affectedRows) throw fail(404, 'Tamu tidak ditemukan');
    res.json({ ok: true });
  } catch (e) {
    if (e.errno === 1062) throw fail(409, 'Email sudah terdaftar');
    throw e;
  }
}));

app.delete('/api/tamu/:id', auth('admin'), wrap(async (req, res) => {
  try {
    const [r] = await pool.execute('DELETE FROM tamu WHERE id_tamu=?', [+req.params.id]);
    if (!r.affectedRows) throw fail(404, 'Tamu tidak ditemukan');
    res.json({ ok: true });
  } catch (e) {
    if (e.errno === 1451) throw fail(409, 'Tamu masih memiliki reservasi dan tidak dapat dihapus');
    throw e;
  }
}));

app.get('/api/kamar', auth(), wrap(async (req, res) => {
  const limit = toInt(req.query.limit, 20, 1, 100);
  const cursor = toInt(req.query.cursor, 0, 0, 2 ** 31 - 1);
  const where = ['id_kamar > ?'];
  const params = [cursor];
  if (TIPE.includes(req.query.tipe)) { where.push('tipe_kamar = ?'); params.push(req.query.tipe); }
  if (STATUS_KAMAR.includes(req.query.status)) { where.push('status_kamar = ?'); params.push(req.query.status); }
  const [rows] = await pool.query(
    `SELECT id_kamar, nomor_kamar, tipe_kamar, harga_per_malam, status_kamar, total_reservasi FROM kamar
     WHERE ${where.join(' AND ')} ORDER BY id_kamar LIMIT ?`, [...params, limit + 1]);
  const hasNext = rows.length > limit;
  if (hasNext) rows.pop();
  res.json({ data: rows, next_cursor: hasNext ? rows[rows.length - 1].id_kamar : null });
}));

function validKamar(b) {
  const nomor = String(b.nomor_kamar || '').trim();
  const harga = Number(b.harga_per_malam);
  if (!/^[A-Z]-\d{4}$/.test(nomor)) throw fail(400, 'nomor_kamar format A-0101');
  if (!TIPE.includes(b.tipe_kamar)) throw fail(400, 'tipe_kamar tidak valid');
  if (!(harga > 0 && harga < 1e9)) throw fail(400, 'harga_per_malam tidak valid');
  const status = STATUS_KAMAR.includes(b.status_kamar) ? b.status_kamar : 'Tersedia';
  return { nomor, tipe: b.tipe_kamar, harga, status };
}

app.post('/api/kamar', auth('admin'), wrap(async (req, res) => {
  const v = validKamar(req.body || {});
  try {
    const [r] = await pool.execute(
      'INSERT INTO kamar (nomor_kamar, tipe_kamar, harga_per_malam, status_kamar) VALUES (?,?,?,?)',
      [v.nomor, v.tipe, v.harga, v.status]);
    res.status(201).json({ id_kamar: r.insertId });
  } catch (e) {
    if (e.errno === 1062) throw fail(409, 'Nomor kamar sudah ada');
    throw e;
  }
}));

app.put('/api/kamar/:id', auth('admin'), wrap(async (req, res) => {
  const v = validKamar(req.body || {});
  const [r] = await pool.execute(
    'UPDATE kamar SET nomor_kamar=?, tipe_kamar=?, harga_per_malam=?, status_kamar=? WHERE id_kamar=?',
    [v.nomor, v.tipe, v.harga, v.status, +req.params.id]);
  if (!r.affectedRows) throw fail(404, 'Kamar tidak ditemukan');
  res.json({ ok: true });
}));

app.delete('/api/kamar/:id', auth('admin'), wrap(async (req, res) => {
  try {
    const [r] = await pool.execute('DELETE FROM kamar WHERE id_kamar=?', [+req.params.id]);
    if (!r.affectedRows) throw fail(404, 'Kamar tidak ditemukan');
    res.json({ ok: true });
  } catch (e) {
    if (e.errno === 1451) throw fail(409, 'Kamar memiliki reservasi dan tidak dapat dihapus');
    throw e;
  }
}));

app.get('/api/reservasi', auth(), wrap(async (req, res) => {
  const limit = toInt(req.query.limit, 20, 1, 100);
  const cursor = toInt(req.query.cursor, 0, 0, Number.MAX_SAFE_INTEGER);
  const where = [];
  const params = [];
  if (cursor) { where.push('r.id_reservasi < ?'); params.push(cursor); }
  if (STATUS_RES.includes(req.query.status)) { where.push('r.status_reservasi = ?'); params.push(req.query.status); }
  if (req.query.id_tamu) { where.push('r.id_tamu = ?'); params.push(toInt(req.query.id_tamu, 0, 0, 2 ** 31 - 1)); }
  if (req.query.id_kamar) { where.push('r.id_kamar = ?'); params.push(toInt(req.query.id_kamar, 0, 0, 2 ** 31 - 1)); }
  if (isDate(req.query.dari)) { where.push('r.tanggal_checkin >= ?'); params.push(req.query.dari); }
  if (isDate(req.query.sampai)) { where.push('r.tanggal_checkin <= ?'); params.push(req.query.sampai); }
  const [rows] = await pool.query(
    `SELECT r.id_reservasi, r.id_tamu, t.nama_lengkap, r.id_kamar, k.nomor_kamar,
            r.tanggal_checkin, r.tanggal_checkout, r.total_biaya, r.status_reservasi
     FROM reservasi r
     JOIN tamu t ON t.id_tamu = r.id_tamu
     JOIN kamar k ON k.id_kamar = r.id_kamar
     ${where.length ? `WHERE ${where.join(' AND ')}` : ''}
     ORDER BY r.id_reservasi DESC LIMIT ?`, [...params, limit + 1]);
  const hasNext = rows.length > limit;
  if (hasNext) rows.pop();
  res.json({ data: rows, next_cursor: hasNext ? rows[rows.length - 1].id_reservasi : null });
}));

app.post('/api/reservasi', auth('admin', 'resepsionis'), wrap(async (req, res) => {
  const b = req.body || {};
  const idTamu = Number.parseInt(b.id_tamu, 10);
  const idKamar = Number.parseInt(b.id_kamar, 10);
  if (!(idTamu > 0) || !(idKamar > 0)) throw fail(400, 'id_tamu dan id_kamar wajib');
  if (!isDate(b.tanggal_checkin) || !isDate(b.tanggal_checkout)) throw fail(400, 'Format tanggal YYYY-MM-DD');
  const malam = Math.round((Date.parse(b.tanggal_checkout) - Date.parse(b.tanggal_checkin)) / 86400000);
  if (malam < 1 || malam > 30) throw fail(400, 'Lama menginap 1-30 malam');
  if (!METODE.includes(b.metode_pembayaran)) throw fail(400, 'metode_pembayaran tidak valid');

  const out = await withTx(req.user.username, async (conn) => {
    const [[kamar]] = await conn.query(
      'SELECT harga_per_malam, status_kamar FROM kamar WHERE id_kamar = ? FOR UPDATE', [idKamar]);
    if (!kamar) throw fail(404, 'Kamar tidak ditemukan');
    if (kamar.status_kamar === 'Perawatan') throw fail(409, 'Kamar sedang dalam perawatan');
    const [[tamu]] = await conn.query('SELECT id_tamu FROM tamu WHERE id_tamu = ?', [idTamu]);
    if (!tamu) throw fail(404, 'Tamu tidak ditemukan');
    const [bentrok] = await conn.query(
      `SELECT id_reservasi FROM reservasi WHERE id_kamar = ? AND status_reservasi <> 'Dibatalkan'
       AND tanggal_checkin < ? AND tanggal_checkout > ? LIMIT 1`,
      [idKamar, b.tanggal_checkout, b.tanggal_checkin]);
    if (bentrok.length) throw fail(409, 'Kamar sudah dipesan pada tanggal tersebut');
    const total = kamar.harga_per_malam * malam;
    const [r1] = await conn.query(
      `INSERT INTO reservasi (id_tamu, id_kamar, tanggal_checkin, tanggal_checkout, total_biaya, status_reservasi)
       VALUES (?,?,?,?,?, 'Dipesan')`, [idTamu, idKamar, b.tanggal_checkin, b.tanggal_checkout, total]);
    const [r2] = await conn.query(
      `INSERT INTO pembayaran (id_reservasi, tanggal_pembayaran, jumlah_bayar, metode_pembayaran, status_pembayaran)
       VALUES (?, NOW(), ?, ?, 'Lunas')`, [r1.insertId, total, b.metode_pembayaran]);
    await conn.query('UPDATE kamar SET total_reservasi = total_reservasi + 1 WHERE id_kamar = ?', [idKamar]);
    return { id_reservasi: r1.insertId, id_pembayaran: r2.insertId, total_biaya: total };
  });
  res.status(201).json(out);
}));

app.patch('/api/reservasi/:id/status', auth('admin', 'resepsionis'), wrap(async (req, res) => {
  const status = req.body && req.body.status_reservasi;
  if (!STATUS_RES.includes(status)) throw fail(400, 'status_reservasi tidak valid');
  await withTx(req.user.username, async (conn) => {
    const [r] = await conn.query('UPDATE reservasi SET status_reservasi = ? WHERE id_reservasi = ?', [status, +req.params.id]);
    if (!r.affectedRows) throw fail(404, 'Reservasi tidak ditemukan');
    if (status === 'Dibatalkan') {
      await conn.query("UPDATE pembayaran SET status_pembayaran='Refund' WHERE id_reservasi=? AND status_pembayaran='Lunas'", [+req.params.id]);
    }
  });
  res.json({ ok: true });
}));

const cache = new Map();
app.get('/api/laporan/pendapatan', auth('admin', 'manajer'), wrap(async (req, res) => {
  const tahun = toInt(req.query.tahun, 2025, 2000, 2100);
  const params = [`${tahun}-01-01`, `${tahun + 1}-01-01`];
  let metode = '';
  if (METODE.includes(req.query.metode)) { metode = 'AND metode_pembayaran = ?'; params.push(req.query.metode); }
  const key = `pend-${params.join('|')}`;
  const hit = cache.get(key);
  if (LAPORAN_CACHE_TTL_MS > 0 && hit && Date.now() - hit.t < LAPORAN_CACHE_TTL_MS) return res.json({ tahun, cached: true, data: hit.v });
  const [rows] = await pool.query(
    `SELECT DATE_FORMAT(tanggal_pembayaran, '%Y-%m') AS bulan, COUNT(*) AS jumlah_transaksi,
            SUM(jumlah_bayar) AS total_pendapatan
     FROM pembayaran
     WHERE status_pembayaran = 'Lunas' AND tanggal_pembayaran >= ? AND tanggal_pembayaran < ? ${metode}
     GROUP BY bulan ORDER BY bulan`, params);
  if (LAPORAN_CACHE_TTL_MS > 0) cache.set(key, { t: Date.now(), v: rows });
  res.json({ tahun, cached: false, data: rows });
}));

app.get('/api/laporan/top-tamu', auth('admin', 'manajer'), wrap(async (req, res) => {
  const limit = toInt(req.query.limit, 10, 1, 50);
  const key = `top-${limit}`;
  const hit = cache.get(key);
  if (hit && Date.now() - hit.t < 60000) return res.json({ cached: true, data: hit.v });
  const [rows] = await pool.query(
    `SELECT t.id_tamu, t.nama_lengkap, x.jumlah_reservasi
     FROM (SELECT id_tamu, COUNT(*) AS jumlah_reservasi FROM reservasi GROUP BY id_tamu
           ORDER BY jumlah_reservasi DESC LIMIT ?) x
     JOIN tamu t ON t.id_tamu = x.id_tamu ORDER BY x.jumlah_reservasi DESC`, [limit]);
  cache.set(key, { t: Date.now(), v: rows });
  res.json({ cached: false, data: rows });
}));

app.use('/api', (req, res) => res.status(404).json({ error: 'Endpoint tidak ditemukan' }));

app.listen(PORT, () => console.log(`Server berjalan di port ${PORT}, pool koneksi ${POOL_SIZE}`));
