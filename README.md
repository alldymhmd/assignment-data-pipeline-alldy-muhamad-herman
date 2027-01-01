# Tugas Data Pipeline: Data Mobil

Di tugas ini saya belajar merapikan data mobil (spesifikasi dan harganya) yang masih berantakan. Datanya saya ambil dari `Dataset_Sesi_3.zip` yang dikasih di ReWork AI Engineering Bootcamp.

## Isi Folder
```
data/raw/            data asli, tidak saya ubah
data/processed/      hasil setelah diolah
src/pipeline.py      kodenya
documentation/       gambar alur
requirements.txt     daftar library
```

## Hasil Pengecekan Awal
Datanya ada 205 baris dan 30 kolom. Ternyata cukup banyak yang perlu dibereskan:

- Ada 17 data kosong: `stroke` 4, `horsepower` 3, `price` 3, `transaction_date` 2, `make` 2, `num-of-doors` 2, dan `horsepower-binned` 1.
- Ada 4 baris yang dobel.
- Tulisannya tidak seragam. Contohnya `audi` dan `Audi`, `sedan` dan `SEDAN`, `mpfi` dan `MPFI`, ada juga merek yang kelebihan spasi.
- Penggerak roda ditulis `4wd` dan `AWD`.
- Tanggalnya pakai beberapa format sekaligus dan masih terbaca sebagai teks.

## Cara Saya Membereskannya
Pertama, semua teks kategori saya jadikan huruf kecil dan spasinya dibuang. `awd` saya gabung ke `4wd`, lalu format tanggalnya disamakan. Setelah itu baris yang dobel saya hapus.

Ringkasannya:

| Masalahnya | Kolom | Yang dilakukan | Kenapa |
|---|---|---|---|
| Huruf dan spasi tidak konsisten | kolom teks | `strip` dan huruf kecil | Biar `Audi` dan `audi` tidak dianggap beda |
| `awd` dan `4wd` | `drive-wheels` | disamakan menjadi `4wd` | Dianggap satu kategori |
| Format tanggal campuran | `transaction_date` | diubah ke tipe tanggal | Seragam dan bisa diurutkan |
| Duplikat | semua | dihapus (4 baris) | Biar tidak terhitung dua kali |
| Harga kosong | `price` | baris dihapus (3 baris) | Harga itu penting, jadi tidak saya tebak |
| Angka kosong | `stroke`, `horsepower` | median | Lebih aman kalau ada angka yang terlalu besar atau kecil |
| Kategori kosong | `num-of-doors` | nilai terbanyak (mode) | Sesuai untuk data kategori |
| Merek kosong | `make` | `unknown` | Merek tidak diketahui |
| Kategori tenaga kosong | `horsepower-binned` | dihitung dari `horsepower` | Kolom turunan |
| Tanggal kosong | `transaction_date` | dibiarkan (2 data) | Tidak bisa ditebak dengan aman |

Akhirnya data jadi **198 baris**, dan data kosong turun dari 17 menjadi 2.

## Transformasi
`horsepower` dan `curb-weight` punya rentang angka yang jauh berbeda, jadi saya ubah ke skala 0 sampai 1 (Min-Max Scaling). Hasilnya ada di kolom baru, `horsepower_scaled` dan `curb-weight_scaled`.

| horsepower | sesudah | curb-weight | sesudah |
|---|---|---|---|
| 111 | 0.294 | 2548 | 0.411 |
| 154 | 0.495 | 2823 | 0.518 |
| 102 | 0.252 | 2337 | 0.329 |

`drive-wheels` isinya huruf, jadi saya ubah ke angka 0/1 (one-hot encoding):

| drive-wheels | drive_4wd | drive_fwd | drive_rwd |
|---|---|---|---|
| rwd | 0 | 0 | 1 |
| fwd | 0 | 1 | 0 |
| 4wd | 1 | 0 | 0 |

## Alur Pipeline (ETL)
Data dibaca dari `data/raw/` (Extract), dicek, dibersihkan, dan ditransformasi (Transform), lalu disimpan ke `data/processed/automobileEDA_processed.csv` (Load).

![Data Flow Diagram](documentation/data-flow-diagram.png)

## Cara Menjalankan
```
python -m pip install -r requirements.txt
python src/pipeline.py
```
