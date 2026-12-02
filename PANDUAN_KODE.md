# Panduan memahami kode — Devfolio v3.4

Panduan ini ditujukan untuk mahasiswa yang baru belajar Flask. Tidak perlu menghafal semua baris kode; pahami alur data dan fungsi utama.

## 1. Tiga file Python utama

| File | Tugas |
| --- | --- |
| app.py | Mengatur URL, menerima permintaan, memanggil database, dan menampilkan halaman. |
| storage.py | Membuat tabel SQLite dan menjalankan SELECT, INSERT, UPDATE, DELETE. |
| content.py | Menentukan field setiap modul serta memvalidasi data. |

`templates/` berisi HTML + Jinja2; `static/css/site.css` mengatur tampilan; `static/js/site.js` mengatur interaksi browser.

## 2. Alur ketika pengunjung membuka website

```text
Browser membuka /
        ↓
Flask menjalankan fungsi index() di app.py
        ↓
storage.list_records() membaca data published dari SQLite
        ↓
render_template('index.html', ...) mengirim data ke Jinja2
        ↓
Browser menampilkan HTML, CSS, dan JavaScript
```

Decorator `@app.get('/')` menentukan URL yang menjalankan fungsi `index`. `render_template` menggabungkan template HTML dengan data Python. Di HTML, `{{ profile.title }}` menampilkan nama dan `{% for r in groups.projects %}` mengulang daftar proyek.

## 3. Alur admin

Tombol Admin di samping Let's Talk mengarah ke `/admin`. Decorator `@auth` memeriksa sesi login. Jika belum login, pengguna dialihkan ke `/admin/login`. Setelah password cocok dengan hash yang tersimpan, Flask membuat session. Logout membersihkan session.

## 4. Empat operasi CRUD

Contoh modul Skills. Modul lain memakai fungsi yang sama; `kind` menunjukkan jenis konten, misalnya `skills` atau `projects`.

| Operasi | URL admin | Fungsi storage | SQL |
| --- | --- | --- | --- |
| Create | GET/POST /admin/skills/new | create_record() melalui save() | INSERT |
| Read | GET /admin/skills | list_records() | SELECT |
| Update | GET/POST /admin/skills/1/edit | update_record() melalui save() | UPDATE |
| Delete | POST /admin/skills/1/delete | delete() | DELETE |

Angka 1 adalah contoh ID, bukan ID yang pasti ada pada database.

- GET untuk membuka halaman atau mengambil data.
- POST untuk mengirim formulir HTML.
- Form tambah dan edit berbagi template `edit.html`. Jika ID belum ada, `save()` memanggil `create_record()`. Jika sudah ada, `save()` memanggil `update_record()`.
- Sebelum data disimpan, `validate()` memeriksa input wajib, panjang teks, tanggal, URL, status dan urutan. Jika salah, halaman menampilkan pesan error.
- Setelah sukses, Flask mengarahkan kembali ke daftar data (`redirect`). Hal ini menghindari pengiriman form ulang saat refresh.
- Untuk REST API, GET membaca, POST menambah, PUT mengubah, DELETE menghapus. Endpoint API dipertahankan dari versi sebelumnya; form HTML tidak harus memakai API tersebut.

## 5. Struktur database

`records`: menyimpan konten. `id` adalah primary key, `kind` adalah jenis konten, `payload` adalah field konten dalam teks JSON, `status` menentukan draft/published, `sort_order` menentukan urutan, `updated_at` menyimpan waktu perubahan.

`users`: menyimpan akun admin dan hash password. `activity`: mencatat perubahan konten untuk dashboard.

Kenapa satu tabel records? Semua 12 modul bisa memakai satu alur CRUD dan data versi sebelumnya tetap kompatibel. Konsekuensinya, field setiap jenis tidak berupa kolom tersendiri. Ini bukan desain 12 tabel relasional terpisah.

`?` pada query SQL adalah placeholder untuk parameter; nilai pengguna tidak disambung langsung ke string SQL. `with db` melakukan commit saat sukses atau rollback saat terjadi exception.

## 6. Frontend

`base.html` adalah template dasar yang digunakan ulang. Navbar termasuk tombol Admin berada di file ini. `index.html` adalah Home. `work.html`, `skills.html`, `about.html`, `journey.html`, `achievements.html`, dan `contact.html` masing-masing merupakan halaman publik sendiri. `records.html` adalah komponen kartu. `admin_base.html` berisi sidebar admin, `manage.html` tabel, dan `edit.html` form.

CSS Grid mengatur layout poster dan daftar proyek, Flexbox merapikan navbar, variabel CSS menyimpan warna, dan media query menyesuaikan ukuran layar. Hard shadow dibuat dengan `box-shadow` tanpa blur. JavaScript menggunakan `getElementById`, `addEventListener`, fungsi, if, dan perulangan untuk tema, menu, filter, modal, salin email, cetak CV, konfirmasi hapus, dan animasi scroll.

## 7. Bagian keamanan (jangan dihapus untuk menyederhanakan kode)

- Password hashing: password tidak disimpan sebagai teks biasa.
- Session: menandai pengguna yang telah login.
- CSRF token: melindungi request yang mengubah data.
- Validasi server: memastikan data benar walaupun validasi HTML dilewati.
- Validasi upload: membatasi ukuran dan format gambar.
- SQL parameter: mencegah input diperlakukan sebagai perintah SQL.

## 8. Contoh penjelasan saat presentasi

“Aplikasi ini adalah portofolio dinamis. Flask menerima request dari browser, lalu mengambil data dari SQLite melalui storage.py. Data diteruskan ke template Jinja2 untuk ditampilkan. Admin bisa login dan melakukan CRUD melalui form. Setiap input divalidasi sebelum disimpan. Untuk desain, HTML menyusun konten, CSS membuat layout poster editorial dengan gaya neo-brutalism, dan JavaScript menangani interaksi seperti dark mode serta pencarian proyek.”

Urutan demo: homepage → klik Admin → login → Skills → Add New → isi nama dan kategori → pilih Published → Save → buka homepage → edit skill → hapus skill dengan konfirmasi. Jangan gunakan data personal sungguhan untuk demo penghapusan.

## 9. Cara menjelaskan perpindahan halaman

Contoh: saat klik Work, link HTML mengarah ke `/work`. Fungsi `work()` di app.py memanggil `public_page('work.html')` untuk membaca data published dan merender template.

Sebelum berpindah, fungsi `zoomDirection()` menentukan arah: jika URL tujuan `/`, hasilnya `out`; jika bukan, hasilnya `in`. JavaScript menyimpan arah dan URL pada `sessionStorage`, lalu memasang `data-zoom` pada elemen HTML. CSS `@keyframes` mengatur perubahan `transform: scale()` dan `opacity` pada `#main`. Setelah 450 ms animasi keluar dan 400 ms jeda overlay (850 ms total), `window.location.assign()` membuka URL baru. Script di `base.html` membaca arah tadi sebelum konten tampil, lalu CSS menjalankan animasi masuk 650 ms. Navbar tetap diam. Animasi dinonaktifkan jika pengguna memilih reduced motion. Tidak ada game engine atau AJAX.

### Calm loading overlay (v3.4)

HTML `base.html` berisi elemen `#page-loader` dengan gambar, nama halaman, dan tiga titik. Saat link diklik, `showLoadingPage()` memilih ikon dan judul dari `loadingPages` sesuai URL. Template Jinja2 menampilkan ikon dan nama yang sesuai pada halaman baru. CSS hanya menampilkan overlay ketika `data-zoom` aktif. `calm-cover` dan `calm-reveal` mengatur opacity selama 450 dan 650 ms. Tiga titik menggunakan `loader-pulse`; jeda 400 ms sengaja memberi waktu membaca label, bukan progres jaringan. Warna mengikuti tema dan navbar tidak berubah ukuran. Database tidak terlibat.
