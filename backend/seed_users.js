const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');

async function main() {
  const cfg = {
    user: process.env.DB_ADMIN_USER || 'root',
    password: process.env.DB_ADMIN_PASSWORD || '',
    database: process.env.DB_NAME || 'hotel',
  };
  if (process.env.DB_SOCKET) cfg.socketPath = process.env.DB_SOCKET;
  else { cfg.host = process.env.DB_HOST || '127.0.0.1'; cfg.port = +(process.env.DB_PORT || 3306); }
  const db = await mysql.createConnection(cfg);
  const need = ['SEED_PW_ADMIN', 'SEED_PW_RESEPSIONIS', 'SEED_PW_MANAJER', 'LOAD_PASSWORD'];
  const miss = need.filter((k) => !process.env[k]);
  if (miss.length) throw new Error('Environment variable belum diisi: ' + miss.join(', '));
  const loadPw = process.env.LOAD_PASSWORD;
  const rows = [['admin', process.env.SEED_PW_ADMIN, 'admin'], ['resepsionis1', process.env.SEED_PW_RESEPSIONIS, 'resepsionis'], ['manajer1', process.env.SEED_PW_MANAJER, 'manajer']];
  for (let i = 1; i <= 30; i++) rows.push([`mgr${String(i).padStart(3, '0')}`, loadPw, 'manajer']);
  for (let i = 1; i <= 60; i++) rows.push([`rsp${String(i).padStart(3, '0')}`, loadPw, 'resepsionis']);
  const hashLoad = await bcrypt.hash(loadPw, 10);
  for (const [u, p, r] of rows) {
    const h = p === loadPw ? hashLoad : await bcrypt.hash(p, 10);
    await db.execute(
      'INSERT INTO pengguna (username, password_hash, role) VALUES (?,?,?) ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash), role=VALUES(role)',
      [u, h, r]);
  }
  console.log(`seed selesai: ${rows.length} pengguna`);
  await db.end();
}
main().catch(e => { console.error(e); process.exit(1); });
