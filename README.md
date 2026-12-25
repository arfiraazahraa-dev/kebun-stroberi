# Kebun Stroberi: Robot Pemanen Cerdas

Tugas Besar Praktikum Kecerdasan Buatan, Teknik Komputer, Telkom University Surabaya (2026).

Simulasi 2D tampak atas: robot memanen 8 stroberi berdasarkan prioritas, lalu pulang ke rumah.

## Modul

| Modul | Peran |
|---|---|
| A* | Pencarian jalur utama (heuristik Manhattan x 1, admissible) |
| DFS | Memeriksa stroberi yang terjangkau dan pembanding A* |
| Logika Fuzzy (Mamdani) | Menilai prioritas dari kematangan dan hama (9 aturan) |

Prioritas akhir = (hasil fuzzy + urgensi) / 2. Stroberi dengan prioritas tertinggi dipanen lebih dahulu.

## Cara menjalankan

Butuh Python 3.

```
python -m pip install pygame-ce matplotlib
python kebun.py
```

Eksperimen (menghasilkan angka di terminal, `grafik_fuzzy.png`, dan `tampilan.png`):

```
python eksperimen.py
```

## Kontrol

| Tombol | Fungsi |
|---|---|
| Spasi | Mulai / jeda |
| R | Ulang |
| 1 / 2 | Jalan dengan A* / DFS |
| Atas / Bawah | Pilih stroberi |
| Kiri / Kanan | Urgensi turun / naik (0–100) |
| A / D | Umur buah kurang / tambah (14–34 hari) |
| Klik kiri stroberi | Pilih stroberi |
| Klik kanan stroberi | Ubah tingkat hama |
| Klik kiri rumput | Tambah / hapus pohon |
| G | Hujan (muncul genangan air) |

## Struktur berkas

| Berkas | Isi |
|---|---|
| `kebun.py` | Program utama dan tampilan |
| `main.py` | Dasar permainan dan kontrol |
| `ai.py` | A*, DFS, dan logika fuzzy |
| `config.json` | Peta, biaya, posisi, dan kondisi stroberi |
| `eksperimen.py` | Pengujian untuk laporan |

Biaya petak: rumput `.` = 1, genangan air `~` = 3, ladang jagung `^` = 5, pohon `#` = tidak dapat dilewati.

Di `config.json`, `korban` berarti stroberi, `kondisi` kematangan, dan `risiko` hama (istilah dari versi awal). Umur 14–34 hari adalah asumsi simulasi.

Kode juga masih memuat fungsi Genetic Algorithm serta Greedy/BFS dari versi awal. Bagian tersebut tidak dipakai oleh `kebun.py`.

## Referensi

1. Hart, Nilsson, & Raphael (1968). https://doi.org/10.1109/TSSC.1968.300136
2. Tarjan (1972). https://doi.org/10.1137/0201010
3. Zadeh (1965). https://doi.org/10.1016/S0019-9958(65)90241-X
4. Mamdani & Assilian (1975). https://doi.org/10.1016/S0020-7373(75)80002-2

## Bantuan AI

Proyek ini dikembangkan dengan bantuan asisten AI sebagai alat bantu diskusi, referensi penulisan kode, debugging, serta penyuntingan bahasa pada dokumentasi dan laporan. Seluruh perancangan sistem, pengujian, dan analisis hasil tetap divalidasi oleh penulis.

## Video demo

(isi tautan di sini)
