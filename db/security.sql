USE hotel;

DROP VIEW IF EXISTS v_tamu_publik;
DROP VIEW IF EXISTS v_pendapatan_bulanan;

CREATE VIEW v_tamu_publik AS
SELECT id_tamu, nama_lengkap, alamat, tanggal_daftar
FROM tamu;

CREATE VIEW v_pendapatan_bulanan AS
SELECT DATE_FORMAT(tanggal_pembayaran, '%Y-%m') AS bulan,
       COUNT(*) AS jumlah_transaksi,
       SUM(jumlah_bayar) AS total_pendapatan
FROM pembayaran
WHERE status_pembayaran = 'Lunas'
GROUP BY DATE_FORMAT(tanggal_pembayaran, '%Y-%m');

DROP TRIGGER IF EXISTS trg_res_ai;
DROP TRIGGER IF EXISTS trg_res_au;
DROP TRIGGER IF EXISTS trg_res_ad;
DROP TRIGGER IF EXISTS trg_bayar_au;
DROP TRIGGER IF EXISTS trg_bayar_ad;

DELIMITER //
CREATE TRIGGER trg_res_ai AFTER INSERT ON reservasi FOR EACH ROW
BEGIN
  INSERT INTO log_audit (pelaku, tabel, aksi, id_baris, data_lama, data_baru)
  VALUES (COALESCE(@app_user, CURRENT_USER()), 'reservasi', 'INSERT', NEW.id_reservasi, NULL,
          JSON_OBJECT('id_tamu', NEW.id_tamu, 'id_kamar', NEW.id_kamar, 'status', NEW.status_reservasi, 'total_biaya', NEW.total_biaya));
END//
CREATE TRIGGER trg_res_au AFTER UPDATE ON reservasi FOR EACH ROW
BEGIN
  INSERT INTO log_audit (pelaku, tabel, aksi, id_baris, data_lama, data_baru)
  VALUES (COALESCE(@app_user, CURRENT_USER()), 'reservasi', 'UPDATE', NEW.id_reservasi,
          JSON_OBJECT('status', OLD.status_reservasi, 'total_biaya', OLD.total_biaya, 'checkin', OLD.tanggal_checkin, 'checkout', OLD.tanggal_checkout),
          JSON_OBJECT('status', NEW.status_reservasi, 'total_biaya', NEW.total_biaya, 'checkin', NEW.tanggal_checkin, 'checkout', NEW.tanggal_checkout));
END//
CREATE TRIGGER trg_res_ad AFTER DELETE ON reservasi FOR EACH ROW
BEGIN
  INSERT INTO log_audit (pelaku, tabel, aksi, id_baris, data_lama, data_baru)
  VALUES (COALESCE(@app_user, CURRENT_USER()), 'reservasi', 'DELETE', OLD.id_reservasi,
          JSON_OBJECT('id_tamu', OLD.id_tamu, 'id_kamar', OLD.id_kamar, 'status', OLD.status_reservasi, 'total_biaya', OLD.total_biaya), NULL);
END//
CREATE TRIGGER trg_bayar_au AFTER UPDATE ON pembayaran FOR EACH ROW
BEGIN
  INSERT INTO log_audit (pelaku, tabel, aksi, id_baris, data_lama, data_baru)
  VALUES (COALESCE(@app_user, CURRENT_USER()), 'pembayaran', 'UPDATE', NEW.id_pembayaran,
          JSON_OBJECT('status', OLD.status_pembayaran, 'jumlah_bayar', OLD.jumlah_bayar),
          JSON_OBJECT('status', NEW.status_pembayaran, 'jumlah_bayar', NEW.jumlah_bayar));
END//
CREATE TRIGGER trg_bayar_ad AFTER DELETE ON pembayaran FOR EACH ROW
BEGIN
  INSERT INTO log_audit (pelaku, tabel, aksi, id_baris, data_lama, data_baru)
  VALUES (COALESCE(@app_user, CURRENT_USER()), 'pembayaran', 'DELETE', OLD.id_pembayaran,
          JSON_OBJECT('id_reservasi', OLD.id_reservasi, 'status', OLD.status_pembayaran, 'jumlah_bayar', OLD.jumlah_bayar), NULL);
END//
DELIMITER ;

CREATE ROLE IF NOT EXISTS 'r_admin', 'r_resepsionis', 'r_manajer';

GRANT ALL PRIVILEGES ON hotel.* TO 'r_admin' WITH GRANT OPTION;

GRANT SELECT, INSERT, UPDATE ON hotel.reservasi TO 'r_resepsionis';
GRANT SELECT, INSERT ON hotel.pembayaran TO 'r_resepsionis';
GRANT SELECT (id_tamu, nama_lengkap, alamat, email) ON hotel.tamu TO 'r_resepsionis';
GRANT INSERT (nama_lengkap, alamat, nomor_telepon, telepon_iv, email, tanggal_daftar) ON hotel.tamu TO 'r_resepsionis';
GRANT UPDATE (nama_lengkap, alamat, email) ON hotel.tamu TO 'r_resepsionis';
GRANT SELECT ON hotel.kamar TO 'r_resepsionis';
GRANT UPDATE (status_kamar, total_reservasi) ON hotel.kamar TO 'r_resepsionis';

GRANT SELECT ON hotel.v_pendapatan_bulanan TO 'r_manajer';
GRANT SELECT ON hotel.v_tamu_publik TO 'r_manajer';
GRANT SELECT ON hotel.reservasi TO 'r_manajer';
GRANT SELECT ON hotel.pembayaran TO 'r_manajer';
GRANT SELECT ON hotel.kamar TO 'r_manajer';

CREATE USER IF NOT EXISTS 'admin_dba'@'%' IDENTIFIED BY 'AdminDba#2026';
CREATE USER IF NOT EXISTS 'resep_sari'@'%' IDENTIFIED BY 'ResepSari#2026';
CREATE USER IF NOT EXISTS 'manajer_budi'@'%' IDENTIFIED BY 'ManajerBudi#2026';
CREATE USER IF NOT EXISTS 'manajer_senior'@'%' IDENTIFIED BY 'ManajerSenior#2026';
GRANT 'r_admin' TO 'admin_dba'@'%';
GRANT 'r_resepsionis' TO 'resep_sari'@'%';
GRANT 'r_manajer' TO 'manajer_budi'@'%';
GRANT 'r_manajer' TO 'manajer_senior'@'%';
SET DEFAULT ROLE ALL TO 'admin_dba'@'%', 'resep_sari'@'%', 'manajer_budi'@'%', 'manajer_senior'@'%';
GRANT SELECT ON hotel.v_pendapatan_bulanan TO 'manajer_senior'@'%' WITH GRANT OPTION;

CREATE USER IF NOT EXISTS 'app_hotel'@'%' IDENTIFIED BY 'AppHotel#2026';
GRANT SELECT, INSERT, UPDATE, DELETE ON hotel.* TO 'app_hotel'@'%';
FLUSH PRIVILEGES;
