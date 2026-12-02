# Devfolio — Neo-Brutalist Developer Portfolio v3.4

Portofolio/CV dinamis berbasis Python Flask. Graphic Systems: Neo-Brutalism editorial, ilustrasi teknis SVG, cobalt/vermilion/acid lime, halaman terpisah, light/dark mode dan transisi zoom in / zoom out. Terinspirasi prinsip visual [Toonfolio](https://astro.build/themes/details/toonfolio-playful-creative-portfolio-theme/), bukan salinan tema, ilustrasi, atau kode premium. Tidak memakai Astro, React, game engine, atau aset pixel world.

## Perubahan v3.4 — Soft Calm Transition
Overlay netral mengikuti tema, menampilkan ikon SVG, nama halaman tujuan dan tiga titik berdenyut. Zoom dan fade menutup halaman selama 450 ms, overlay ditahan penuh 400 ms, kemudian halaman tujuan terbuka selama 650 ms. Total terencana 1.500 ms di luar waktu pemuatan dokumen. Jeda 400 ms sengaja memberi waktu membaca label, bukan indikator progres jaringan. Untuk upgrade v3.3, ekstrak patch ke root proyek setelah backup; patch hanya mengubah CSS, JS dan dokumentasi. Reduced motion dan cetak tetap menonaktifkan overlay.

Section Explore the index dihapus dari Home; navbar dan tombol Explore work tetap tersedia. Halaman tujuan memakai zoom in, kembali ke Home memakai zoom out.
Kode Python, HTML, CSS dan JavaScript diformat ulang dan diberi komentar. Operasi INSERT dan UPDATE dipisah ke fungsi `create_record` dan `update_record`. Tombol Admin berada tepat di sebelah Let's Talk, termasuk mobile. Seluruh 12 modul, skema database dan proteksi admin dipertahankan. Baca [PANDUAN_KODE.md](PANDUAN_KODE.md) untuk memahami alur dan menyiapkan presentasi.

## Teknologi
Python 3.10+, Flask 3.1, SQLite, Jinja2, HTML/CSS/JavaScript, Pillow (validasi/konversi unggahan). Arial dan Courier New memakai font sistem, tanpa permintaan font eksternal.

## Instalasi Windows (PowerShell)
Ekstrak ZIP lalu buka folder `neo-brutalist-portfolio` di VS Code. Jalankan:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app:create_app init-admin
.\.venv\Scripts\python.exe -m flask --app app:create_app run
```

Saat mengetik password pada terminal, karakter tidak ditampilkan. Ketik password minimal 8 karakter dan Enter, lalu konfirmasi bila diminta. Tidak ada password default.

- Publik: http://127.0.0.1:5000/
- Admin: http://127.0.0.1:5000/admin
- CV: http://127.0.0.1:5000/cv (Print / Save as PDF)

## Upgrade dari versi sebelumnya (v1.1, v2.0, v2.1, v3.0, v3.1, v3.2 atau v3.3)
1. Hentikan server lama (Ctrl+C).
2. Backup folder `instance` lama secara utuh. Di dalamnya ada `portfolio.sqlite3`, `uploads`, dan `secret.key`.
3. Ekstrak v3.4 ke folder baru, jangan menimpa versi lama. Jika ingin mempertahankan data, **salin** folder `instance` ke root proyek baru sebelum menjalankan aplikasi. Skema tabel dan jenis modul tetap sama. Field tambahan `focus` dan `quote` bersifat opsional, tersimpan pada payload JSON.
4. Gunakan virtual environment versi baru dan install dependencies. Jika database lama sudah berisi admin, tidak perlu membuat admin lagi. Jalankan server.
5. Ubah nama website, greeting dan footer message di Website Settings bila masih mengandung konsep game. Ubah Profile untuk mengganti headline, portrait, availability, focus, motto. Pilih Published agar terlihat di halaman publik. Draft tidak muncul di halaman publik.
6. Jangan hapus proyek lama sebelum mengecek data dan fungsi v3.4. Jika gagal, hentikan v3.4 dan kembali ke backup lama. Salinan database yang digunakan v3.4 dapat berubah setelah pengeditan.

## Pengelolaan konten
12 modul: Profile, About Me, Education, Skills, Organization, Work Experience, Projects, Certifications, Achievements, Contact, Social Links, Website Settings. Setiap modul mendukung create/read/update/delete, validasi, status draft/published dan urutan tampilan. Modul singleton hanya menyimpan satu record pada suatu waktu. Profile, About, Contact, dan Settings dapat dihapus lalu dibuat ulang.

- Home: Profile (nama, headline, intro, availability, focus, portrait), About Me (currently learning), jumlah proyek published (otomatis). Motto dan lokasi muncul di About.
- Toolkit dan Skills: dari skill published. Tidak ada statistik pengalaman/klien fiktif.
- Project: thumbnail, kategori, deskripsi, stack, tahun, progress, masalah, solusi, kontribusi, hasil, GitHub, demo. Preview modal + detail URL `/projects/<id>`.
- Contact: email profesional, sosial media, CV dari data yang sama. CV bukan PDF tersimpan; pengguna dapat mencetak ke PDF.
- Upload: PNG/JPEG/WebP maksimum 5 MB; dikonversi ke WebP. Ilustrasi maker.svg bawaan adalah ilustrasi generik orisinal, bukan potret pengguna; upload foto/ilustrasi personal melalui Profile.
- Tema terang/gelap tersimpan lokal di browser (localStorage), dengan fallback preferensi sistem. Animasi menghormati prefers-reduced-motion. Tidak ada sprite, map, hidden memories atau gameplay. URL lama `/map`, `/memories`, `/world/<key>` mengarahkan ke portofolio baru.

## Struktur
```
app.py             # routing, autentikasi, REST API, upload, CSRF
content.py         # skema field dan validasi
storage.py         # SQLite dan CRUD
templates/         # halaman Jinja2 publik/admin
static/css/        # neo-brutalist design system
static/js/         # tema, filter, modal, menu, animasi
static/art/        # maker.svg, favicon dan enam ikon SVG orisinal
tests/             # unit + integrasi
tools/preview.py   # render HTML contoh offline (bukan server)
instance/          # dibuat otomatis; jangan commit ke Git
```

## API dan keamanan
Public `GET /api/<kind>` hanya mengembalikan konten published. Admin: `GET /api/admin/<kind>`, `POST /api/admin/<kind>`, `GET/PUT/DELETE /api/admin/<kind>/<id>`. Admin memerlukan session login; request mutasi perlu token CSRF (`GET /api/admin/csrf`, header `X-CSRF-Token`). Password di-hash Werkzeug; query SQL parameterized; server memvalidasi input dan gambar. Untuk deployment, gunakan WSGI production, HTTPS, `SECRET_KEY` yang aman, `COOKIE_SECURE=1`, penyimpanan persisten dan backup; Flask development server hanya untuk lokal.

## Halaman dan animasi

Home `/`, Work `/work`, Skills `/skills`, About `/about`, Journey `/journey`, Achievements `/achievements`, Contact `/contact`, CV `/cv`, detail proyek `/projects/<id>`, Admin `/admin`. Setiap URL publik memiliki fungsi Flask dan template HTML sendiri.

Saat link publik diklik, JavaScript memilih arah zoom berdasarkan URL: `/` berarti zoom out; tujuan publik lain berarti zoom in. CSS mengubah skala dan opacity konten selama 450 ms, ditambah jeda overlay 400 ms, kemudian `location.assign()` membuka URL baru. `sessionStorage` menyimpan arah dan URL sementara agar dokumen tujuan menampilkan animasi masuk selama 650 ms. Navbar tidak ikut zoom. Link admin, eksternal, tab baru, dan reduced motion tetap menggunakan navigasi biasa. Durasi jaringan tidak termasuk. Tidak menggunakan aset atau kode StarSavior.

## Pengujian
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Hasil pengujian v3.4 dicatat dalam `HASIL_UJI.md`. Pengujian integrasi Flask perlu dijalankan setelah memasang dependensi. Tidak ada deployment online.

Untuk preview statis dengan data ilustratif, jalankan `python tools/preview.py preview`. Ini bukan database atau backend. Data contoh hanya pada preview, bukan di database aplikasi. Untuk tugas, jalankan integration tests, isi data nyata, dan cek alur login, create/edit/delete, upload, draft/published, dan tampilan mobile pada browser sendiri.
