# Hasil Bab 3 (laptop Akrom)

## Waktu pembuatan data
{
  "generate_csv_tamu": 0.41,
  "generate_csv_kamar": 0.01,
  "generate_csv_reservasi_pembayaran": 5.02,
  "load_kamar": 0.08,
  "load_tamu": 2.21,
  "enkripsi_telepon_tamu": 2.52,
  "load_reservasi": 28.77,
  "load_pembayaran": 23.24,
  "sinkron_kamar": 0.79,
  "analyze_table": 0.07,
  "total_detik": 63.12,
  "rows_reservasi": 1000000
}

## Uji index 1 juta baris
{
 "Q1": {
  "tanpa_index": {
   "ms": 29.7,
   "baris": 3,
   "type": "ALL",
   "key": null,
   "rows": 98155
  },
  "dengan_index": {
   "ms": 0.6,
   "baris": 3,
   "type": "range",
   "key": "idx_tamu_nama",
   "rows": 159
  }
 },
 "Q2": {
  "tanpa_index": {
   "ms": 3455.2,
   "baris": 579963,
   "type": "ALL",
   "key": null,
   "rows": 996726
  },
  "dengan_index": {
   "ms": 3493.2,
   "baris": 579963,
   "type": "ALL",
   "key": null,
   "rows": 996726
  }
 },
 "Q3": {
  "tanpa_index": {
   "ms": 2060.6,
   "baris": 359325,
   "type": "ALL",
   "key": null,
   "rows": 997152
  },
  "dengan_index": {
   "ms": 2060.0,
   "baris": 359325,
   "type": "ALL",
   "key": null,
   "rows": 997152
  }
 },
 "Q4": {
  "tanpa_index": {
   "ms": 239.1,
   "baris": 3,
   "type": "ALL",
   "key": null,
   "rows": 996726
  },
  "dengan_index": {
   "ms": 0.6,
   "baris": 3,
   "type": "ref",
   "key": "idx_res_tamu",
   "rows": 3
  }
 },
 "Q5": {
  "tanpa_index": {
   "ms": 233.9,
   "baris": 51,
   "type": "ALL",
   "key": null,
   "rows": 997152
  },
  "dengan_index": {
   "ms": 0.7,
   "baris": 51,
   "type": "range",
   "key": "uq_bayar_reservasi",
   "rows": 51
  }
 }
}

## Spesifikasi laptop
CPU: Intel(R) Core(TM) 5 210H
RAM (GB): 16
OS: Microsoft Windows 11 Home Single Language
MySQL: 8.4.3
