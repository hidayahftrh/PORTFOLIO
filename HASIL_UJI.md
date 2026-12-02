# Hasil uji v3.4

- 10 unit test lulus (termasuk CRUD SQLite 12 modul); 6 integration test Flask dilewati karena Flask tidak terpasang.
- Sintaks JavaScript lulus node --check.
- Mock JavaScript: timer 850 ms, navigasi Home → Work → Home, seluruh pemetaan ikon/judul, pengecualian admin dan reduced motion lulus.
- Chromium offline dengan HTML fixture versi sebelumnya (template tidak berubah) dan CSS/SVG asli versi baru: 4 fase zoom/overlay pada light/dark, durasi 450/650 ms, opacity/skala, mobile, print, reduced motion lulus.
- Navigasi lintas URL dengan server Flask belum diuji langsung. Jeda overlay 400 ms disengaja; total target 1.500 ms di luar pemuatan halaman.
