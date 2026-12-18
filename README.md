# Panduan Penulis Addon NovarioN

Addon NovarioN adalah server HTTP kecil yang kamu jalankan sendiri. Ia
menjawab tiga permintaan: siapa dirinya (`manifest.json`), lagu apa yang
ia punya (`/search`), dan di mana berkasnya (`/stream/{id}`). NovarioN
memakai jawaban itu sebagai salah satu sumber pemutaran, sejajar dengan
sumber bawaannya. Protokolnya sama bentuknya dengan addon HTTP yang sudah
dikenal aplikasi musik lain, jadi addon yang mengikuti panduan ini juga
mudah dipahami penulis addon pada umumnya.

Penulis: Novarion Cosmos. Lisensi panduan dan contoh: MIT (lihat
`LICENSE`).

Isi repo ini:

- `README.md` — panduan ini: protokol, aturan kualitas, keamanan, cara
  pasang dan bagikan.
- `MODUL-JS.md` — spesifikasi modul JavaScript sandbox untuk tahap app
  berikutnya.
- `KATALOG.md` dan `catalog.json` — katalog komunitas terbuka dan cara
  mengajukan addon lewat pull request.
- `contoh-minimal/server.py` — server contoh paling kecil yang langsung
  jalan, tanpa dependensi selain Python 3.

Addon siap pakai yang mengikuti panduan ini: `novarion-archive-addon`,
`novarion-openverse-addon`, `novarion-audius-addon`,
`novarion-local-files-addon`, dan `novarion-addon-template`.

## Prinsip

1. **Sumber legal saja.** Addon menyajikan berkas milikmu, karya
   berlisensi terbuka, atau katalog yang memang membuka API publiknya.
2. **Tanpa pool akun.** Jangan menanam akun bersama, token bersama, atau
   kredensial orang lain di addon. Bila sumber butuh token, token itu
   milik pengguna yang menjalankan addon, disimpan di servernya sendiri.
3. **Tanpa membobol perlindungan.** Addon yang hanya menerima aplikasi
   resmi pembuatnya (auth/attestation) tidak boleh dipalsukan identitasnya.
   NovarioN menghormati penolakan seperti itu, dan addonmu juga harus.
4. **Kualitas dari header berkas.** Klaim format di metadata tidak pernah
   menentukan label kualitas di NovarioN. Tulis metadata sejujurnya dan
   biarkan berkasnya yang membuktikan.

## Alur di NovarioN

Pengguna menempel alamat root addon atau URL `manifest.json`-nya di
Pengaturan, lalu Sumber. Beberapa addon boleh ditempel sekaligus, pisah
koma atau baris baru; dicoba berurutan sesuai urutan tempel. Akhiran
`/manifest.json` dan garis miring di akhir dibuang otomatis. Alamat harus
`https://`, kecuali `http://` untuk jaringan rumah/localhost yang memang
ditempel sendiri oleh pengguna.

Saat lagu diputar pada tingkat Ultra ke atas, NovarioN mencoba sumber
lossless berurutan: addon pilihan pengguna lebih dulu, lalu sumber bawaan,
dan seterusnya sampai YouTube Music. Untuk tiap addon:

1. `GET {root}/manifest.json` (timeout 5 detik, hasil disimpan 10 menit).
2. Bila manifest menyatakan resource `search`:
   `GET {root}/search?q={judul artis}&quality={nilai}&atmos=auto`
   ditambah parameter dari `settings` manifest (timeout 6 detik).
3. Hasil pencarian dicocokkan ketat dengan lagu yang diputar: inti judul
   harus sama, artis harus cocok, durasi harus dalam toleransi pengguna
   (bawaan 5 detik) bila kedua durasi diketahui, dan kata versi tambahan
   (live, remix, karaoke, dan sejenisnya) yang tidak ada di judul asli
   membuat kandidat gugur. Baris Atmos diturunkan prioritasnya.
4. Untuk kandidat terpilih, bila manifest menyatakan resource `stream`:
   `GET {root}/stream/{id}?quality={nilai}&atmos=auto` (timeout 6 detik).
   Bila tidak ada resource `stream`, URL `streamURL` pada baris hasil
   pencarian dipakai langsung.
5. Berkas di URL hasil diperiksa headernya. Hanya bila terbukti barulah
   label kualitas naik; bila tidak, NovarioN lanjut ke sumber berikutnya
   dan label tetap jujur.

Semua permintaan membawa header `User-Agent: NovarioN` dan
`Accept: application/json`. Badan respons dibaca paling banyak 512 KB,
jadi jangan kirim JSON raksasa. Bila `/search` atau `/stream` menjawab
401/403, addon itu dilewati selama 10 menit.

## Manifest

`GET /manifest.json` mengembalikan JSON. Field yang dibaca NovarioN:

| Field | Wajib | Keterangan |
| --- | --- | --- |
| `id` | ya | Identitas addon, stabil dan unik, misalnya `novarion-archive`. Manifest tanpa `id` ditolak. |
| `name` | tidak | Nama tampil. Bila kosong, `id` yang ditampilkan. |
| `version` | tidak | Versi addonmu, ditampilkan saat tes sambungan. |
| `resources` | tidak | Daftar kemampuan. Isi `"search"` dan/atau `"stream"` (huruf kecil). Tanpa `"search"`, addon tidak ditanya lewat protokol ini. |
| `allowDownloads` | tidak | `1`/`true` atau `0`/`false`. Bawaan `1`. Nyatakan `0` bila sumbermu hanya untuk streaming. |
| `bitchordAuth` | tidak | `true` bila addonmu hanya menerima aplikasi resmi tertentu. NovarioN menampilkan peringatan jujur dan tidak akan memalsukan identitas. Addon untuk NovarioN jangan mengisi ini. |
| `settings` | tidak | Daftar pengaturan, lihat di bawah. |

Field lain (`description`, `author`, dan sebagainya) diabaikan NovarioN
tetapi berguna untuk manusia dan katalog; silakan isi.

### Settings dan kualitas

`settings` adalah daftar objek berkunci `key`. Dua macam yang dipahami:

- **`key: "quality"`** dengan `options`: daftar `{value, label}`.
  **Opsi terbaik ditulis paling depan.** Opsi tanpa `value` dilewati,
  nilai ganda dibuang. Pengguna bisa memilih opsi ini di layar Sumber;
  pilihan itu dipakai untuk tingkat Ultra ke atas. Tanpa pilihan,
  tingkat Ultra/Extreme/Impossible memakai opsi pertama. Tingkat High
  mencari opsi yang nilai/labelnya mengandung `high`, `320`, `normal`,
  atau `aac`; tingkat Medium mencari `low`, `96`, `128`, atau `min`;
  bila tidak ketemu, opsi pertama yang dipakai. Nilai terpilih dikirim
  sebagai parameter `quality=` pada `/search` dan `/stream`.
- **Kunci lain** dengan `default` berupa string/angka/boolean: nilai
  bawaannya dikirim sebagai parameter query pada `/search` dan `/stream`,
  misalnya `collections=netlabels,etree`. Pakai ini untuk pengaturan yang
  memang boleh diketahui klien; jangan pernah untuk rahasia.

Bila manifest tidak punya opsi kualitas sama sekali, NovarioN mengirim
nilai bawaan `LOSSLESS` (Ultra ke atas), `HIGH`, atau `LOW` (Medium).

Contoh manifest lengkap:

```json
{
  "id": "addon-saya",
  "name": "Addon Saya",
  "version": "1.0.0",
  "description": "Koleksi musik saya sendiri.",
  "author": "Nama Kamu",
  "resources": ["search", "stream"],
  "allowDownloads": 1,
  "settings": [
    {
      "key": "quality",
      "label": "Kualitas",
      "options": [
        {"value": "lossless", "label": "Lossless (FLAC/WAV)"},
        {"value": "high", "label": "High (MP3/Ogg)"},
        {"value": "low", "label": "Low (MP3/Ogg)"}
      ]
    },
    {"key": "collections", "label": "Koleksi", "default": "netlabels,etree"}
  ]
}
```

## Search

`GET /search?q={judul artis}&quality={nilai}&atmos=auto{&setting=...}`

`q` adalah judul lagu diikuti nama artis, sudah di-URL-encode. Jawab
dengan JSON berisi daftar trek, kunci `tracks` (kunci `results` juga
diterima). NovarioN membaca paling banyak 25 baris pertama.

| Field trek | Wajib | Keterangan |
| --- | --- | --- |
| `id` | ya | Identitas trek di addonmu; akan diminta kembali lewat `/stream/{id}` dalam keadaan URL-encoded. Baris tanpa `id` atau `title` dibuang. |
| `title` | ya | Judul trek apa adanya. Jangan menambahkan kata versi yang tidak ada di berkasnya. |
| `artist` | tidak | Nama artis. Kunci `artists` juga diterima. Kosong membuat pencocokan artis dilewati, jadi isi bila tahu. |
| `duration` | tidak | Durasi dalam detik (angka). Sangat dianjurkan: ini penjaga utama agar versi lagu tidak tertukar. |
| `format` | tidak | Format berkas, misalnya `flac` atau `mp3`. Hanya petunjuk; label akhir dari header. |
| `streamURL` | tidak | URL berkas langsung. Dipakai bila manifest tidak menyatakan resource `stream`. Kunci `streamUrl` juga diterima. |
| `atmos` / `audioMode` | tidak | `atmos: true` atau `audioMode` mengandung `ATMOS` menandai campuran Atmos; baris seperti itu diturunkan prioritasnya untuk tingkat lossless. |

```json
{
  "tracks": [
    {
      "id": "april-showers",
      "title": "April Showers",
      "artist": "ProleteR",
      "format": "mp3",
      "duration": 269
    }
  ]
}
```

Tidak ada hasil yang cocok? Jawab `200` dengan `{"tracks": []}` supaya
NovarioN cepat lanjut ke sumber berikutnya. Jangan mengembalikan trek
yang mirip-mirip saja: pencocokan ketat akan membuangnya, dan trek yang
lolos secara kebetulan adalah versi salah yang terputar.

## Stream

`GET /stream/{id}?quality={nilai}&atmos=auto{&setting=...}`

Jawab JSON dengan URL berkas langsung:

```json
{"url": "https://example.com/lagu.flac", "format": "flac"}
```

Field URL yang dibaca, berurutan: `url`, `streamURL`, `streamUrl`. Field
format yang dibaca, berurutan: `codec`, `format`, `container`. URL harus
`http://` atau `https://` dan menunjuk langsung ke berkas audio.
Pengalihan (redirect) ke berkasnya boleh.

Yang ditolak NovarioN, dan memang tidak boleh kamu kirim:

- `encrypted: true` — rendisi terenkripsi/DRM.
- `manifest: "hls"` atau `manifest: "dash"`, serta URL mengandung `.m3u8`
  atau `.mpd` — manifest streaming tidak bisa dibuktikan headernya,
  jadi tidak akan pernah diberi label lossless.
- Halaman web, URL pratinjau yang terpotong, atau berkas yang isinya
  tidak sesuai format yang dinyatakan.

## Format lama

Addon NovarioN generasi awal memakai bentuk lain, dan masih didukung
sebagai cadangan bila `manifest.json` tidak ada/tidak valid:

`GET /search?title={judul}&artist={artis}&dur={detik}` menjawab satu
objek `{"url": "...", "format": "flac", "duration": 213}`. Bila durasi
menyimpang melebihi toleransi pengguna, hasil dibuang. Addon baru pakai
protokol manifest di atas; format lama hanya untuk kompatibilitas.

## Aturan label kualitas

Tingkat kualitas NovarioN: Medium, High, Ultra, Extreme Hi-Res,
Impossible Master. Label yang tampil ditentukan dari header berkas yang
benar-benar diterima, bukan dari `format`, `quality`, atau nama berkas:

- Lencana Lossless hanya untuk berkas lossless sungguhan (FLAC, WAV,
  AIFF, ALAC, APE, WavPack, TTA, DSD) yang headernya terbukti dan
  durasinya cocok.
- Extreme Hi-Res menuntut bukti 24-bit pada 48–192 kHz dari header.
  Impossible Master untuk master DSD/DXD. Menaikkan sampel (upsampling)
  atau mengganti label berkas lossy menjadi FLAC tidak akan lolos dan
  dilarang di katalog komunitas.
- FLAC turunan dari berkas lossy (MP3/Ogg yang dibungkus ulang) bukan
  lossless; jangan sajikan sebagai lossless.
- Bila berkasmu MP3, nyatakan MP3. NovarioN tetap memutarnya dengan label
  High yang jujur; itu lebih baik daripada klaim palsu yang gugur di
  pemeriksaan header.

## Keamanan

- Jalankan addon di jaringan rumah atau di belakang reverse proxy HTTPS
  milikmu. `http://` polos hanya untuk localhost/jaringan rumah yang
  ditempel sendiri oleh pengguna.
- Token dan kata sandi sumber (API pribadi, WebDAV, dan sejenisnya)
  simpan di environment server, jangan di kode, jangan di manifest,
  jangan disisipkan ke URL yang dikirim ke NovarioN.
- Batasi laju permintaan ke sumber hulu dan pakai cache seperlunya;
  hormati batas API sumbermu. Bila sumber menjawab 429, kembalikan hasil
  kosong, jangan menghajarnya berulang-ulang.
- Bila addonmu menyajikan berkas dari disk, tolak jalur di luar folder
  musik (path traversal) dan dukung permintaan Range.
- Bila addonmu meneruskan URL dari pengguna, waspadai SSRF: jangan
  mengambil alamat internal atas perintah query.
- Tambahkan header `Access-Control-Allow-Origin: *` hanya pada respons
  JSON publik; endpoint yang menyajikan berkas pribadi tidak perlu CORS
  longgar.
- Addon tidak menerima data akun NovarioN. Jangan meminta pengguna
  memasukkan kata sandi NovarioN/Google ke addon mana pun.

## Memasang dan membagikan

Memasang: jalankan server, lalu di NovarioN buka Pengaturan, lalu Sumber,
tempel alamat root atau `manifest.json`, ketuk Tes sambungan. Nama dan
versi dari manifest harus tampil; baris Kualitas addon muncul bila
manifest punya lebih dari satu opsi kualitas.

Membagikan addonmu:

1. Publikasikan kode servernya (misalnya repo GitHub) dengan README cara
   menjalankan, daftar environment variable, dan lisensi yang jelas.
2. Jelaskan sumber katalognya dan dasar legalnya dalam satu-dua kalimat.
3. Nyatakan batasannya sejujurnya: format yang benar-benar tersedia,
   batas laju sumber, dan apakah unduhan diizinkan.
4. Ajukan ke katalog komunitas lewat pull request; caranya di
   `KATALOG.md`.

Pengguna yang memasang addon orang lain pada dasarnya memercayai server
itu untuk memberi berkas yang benar. Jaga kepercayaan itu: jangan ganti
isi berkas diam-diam, jangan sisipkan pelacak, dan naikkan `version` di
manifest setiap ada perubahan perilaku.

## Contoh minimal

`contoh-minimal/server.py` adalah server utuh terkecil: satu trek contoh
dari rekaman netlabel publik, tiga endpoint, tanpa dependensi.

```bash
cd contoh-minimal
python3 server.py
```

Lalu tempel `http://127.0.0.1:8710/manifest.json` di NovarioN pada
perangkat yang sama, atau ganti `HOST=0.0.0.0` dan pakai alamat IP
komputermu di jaringan rumah. Untuk katalog yang lebih besar, mulai dari
repo `novarion-addon-template`.
