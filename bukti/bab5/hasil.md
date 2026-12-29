HASIL BAB 5: STRESS TEST JMETER



== 1. ringkasan.csv SEBELUM perbaikan (hasil\_awal) ==

tahap,thread,sampel,rps,rata2\_ms,median\_ms,p95\_ms,p99\_ms,maks\_ms,error\_persen,lulus,threads\_connected\_max,max\_used\_connections,row\_lock\_waits,cpu\_avg,cpu\_max,mem\_avg

load\_30,30,4115,22.61,318.7,88,1165,4324,9204,0.0,Ya,21,21,0,34.2,54.0,91.6

stress\_10,10,1055,8.88,193.1,13,1015,4090,5495,0.0,Ya,21,21,0,30.5,62.8,92.1

stress\_25,25,2198,17.78,349.9,146,1344,4620,9282,0.0,Ya,21,21,0,40.7,59.1,93.4

stress\_50,50,4788,40.22,171.2,18,925,2605,10333,0.0,Ya,21,21,0,46.4,99.0,91.7

stress\_100,100,9136,76.05,232.8,125,823,1906,3300,0.0,Ya,21,21,0,64.0,100.0,92.2

stress\_200,200,10292,85.21,1140.2,942,2336,5560,11338,0.0,Tidak,21,21,0,68.6,100.0,91.7



== 2. ringkasan.csv SESUDAH perbaikan (hasil\_akhir) ==

tahap,thread,sampel,rps,rata2\_ms,median\_ms,p95\_ms,p99\_ms,maks\_ms,error\_persen,lulus,threads\_connected\_max,max\_used\_connections,row\_lock\_waits,cpu\_avg,cpu\_max,mem\_avg

stress\_50,50,5646,47.53,31.7,7,114,248,741,0.0,Ya,9,21,0,11.4,44.6,89.8

stress\_100,100,10080,84.94,118.4,74,364,832,3276,0.0,Ya,21,21,0,22.5,69.7,92.1

stress\_200,200,12708,106.28,731.6,627,1397,5042,11317,0.0,Ya,21,21,0,22.4,69.5,91.9

stress\_300,300,13348,111.05,1410.4,1423,2219,9346,15023,0.0,Tidak,21,21,0,24.8,54.0,91.5



== 3. Keluaran python ringkas\_jtl.py hasil\_awal --detail ==

\[load\_30] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%

&#x20; Login | 2.15 | 338.2 | 298 | 787 | 1137 | 0.0

&#x20; Pencarian | 13.95 | 164.2 | 40 | 539 | 1549 | 0.0

&#x20; Laporan | 1.82 | 1696.4 | 922 | 6432 | 7863 | 0.0

&#x20; Tulis | 4.69 | 235.4 | 90 | 851 | 1236 | 0.0

&#x20; request GET /api/laporan/pendapatan | n=331 | rata2=1696.4 | p95=6432 | error=0.0%

&#x20; request GET /api/reservasi (paginasi cursor + status) | n=835 | rata2=241.7 | p95=1113 | error=0.0%

&#x20; request GET /api/reservasi (riwayat tamu) | n=867 | rata2=127.3 | p95=469 | error=0.0%

&#x20; request GET /api/tamu (nama + alamat) | n=837 | rata2=124.9 | p95=472 | error=0.0%

&#x20; request POST /api/login | n=391 | rata2=338.2 | p95=787 | error=0.0%

&#x20; request POST /api/reservasi | n=854 | rata2=235.4 | p95=851 | error=0.0%

\[stress\_10] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%

&#x20; Login | 0.81 | 211.1 | 207 | 259 | 961 | 0.0

&#x20; Pencarian | 5.47 | 46.6 | 7 | 207 | 804 | 0.0

&#x20; Laporan | 0.77 | 1551.3 | 1071 | 4617 | 5495 | 0.0

&#x20; Tulis | 1.84 | 54.7 | 21 | 210 | 315 | 0.0

&#x20; request GET /api/laporan/pendapatan | n=91 | rata2=1551.3 | p95=4617 | error=0.0%

&#x20; request GET /api/reservasi (paginasi cursor + status) | n=207 | rata2=103.4 | p95=502 | error=0.0%

&#x20; request GET /api/reservasi (riwayat tamu) | n=221 | rata2=18.5 | p95=129 | error=0.0%

&#x20; request GET /api/tamu (nama + alamat) | n=222 | rata2=21.7 | p95=158 | error=0.0%

&#x20; request POST /api/login | n=96 | rata2=211.1 | p95=259 | error=0.0%

&#x20; request POST /api/reservasi | n=218 | rata2=54.7 | p95=210 | error=0.0%

\[stress\_100] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%

&#x20; Login | 7.95 | 180.8 | 137 | 450 | 657 | 0.0

&#x20; Pencarian | 44.84 | 143.6 | 97 | 457 | 676 | 0.0

&#x20; Laporan | 7.79 | 834.4 | 613 | 2111 | 2609 | 0.0

&#x20; Tulis | 15.48 | 214.9 | 105 | 713 | 1444 | 0.0

&#x20; request GET /api/laporan/pendapatan | n=936 | rata2=834.4 | p95=2111 | error=0.0%

&#x20; request GET /api/reservasi (paginasi cursor + status) | n=1787 | rata2=173.5 | p95=539 | error=0.0%

&#x20; request GET /api/reservasi (riwayat tamu) | n=1808 | rata2=130.4 | p95=406 | error=0.0%

&#x20; request GET /api/tamu (nama + alamat) | n=1791 | rata2=127.0 | p95=429 | error=0.0%

&#x20; request POST /api/login | n=955 | rata2=180.8 | p95=450 | error=0.0%

&#x20; request POST /api/reservasi | n=1859 | rata2=214.9 | p95=713 | error=0.0%

\[stress\_200] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%

&#x20; Login | 9.34 | 1035.7 | 868 | 1559 | 5019 | 0.0

&#x20; Pencarian | 49.52 | 1013.5 | 893 | 1455 | 5103 | 0.0

&#x20; Laporan | 9.67 | 1837.4 | 1553 | 3404 | 6331 | 0.0

&#x20; Tulis | 16.68 | 1170.8 | 1053 | 1545 | 7068 | 0.0

&#x20; request GET /api/laporan/pendapatan | n=1168 | rata2=1837.4 | p95=3404 | error=0.0%

&#x20; request GET /api/reservasi (paginasi cursor + status) | n=2054 | rata2=1065.2 | p95=1556 | error=0.0%

&#x20; request GET /api/reservasi (riwayat tamu) | n=1922 | rata2=1002.1 | p95=1350 | error=0.0%

&#x20; request GET /api/tamu (nama + alamat) | n=2005 | rata2=971.5 | p95=1358 | error=0.0%

&#x20; request POST /api/login | n=1128 | rata2=1035.7 | p95=1559 | error=0.0%

&#x20; request POST /api/reservasi | n=2015 | rata2=1170.8 | p95=1545 | error=0.0%

\[stress\_25] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%

&#x20; Login | 2.06 | 341.5 | 267 | 765 | 1129 | 0.0

&#x20; Pencarian | 10.87 | 188.9 | 79 | 591 | 1754 | 0.0

&#x20; Laporan | 1.1 | 2429.3 | 1811 | 6282 | 9204 | 0.0

&#x20; Tulis | 3.75 | 211.7 | 78 | 794 | 1260 | 0.0

&#x20; request GET /api/laporan/pendapatan | n=136 | rata2=2429.3 | p95=6282 | error=0.0%

&#x20; request GET /api/reservasi (paginasi cursor + status) | n=457 | rata2=308.0 | p95=1465 | error=0.0%

&#x20; request GET /api/reservasi (riwayat tamu) | n=451 | rata2=129.9 | p95=421 | error=0.0%

&#x20; request GET /api/tamu (nama + alamat) | n=436 | rata2=125.0 | p95=445 | error=0.0%

&#x20; request POST /api/login | n=254 | rata2=341.5 | p95=765 | error=0.0%

&#x20; request POST /api/reservasi | n=464 | rata2=211.7 | p95=794 | error=0.0%

\[stress\_50] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%

&#x20; Login | 4.07 | 204.5 | 78 | 273 | 5151 | 0.0

&#x20; Pencarian | 23.57 | 86.4 | 4 | 249 | 1756 | 0.0

&#x20; Laporan | 4.27 | 735.3 | 483 | 1862 | 4526 | 0.0

&#x20; Tulis | 8.32 | 105.6 | 8 | 214 | 1753 | 0.0

&#x20; request GET /api/laporan/pendapatan | n=508 | rata2=735.3 | p95=1862 | error=0.0%

&#x20; request GET /api/reservasi (paginasi cursor + status) | n=926 | rata2=117.7 | p95=367 | error=0.0%

&#x20; request GET /api/reservasi (riwayat tamu) | n=931 | rata2=69.6 | p95=166 | error=0.0%

&#x20; request GET /api/tamu (nama + alamat) | n=949 | rata2=72.4 | p95=169 | error=0.0%

&#x20; request POST /api/login | n=484 | rata2=204.5 | p95=273 | error=0.0%

&#x20; request POST /api/reservasi | n=990 | rata2=105.6 | p95=214 | error=0.0%

tahap | thread | sampel | rps | rata2\_ms | median\_ms | p95\_ms | p99\_ms | maks\_ms | error\_persen | lulus | threads\_connected\_max | max\_used\_connections | row\_lock\_waits | cpu\_avg | cpu\_max | mem\_avg

load\_30 | 30 | 4115 | 22.61 | 318.7 | 88 | 1165 | 4324 | 9204 | 0.0 | Ya | 21 | 21 | 0 | 34.2 | 54.0 | 91.6

stress\_10 | 10 | 1055 | 8.88 | 193.1 | 13 | 1015 | 4090 | 5495 | 0.0 | Ya | 21 | 21 | 0 | 30.5 | 62.8 | 92.1

stress\_100 | 100 | 9136 | 76.05 | 232.8 | 125 | 823 | 1906 | 3300 | 0.0 | Ya | 21 | 21 | 0 | 64.0 | 100.0 | 92.2

stress\_200 | 200 | 10292 | 85.21 | 1140.2 | 942 | 2336 | 5560 | 11338 | 0.0 | Tidak | 21 | 21 | 0 | 68.6 | 100.0 | 91.7

stress\_25 | 25 | 2198 | 17.78 | 349.9 | 146 | 1344 | 4620 | 9282 | 0.0 | Ya | 21 | 21 | 0 | 40.7 | 59.1 | 93.4

stress\_50 | 50 | 4788 | 40.22 | 171.2 | 18 | 925 | 2605 | 10333 | 0.0 | Ya | 21 | 21 | 0 | 46.4 | 99.0 | 91.7

Tersimpan: hasil\_awal\\ringkasan.csv



== 4. Spesifikasi laptop ==

CPU:12th Gen Intel(R) Core(TM) i5-12450HX

RAM:12GB

OS:Microsoft Windows 11 Home Single Language

MySQL: 8.4.3

Node: v26.15.1

JMeter: 5.6.3



== 5. Titik jenuh ==

Sebelum perbaikan titik jenuh pada 200 thread (p95 2336 ms); setelah index dan cache bergeser ke 300 thread (p95 2219 ms).

