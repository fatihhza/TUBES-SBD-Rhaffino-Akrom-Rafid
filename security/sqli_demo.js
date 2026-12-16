const express = require('../backend/node_modules/express');
const mysql = require('../backend/node_modules/mysql2/promise');

if (process.env.ENABLE_SQLI_DEMO !== '1') { console.error('Set ENABLE_SQLI_DEMO=1 (hanya lokal).'); process.exit(1); }
const cfg = { user: process.env.DB_USER || 'app_hotel', password: process.env.DB_PASSWORD, database: 'hotel' };
if (process.env.DB_SOCKET) cfg.socketPath = process.env.DB_SOCKET; else { cfg.host = process.env.DB_HOST || '127.0.0.1'; }
const pool = mysql.createPool(cfg);
const app = express();

app.get('/vuln/tamu', async (req, res) => {
  const nama = req.query.nama || '';
  const sql = `SELECT id_tamu, nama_lengkap, alamat FROM tamu WHERE nama_lengkap LIKE '${nama}%' LIMIT 5`;
  try { const [rows] = await pool.query(sql); res.json({ sql, rows }); }
  catch (e) { res.status(500).json({ sql, error: e.message }); }
});

app.get('/aman/tamu', async (req, res) => {
  const nama = String(req.query.nama || '');
  if (!/^[\p{L} .'-]{0,60}$/u.test(nama)) return res.status(400).json({ error: 'Input nama tidak valid' });
  const sql = 'SELECT id_tamu, nama_lengkap, alamat FROM tamu WHERE nama_lengkap LIKE ? LIMIT 5';
  const [rows] = await pool.execute(sql, [`${nama}%`]);
  res.json({ sql, rows });
});

app.listen(3100, '127.0.0.1', () => console.log('Demo SQLi di 127.0.0.1:3100'));
