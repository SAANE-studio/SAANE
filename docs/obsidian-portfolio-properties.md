# SAANE Portfolio dari Obsidian

Image caption syntax for Portfolio and Research: [Image captions](image-captions.md).

## Mengisi tabel Location / Design / Year

Edit Properties pada note proyek di Obsidian, bukan file hasil sinkron di Hugo:

| Property | Tipe di Obsidian | Fungsi |
| --- | --- | --- |
| `title` | Text | Judul halaman, banner, dan daftar Portfolio. |
| `location` | Text | Baris Location di tabel kanan. Contoh: Jakarta. |
| `design` | Text | Baris Design: nama studio/perancang. Contoh: SAANE. |
| `year` | Number | Baris Year. Contoh: 2026. |
| `construction` | Text | Baris Construction opsional; isi keterangan konstruksi yang ingin ditampilkan. |
| `subtitle` | Text | Teks pendamping judul pada banner. |
| `project_number` | Text | Nomor proyek pada banner. Gunakan Text agar `01` tidak menjadi `1`. |
| `categories` | List | Klasifikasi proyek; saat ini tidak otomatis menciptakan filter baru di Portfolio. |
| `hero` | Text | Referensi gambar utama CADANGAN. Pada importer saat ini, gambar pertama dalam isi note lebih diprioritaskan. |
| `hero_alt` | Text | Deskripsi gambar untuk aksesibilitas dan saat gambar gagal dimuat; bukan caption. Kosong akan memakai judul proyek. |
| `hero_position` | Text, opsional | Posisi crop gambar banner, misalnya `center center` atau `center top`. |
| `featured` | Checkbox | Penanda proyek unggulan. Saat ini hanya menghasilkan atribut data-featured pada daftar; belum mengubah urutan, ukuran, atau tampilan. Aman dibiarkan mati. |
| `draft` | Checkbox | ON: hanya masuk preview yang menyertakan draft. OFF: dapat masuk build publik bila publish juga ON. |
| `publish` | Checkbox | Mengizinkan sinkron ke proyek website. Bukan tombol upload ke internet. OFF menarik proyek terkelola dari keluaran publik. |
| `website_section` | Text | Harus `projects`, bukan `portfolio` atau `research`. |
| `slug` | Text | Identitas URL yang unik, huruf kecil dengan tanda hubung. Jangan ubah untuk proyek yang sudah terkelola tanpa migrasi mapping. |

Tabel hanya muncul pada komponen `project-intro`. Field kosong tidak ditampilkan. Tidak perlu menulis ulang tabel Markdown atau HTML.

```markdown
{{< project-intro >}}
Deskripsi proyek paragraf pertama.

Deskripsi proyek paragraf kedua.
{{< /project-intro >}}
```

## Membuat proyek baru

1. Buat note baru di folder Portofolio dan beri nama proyek.
2. Jalankan command palette `Templates: Insert template`, lalu pilih `SAANE Portfolio`.
3. Isi Properties. Ganti placeholder gambar dengan file yang benar di vault.
4. Isi deskripsi di dalam `project-intro`.
5. Aktifkan `publish`; biarkan `draft` aktif untuk preview lokal.
6. Jalankan preview SAANE yang sudah tersedia. Buka http://127.0.0.1:1313/SAANE/portofolio.html.
7. Jika siap masuk build publik, matikan `draft`. Git commit/push/deployment tetap langkah terpisah.

Template aman secara default: `publish: false`, `draft: true`. Jangan mengaktifkan publish pada file template itu sendiri.

## Proyek yang sudah ada

Jangan masukkan template proyek penuh ke note yang sudah memiliki Properties karena akan menggandakan frontmatter. Edit Properties melalui panel Obsidian. Template `SAANE Project Intro` hanya menambahkan blok deskripsi dan tabel; gunakan hanya jika note belum punya `project-intro`.

Untuk Cendrawasih, isi `location: Jakarta`, `design: SAANE`, `year: 2026` pada note `Portofolio/Cendrawasih Sport Center.md`. Jangan mengganti isi narasi, slug, atau gambar hanya untuk menampilkan metadata.

## Hero dan hero_alt

`hero` adalah gambar, sedangkan `hero_alt` adalah deskripsi teks gambar. Contoh alt: "Perspektif eksterior Cendrawasih Sport Center dengan fasad vertikal dan plaza pejalan kaki."

Perilaku importer yang dipertahankan: gambar Markdown/embed pertama dalam body menjadi hero; jika tidak ada, gunakan editorial-image pertama; jika keduanya tidak ada, gunakan property hero. Jadi mengubah hero saja belum mengganti banner jika gambar body pertama masih ada. Tidak ada perubahan perilaku publikasi/gambar dalam pemasangan template ini.

## Status publikasi

| publish | draft | Hasil |
| --- | --- | --- |
| OFF | Apa pun | Tidak disinkron sebagai proyek aktif; proyek terkelola sebelumnya ditarik. |
| ON | ON | Terlihat di preview lokal, tidak masuk build Hugo produksi biasa. |
| ON | OFF | Dapat masuk build publik; belum otomatis diunggah ke internet. |

`featured` tidak memengaruhi ketiga status ini.
