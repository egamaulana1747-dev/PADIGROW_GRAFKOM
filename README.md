# PadiGrow – Visualisasi Fase & Cek Padimu

Aplikasi pembelajaran Grafika Komputer 2D untuk memvisualisasikan empat fase pertumbuhan tanaman padi menggunakan **Python, Flask, dan Pycairo**. Versi ini mempertahankan visualisasi fase awal (Bibit, Vegetatif, Generatif, Matang), deskripsi, dan hierarki Scene Graph, serta menambahkan halaman **Cek Padimu**.

## 1. Struktur Folder

```text
PadiGrow-GrafKom/
├── app.py
├── config.py
├── renderer.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── app.js
    ├── style.css
    └── images/
        └── padi/
            ├── README.md
            ├── bibit_1.jpg          # unggah foto asli
            ├── bibit_2.jpg          # unggah foto asli
            ├── vegetatif_1.jpg      # unggah foto asli
            ├── vegetatif_2.jpg      # unggah foto asli
            ├── generatif_1.jpg     # unggah foto asli
            ├── generatif_2.jpg     # unggah foto asli
            ├── matang_1.jpg        # unggah foto asli
            └── matang_2.jpg        # unggah foto asli
```

Delapan file JPG di atas merupakan nama/path yang disiapkan untuk foto asli. Foto belum disertakan; jika file tidak ditemukan, halaman menampilkan placeholder.

## 2. Prasyarat

- Python 3.9 atau lebih baru.
- Flask 3.x.
- Pycairo 1.26 atau lebih baru.

## 3. Instalasi dan Menjalankan

Buka terminal pada folder proyek yang berisi `app.py`.

### Windows

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Linux

Pasang dependensi sistem Cairo terlebih dahulu, kemudian:

```bash
sudo apt install libcairo2-dev pkg-config python3-dev build-essential
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Buka browser pada alamat **http://127.0.0.1:5000**. Hentikan server dengan `Ctrl + C`.

## 4. Fitur yang Tersedia

1. **Visualisasi empat fase awal**: tombol Bibit, Vegetatif, Generatif, dan Matang tetap menampilkan ilustrasi Pycairo, deskripsi, poin ciri visual, serta struktur Scene Graph.
2. **Background UI gradasi hijau**: latar halaman menggunakan gradasi hijau lembut; panel utama tetap putih dengan sudut membulat dan bayangan halus.
3. **Cek Padimu**: tombol pada halaman awal membuka tampilan terpisah dengan navigasi kembali.
4. **Input tinggi 5–120 cm**: input angka dan slider saling tersinkronisasi dan hasil diperbarui otomatis.
5. **Panel hasil**: menampilkan dua foto referensi fase, fase pertumbuhan, umur dan rentang tinggi rujukan, ciri visual, kebutuhan nutrisi, serta pengelolaan air.
6. **Render Pycairo dinamis**: tanaman diskalakan proporsional melalui transformasi `scale()` pada node batang dan anakan. Daun serta malai menerima transformasi dari parent pada Scene Graph.
7. **Penggaris virtual**: penggaris 0–120 cm, tanda setiap 10 cm, garis tinggi input, dan indikator batas genangan air ditampilkan pada kanvas.
8. **Bounding box**: toggle untuk menampilkan ruang koordinat tanaman.
9. **Foto fallback**: placeholder ditampilkan otomatis selama foto JPG belum diunggah.

## 5. Ambang Klasifikasi Fase pada Fitur Cek Padimu

| Tinggi input | Hasil fase |
|---|---|
| Di bawah 26 cm | Bibit |
| 26–75 cm | Vegetatif |
| 76–95 cm | Generatif |
| Di atas 95 cm | Matang |

Batas ini mengikuti aturan klasifikasi yang diminta dalam spesifikasi fitur. Dokumen referensi `Spesifikasi Padi.pdf` mencantumkan rentang standar tinggi Generatif 76–105 cm dan Matang 95–115 cm, sehingga terdapat irisan 95–105 cm. Untuk menghindari dua fase pada satu input, aplikasi memakai ambang eksplisit fitur: 95 cm masih Generatif, sedangkan nilai di atas 95 cm menjadi Matang. Informasi rentang standar pada panel hasil tetap mengikuti dokumen referensi.

## 6. Referensi Kebutuhan Nutrisi dan Air

- **Bibit (0–15 HST; 10–25 cm)**: cadangan makanan biji dan pupuk dasar Fosfor (P); air macak-macak 1–2 cm.
- **Vegetatif (16–55 HST; 26–75 cm)**: kebutuhan Nitrogen/Urea tinggi; pengelolaan basah-kering / AWD 0–4 cm.
- **Generatif (56–85 HST; 76–105 cm)**: Kalium (K) dan Fosfor (P); genangan stabil 3–5 cm.
- **Matang (86–115 HST; 95–115 cm)**: pemupukan dihentikan; lahan mulai dikeringkan total 10–14 hari sebelum panen.

Informasi ini mengikuti ringkasan dalam dokumen spesifikasi padi yang dilampirkan. Aplikasi merupakan panduan visual edukatif, bukan pengganti pengamatan lapangan atau rekomendasi dosis pupuk.

## 7. Lokasi Foto yang Harus Diunggah

Semua foto dimasukkan ke folder:

`static/images/padi/`

Nama file yang harus digunakan:

```text
bibit_1.jpg
bibit_2.jpg
vegetatif_1.jpg
vegetatif_2.jpg
generatif_1.jpg
generatif_2.jpg
matang_1.jpg
matang_2.jpg
```

Jangan mengubah ejaan nama file atau folder. Setelah foto disalin, muat ulang halaman Cek Padimu. Gambar akan dipilih otomatis berdasarkan fase hasil klasifikasi.

## 8. Pemetaan Materi Grafika Komputer

| Materi | Penerapan | Lokasi kode |
|---|---|---|
| Scene Graph / Hierarchical Modeling | `Node`, `children`, pewarisan transformasi melalui `save()`, `translate()`, `rotate()`, `scale()`, dan `restore()` | `renderer.py` → `Node.render()` |
| Procedural Modeling | Penyusunan akar, batang, daun, anakan, malai, cabang, dan bulir berdasarkan parameter fase | `renderer.py` → `build_scene()` |
| Transformasi 2D | Skala tinggi tanaman menurut input cm; daun dan malai mengikuti transformasi parent | `renderer.py` → `build_scene()`, `render_check_png()` |
| Kurva Bézier | Bentuk batang, akar, daun, dan cabang malai | `renderer.py` → `quad_to_cubic()`, `Batang`, `Daun`, `Akar` |
| Primitif & anotasi | `line_to()` untuk penggaris, tick, penanda tinggi, dan batas genangan | `renderer.py` → `_draw_ruler()`, `_draw_water_annotation()` |
| Gradasi warna | `LinearGradient` pada langit, tanah, batang dan daun; `RadialGradient` pada bulir | `renderer.py` → `draw_background()`, `Batang`, `Daun`, `Bulir` |
| UI/UX responsif | Grid, flexbox, panel, navigasi halaman, slider, dan fallback foto | `templates/index.html`, `static/style.css`, `static/app.js` |

## 9. Endpoint Aplikasi

- `GET /` – halaman utama.
- `GET /api/stage/<key>` – data fase dan Scene Graph lama.
- `GET /render/<key>.png` – ilustrasi empat fase lama.
- `GET /api/check?height_cm=60&bbox=0` – hasil klasifikasi dan rekomendasi.
- `GET /render/check.png?height_cm=60&bbox=0` – kanvas dinamis Cek Padimu.

## 10. Catatan

- Tidak membutuhkan database.
- Foto asli sengaja tidak dibuat otomatis; unggah dokumentasi padi asli ke direktori yang telah disediakan.
- Parameter bentuk grafis adalah ilustrasi. Tinggi input digunakan untuk menentukan skala visual dan kelas fase, bukan mengukur tanaman melalui kamera.
