USE hotel;
-- Perbaikan hasil analisis stress test: query laporan dengan filter metode_pembayaran
ALTER TABLE pembayaran
  ADD KEY idx_bayar_laporan_metode (status_pembayaran, metode_pembayaran, tanggal_pembayaran, jumlah_bayar);
