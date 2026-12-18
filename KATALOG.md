# Katalog Addon Komunitas NovarioN

Katalog ini daftar terbuka addon yang boleh dipasang pengguna NovarioN.
Isinya ada di `catalog.json` di repo ini. Katalog hanya menunjuk ke
addon; berkas musik tetap datang dari server atau modul masing-masing
addon, dan label kualitas tetap ditentukan NovarioN dari header berkas.

Penulis: Novarion Cosmos.

## Jenis entri

- **`self-hosted`** — pengguna menjalankan server addonnya sendiri dari
  repo sumber. Entri mencantumkan `sourceRepo`; `manifestUrl` kosong.
  Ini jenis yang dianjurkan: tidak ada server bersama, tidak ada akun
  bersama.
- **`hosted`** — server addon berjalan di alamat publik. Entri wajib
  mencantumkan `manifestUrl` HTTPS yang hidup. Pengelola server
  bertanggung jawab atas isi dan batas lajunya.
- **`js-module`** — modul JavaScript sesuai `MODUL-JS.md`. Entri
  mencantumkan `moduleUrl` dan `sha256` berkasnya. Jenis ini berlaku
  setelah dukungan modul JS rilis di app.

## Format entri

Satu entri di daftar `addons` pada `catalog.json`:

```json
{
  "id": "addon-saya",
  "name": "Addon Saya",
  "description": "Satu-dua kalimat: sumber katalognya apa dan dasar legalnya.",
  "author": "Nama Kamu",
  "kind": "self-hosted",
  "sourceRepo": "nama-repo-addon-saya",
  "manifestUrl": null,
  "license": "MIT",
  "tags": ["lossless", "lokal"],
  "quality": ["lossless", "high", "low"],
  "added": "2026-12-18"
}
```

| Field | Wajib | Keterangan |
| --- | --- | --- |
| `id` | ya | Sama dengan `id` di manifest addon, unik di katalog. |
| `name` | ya | Nama tampil. |
| `description` | ya | Sumber katalog dan dasar legalnya, jujur dan singkat. |
| `author` | ya | Nama penulis/pengelola. |
| `kind` | ya | `self-hosted`, `hosted`, atau `js-module`. |
| `sourceRepo` | untuk self-hosted | Nama repo sumber; URL lengkap diisi setelah repo terbit. |
| `sourceUrl` | tidak | URL repo sumber bila sudah terbit. |
| `manifestUrl` | untuk hosted | URL `manifest.json` HTTPS yang hidup. |
| `moduleUrl`, `sha256` | untuk js-module | URL berkas `.js` dan hash SHA-256-nya. |
| `license` | ya | Lisensi kode addon, misalnya `MIT`. |
| `tags` | tidak | Kata kunci bebas, huruf kecil. |
| `quality` | tidak | Nilai opsi kualitas manifest, terbaik paling depan. |
| `added` | ya | Tanggal masuk katalog, `YYYY-MM-DD`. |

## Syarat masuk katalog

Addon diterima bila semua ini terpenuhi:

1. Sumbernya legal: berkas milik pengguna, karya berlisensi terbuka,
   atau API publik resmi dari katalognya. Sebutkan dasarnya di
   `description`.
2. Tanpa pool akun, tanpa token/kredensial bersama yang ditanam, tanpa
   membobol auth/attestation/DRM, tanpa scraping yang melanggar syarat
   layanan sumbernya.
3. Metadata jujur: format dan durasi sesuai berkas, tidak ada label
   lossless untuk berkas lossy, tidak ada upsampling yang disamarkan.
4. Protokol sesuai `README.md`: manifest valid, pencarian menjawab
   daftar kosong bila tidak cocok, stream menunjuk berkas langsung.
5. Kode sumber terbuka dengan lisensi jelas dan README cara menjalankan,
   termasuk daftar environment variable. Rahasia tidak ada di repo.
6. Menghormati batas laju sumber hulu dan memakai cache seperlunya.

Addon yang melanggar syarat di atas dikeluarkan dari katalog. Katalog
bukan jaminan isi: pengguna tetap memasang addon atas keputusannya
sendiri, dan NovarioN tetap memeriksa header berkas sebelum memberi
label kualitas.

## Mengajukan lewat pull request

1. Fork repo dokumentasi ini.
2. Tambahkan satu entri addonmu ke daftar `addons` di `catalog.json`,
   urut abjad berdasarkan `id`. Perbarui field `updated` di akar berkas
   ke tanggal pengajuan.
3. Pastikan JSON valid, misalnya `python3 -m json.tool catalog.json`.
4. Buka pull request dengan judul `Katalog: tambah {nama addon}` dan isi:
   tautan repo sumber, sumber katalog dan dasar legalnya, format yang
   benar-benar tersedia, dan hasil tes manifest/search/stream dari
   servermu (keluaran `test_addon.py` atau setaranya).
5. Peninjau memeriksa syarat masuk di atas dan mencoba manifest-nya.
   Perubahan yang diminta dijawab di pull request yang sama.

Mengubah entri yang sudah ada (alamat pindah, versi baru, deskripsi
diperbarui) juga lewat pull request dengan cara yang sama. Menghapus
addonmu sendiri cukup dengan pull request penghapusan entri.
