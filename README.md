Portofolio/CV dinamis berbasis Python Flask. 


Overlay netral mengikuti tema, nama halaman tujuan dan tiga titik berdenyut. Zoom dan fade menutup halaman selama 450 ms, overlay ditahan penuh 400 ms, kemudian halaman tujuan terbuka selama 650 ms. Total terencana 1.500 ms di luar waktu pemuatan dokumen. Jeda 400 ms sengaja memberi waktu membaca label, bukan indikator progres jaringan.

Halaman tujuan memakai zoom in, kembali ke Home memakai zoom out.
Kode Python, HTML, CSS dan JavaScript diformat ulang dan diberi komentar. Operasi INSERT dan UPDATE dipisah ke fungsi `create_record` dan `update_record`. Tombol Admin berada tepat di sebelah Let's Talk, termasuk mobile. Seluruh 12 modul, skema database dan proteksi admin dipertahankan.

Python 3.10+, Flask 3.1, SQLite, Jinja2, HTML/CSS/JavaScript, Pillow (validasi/konversi unggahan). Arial dan Courier New memakai font sistem, tanpa permintaan font eksternal.

## Instalasi Windows (PowerShell)
Ekstrak ZIP lalu buka folder `PORTOFOLIO` di VS Code. Jalankan:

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

## Pengelolaan konten
12 modul: Profile, About Me, Education, Skills, Organization, Work Experience, Projects, Certifications, Achievements, Contact, Social Links, Website Settings. Setiap modul mendukung create/read/update/delete, validasi, status draft/published dan urutan tampilan. Modul singleton hanya menyimpan satu record pada suatu waktu. Profile, About, Contact, dan Settings dapat dihapus lalu dibuat ulang.

- Home: Profile (nama, headline, intro, availability, focus, portrait), About Me (currently learning), jumlah proyek published (otomatis). Motto dan lokasi muncul di About.
- Toolkit dan Skills: dari skill published. Tidak ada statistik pengalaman/klien fiktif.
- Project: thumbnail, kategori, deskripsi, stack, tahun, progress, masalah, solusi, kontribusi, hasil, GitHub, demo. Preview modal + detail URL `/projects/<id>`.
- Contact: email profesional, sosial media, CV dari data yang sama. CV bukan PDF tersimpan; pengguna dapat mencetak ke PDF.
- Upload: PNG/JPEG/WebP maksimum 100 MB; dikonversi ke WebP. Upload foto/ilustrasi personal melalui Profile.
- Tema terang/gelap tersimpan lokal di browser (localStorage), dengan fallback preferensi sistem. Animasi menghormati prefers-reduced-motion.
## Struktur
```
app.py             # routing, autentikasi, REST API, upload, CSRF
content.py         # skema field dan validasi
storage.py         # SQLite dan CRUD
templates/         # halaman Jinja2 publik/admin
static/css/        # stylesheet
static/js/         # tema, filter, modal, menu, animasi
static/art/        # foto desain
tests/             # unit + integrasi
tools/preview.py   # render HTML contoh offline (bukan server)
instance/          # dibuat otomatis; jangan commit ke Git
```

## API dan keamanan
Public `GET /api/<kind>` hanya mengembalikan konten published. Admin: `GET /api/admin/<kind>`, `POST /api/admin/<kind>`, `GET/PUT/DELETE /api/admin/<kind>/<id>`. Admin memerlukan session login; request mutasi perlu token CSRF (`GET /api/admin/csrf`, header `X-CSRF-Token`). Password di-hash Werkzeug; query SQL parameterized; server memvalidasi input dan gambar. Untuk deployment, gunakan WSGI production, HTTPS, `SECRET_KEY` yang aman, `COOKIE_SECURE=1`, penyimpanan persisten dan backup; Flask development server hanya untuk lokal.

## Halaman dan animasi

Home `/`, Work `/work`, Skills `/skills`, About `/about`, Journey `/journey`, Achievements `/achievements`, Contact `/contact`, CV `/cv`, detail proyek `/projects/<id>`, Admin `/admin`. Setiap URL publik memiliki fungsi Flask dan template HTML sendiri.

Saat link publik diklik, JavaScript memilih arah zoom berdasarkan URL: `/` berarti zoom out; tujuan publik lain berarti zoom in. CSS mengubah skala dan opacity konten selama 450 ms, ditambah jeda overlay 400 ms, kemudian `location.assign()` membuka URL baru. `sessionStorage` menyimpan arah dan URL sementara agar dokumen tujuan menampilkan animasi masuk selama 650 ms. Navbar tidak ikut zoom. Link admin, eksternal, tab baru, dan reduced motion tetap menggunakan navigasi biasa. Durasi jaringan tidak termasuk. 
