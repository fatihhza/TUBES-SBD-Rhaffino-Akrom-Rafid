DROP DATABASE IF EXISTS hotel;
CREATE DATABASE hotel CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE hotel;

CREATE TABLE tamu (
  id_tamu        INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nama_lengkap   VARCHAR(100) NOT NULL,
  alamat         VARCHAR(255) NOT NULL,
  nomor_telepon  VARBINARY(64) NOT NULL,
  telepon_iv     VARBINARY(16) NOT NULL,
  email          VARCHAR(120) NOT NULL,
  tanggal_daftar DATE NOT NULL,
  poin_reward    INT NOT NULL DEFAULT 0,
  PRIMARY KEY (id_tamu),
  UNIQUE KEY uq_tamu_email (email),
  KEY idx_tamu_nama (nama_lengkap),
  CONSTRAINT chk_tamu_poin CHECK (poin_reward >= 0)
) ENGINE=InnoDB;

CREATE TABLE kamar (
  id_kamar        INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nomor_kamar     VARCHAR(10) NOT NULL,
  tipe_kamar      ENUM('Standard','Superior','Deluxe','Suite','Presidential') NOT NULL,
  harga_per_malam DECIMAL(12,2) NOT NULL,
  status_kamar    ENUM('Tersedia','Terisi','Perawatan') NOT NULL DEFAULT 'Tersedia',
  total_reservasi INT NOT NULL DEFAULT 0,
  PRIMARY KEY (id_kamar),
  UNIQUE KEY uq_kamar_nomor (nomor_kamar),
  KEY idx_kamar_tipe (tipe_kamar),
  CONSTRAINT chk_kamar_harga CHECK (harga_per_malam > 0),
  CONSTRAINT chk_kamar_total CHECK (total_reservasi >= 0)
) ENGINE=InnoDB;

CREATE TABLE reservasi (
  id_reservasi      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  id_tamu           INT UNSIGNED NOT NULL,
  id_kamar          INT UNSIGNED NOT NULL,
  tanggal_checkin   DATE NOT NULL,
  tanggal_checkout  DATE NOT NULL,
  total_biaya       DECIMAL(14,2) NOT NULL,
  status_reservasi  ENUM('Dipesan','Check-in','Selesai','Dibatalkan') NOT NULL DEFAULT 'Dipesan',
  dibuat_pada       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_reservasi),
  KEY idx_res_tamu (id_tamu, tanggal_checkin),
  KEY idx_res_kamar_tgl (id_kamar, tanggal_checkin, tanggal_checkout),
  KEY idx_res_status_biaya (status_reservasi, total_biaya),
  KEY idx_res_checkin (tanggal_checkin),
  CONSTRAINT fk_res_tamu  FOREIGN KEY (id_tamu)  REFERENCES tamu (id_tamu),
  CONSTRAINT fk_res_kamar FOREIGN KEY (id_kamar) REFERENCES kamar (id_kamar),
  CONSTRAINT chk_res_tgl   CHECK (tanggal_checkout > tanggal_checkin),
  CONSTRAINT chk_res_biaya CHECK (total_biaya >= 0)
) ENGINE=InnoDB;

CREATE TABLE pembayaran (
  id_pembayaran      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  id_reservasi       BIGINT UNSIGNED NOT NULL,
  tanggal_pembayaran DATETIME NOT NULL,
  jumlah_bayar       DECIMAL(14,2) NOT NULL,
  metode_pembayaran  ENUM('Transfer Bank','Kartu Kredit','Tunai','E-Wallet','Poin Reward') NOT NULL,
  status_pembayaran  ENUM('Lunas','Menunggu','Gagal','Refund') NOT NULL,
  PRIMARY KEY (id_pembayaran),
  UNIQUE KEY uq_bayar_reservasi (id_reservasi),
  KEY idx_bayar_metode_jumlah (metode_pembayaran, jumlah_bayar),
  KEY idx_bayar_laporan (status_pembayaran, tanggal_pembayaran, jumlah_bayar),
  CONSTRAINT fk_bayar_res FOREIGN KEY (id_reservasi) REFERENCES reservasi (id_reservasi),
  CONSTRAINT chk_bayar_jumlah CHECK (jumlah_bayar >= 0)
) ENGINE=InnoDB;

CREATE TABLE pengguna (
  id_pengguna   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  username      VARCHAR(50) NOT NULL,
  password_hash VARCHAR(100) NOT NULL,
  role          ENUM('admin','resepsionis','manajer') NOT NULL,
  aktif         TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (id_pengguna),
  UNIQUE KEY uq_pengguna_username (username)
) ENGINE=InnoDB;

CREATE TABLE log_audit (
  id_log     BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  waktu      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  pelaku     VARCHAR(100) NOT NULL,
  tabel      VARCHAR(40) NOT NULL,
  aksi       ENUM('INSERT','UPDATE','DELETE') NOT NULL,
  id_baris   BIGINT UNSIGNED NOT NULL,
  data_lama  JSON NULL,
  data_baru  JSON NULL,
  PRIMARY KEY (id_log),
  KEY idx_audit_tabel_waktu (tabel, waktu)
) ENGINE=InnoDB;
