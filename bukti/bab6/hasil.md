HASIL BAB 6: BACKUP DAN RECOVERY



RTO total = 93 detik (restore full 93s, lalu replay binlog dengan --stop-position=158)

Target RPO = 15 menit (binlog dicadangkan setiap 15 menit)

Target RTO = 30 menit

Hasil RTO 93 detik (sekitar 1,5 menit) memenuhi target RTO 30 menit.



Kondisi sebelum bencana:

tamu 100000, kamar 3000, reservasi 1000300, pembayaran 1000300



Keluaran banding:

Jumlah baris dan checksum sebelum dan sesudah pemulihan: SAMA

(tamu 100000, kamar 3000, reservasi 1000300, pembayaran 1000300)



Catatan:

\- Berkas hotel\_full\_lama\_35hari dan hotel\_full\_lama\_40hari adalah berkas contoh

&#x20; buatan skrip untuk mendemokan rotasi, bukan backup asli.

\- Lokasi offsite disimulasikan dengan folder C:\\offsite-hotel pada laptop yang sama.

\- Mesin: MySQL 8.4.3, binary log ON, format ROW.

