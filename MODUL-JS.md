# Spesifikasi Modul JavaScript NovarioN

Status: spesifikasi untuk tahap app berikutnya. Dokumen ini menetapkan
formatnya lebih dulu supaya penulis addon dan pengembang app mengacu ke
bentuk yang sama. Sampai dukungan modul JS dinyatakan rilis di catatan
rilis NovarioN, addon yang jalan adalah addon server HTTP sesuai
`README.md` di repo ini. Bentuk data modul JS sengaja dibuat sama persis
dengan protokol HTTP, jadi logika pencarian yang sama bisa dipakai di
kedua bentuk.

Penulis: Novarion Cosmos.

## Bentuk modul

Satu berkas JavaScript (`.js`) yang mengekspor satu objek bawaan:

```js
export default {
  id: "addon-saya",
  name: "Addon Saya",
  version: "1.0.0",
  description: "Koleksi musik saya sendiri.",
  author: "Nama Kamu",
  resources: ["search", "stream"],
  allowDownloads: 1,
  hosts: ["api.example.com", "cdn.example.com"],
  settings: [
    {
      key: "quality",
      label: "Kualitas",
      options: [
        { value: "lossless", label: "Lossless (FLAC/WAV)" },
        { value: "high", label: "High (MP3/Ogg)" }
      ]
    }
  ],
  async search(ctx) {
    const res = await ctx.fetch(
      "https://api.example.com/search?q=" + encodeURIComponent(ctx.query)
    );
    const data = await res.json();
    return {
      tracks: data.items.map((item) => ({
        id: String(item.id),
        title: item.title,
        artist: item.artist,
        format: item.format,
        duration: item.duration
      }))
    };
  },
  async stream(ctx, id) {
    const res = await ctx.fetch(
      "https://api.example.com/tracks/" + encodeURIComponent(id)
    );
    const data = await res.json();
    return { url: data.fileUrl, format: data.format };
  }
};
```

Aturan bentuk:

- `id` wajib, stabil, dan unik; modul tanpa `id` ditolak. `name`,
  `version`, `description`, `author` untuk tampilan dan katalog.
- `resources` berisi `"search"` dan/atau `"stream"`, sama seperti
  manifest HTTP. Tanpa `"stream"`, baris hasil pencarian wajib membawa
  `streamURL`.
- `settings` sama persis dengan manifest HTTP: kunci `quality` dengan
  `options` terbaik paling depan, kunci lain dengan `default`
  string/angka/boolean yang diteruskan ke `ctx.settings`.
- `hosts` wajib bila modul memakai `ctx.fetch`: daftar nama host persis
  yang boleh dihubungi. Host di luar daftar ditolak sebelum permintaan
  dikirim. Daftar ini ditampilkan ke pengguna sebelum modul diaktifkan.
- `search(ctx)` mengembalikan `{ tracks: [...] }` dengan field trek yang
  sama seperti protokol HTTP (`id` dan `title` wajib, `artist`,
  `duration` detik, `format`, `streamURL`, `atmos`).
- `stream(ctx, id)` mengembalikan `{ url, format }` dengan aturan yang
  sama: URL berkas langsung http/https, bukan HLS/DASH, bukan rendisi
  terenkripsi. Mengembalikan `null` berarti tidak ada berkas; NovarioN
  lanjut ke sumber berikutnya.
- Kesalahan di dalam modul (exception, timeout, bentuk jawaban salah)
  diperlakukan sebagai "tidak ada hasil", bukan sebagai crash.

## Konteks (ctx)

| Field | Isi |
| --- | --- |
| `ctx.query` | Judul lagu diikuti artis, sama seperti parameter `q` HTTP. |
| `ctx.title` | Judul lagu saja. |
| `ctx.artist` | Nama artis, bisa kosong. |
| `ctx.duration` | Durasi lagu yang diputar dalam detik, `0` bila tidak diketahui. |
| `ctx.quality` | Nilai kualitas terpilih dari opsi manifest modul. |
| `ctx.settings` | Objek nilai `default` dari `settings` selain `quality`. |
| `ctx.fetch(url, options)` | Satu-satunya jalan keluar jaringan, lihat batas di bawah. |

## Sandbox dan batas

Modul berjalan terisolasi dari app dan dari modul lain:

- Tanpa akses berkas, tanpa akses data akun, tanpa akses pengaturan
  NovarioN, tanpa DOM, tanpa `eval`/`Function`, tanpa impor modul lain.
  Satu berkas, satu ekspor.
- Jaringan hanya lewat `ctx.fetch`, hanya `https://`, hanya ke host di
  daftar `hosts`. Tanpa cookie dan tanpa header kredensial bawaan;
  header yang boleh diatur modul hanya `Accept` dan header `X-` biasa.
  Pengalihan ke host di luar daftar ditolak.
- Batas waktu tiap panggilan `search`/`stream`: 6 detik, sama seperti
  addon HTTP. Badan respons `ctx.fetch` paling banyak 512 KB.
- Batas memori dan CPU per panggilan diberlakukan app; modul yang
  melewatinya dihentikan dan diperlakukan sebagai tidak ada hasil.
- Modul tidak bisa menyimpan data antar panggilan selain lewat nilai
  yang dikembalikan. Tidak ada penyimpanan persisten untuk modul.
- URL berkas hasil `stream` tetap diperiksa headernya oleh NovarioN;
  aturan label kualitas di `README.md` berlaku penuh.

## Pemasangan dan kepercayaan

- Pengguna menempel URL berkas `.js` atau memilih berkas lokal di layar
  Sumber. Sebelum aktif, NovarioN menampilkan nama, penulis, versi, dan
  daftar `hosts` yang akan dihubungi modul; pengguna menyetujui secara
  eksplisit.
- App menyimpan salinan modul beserta hash-nya. Bila berkas di URL
  berubah, modul tidak diperbarui diam-diam: pengguna diminta menyetujui
  versi baru, dan perubahan daftar `hosts` ditampilkan menonjol.
- Modul dari katalog komunitas mencantumkan hash berkasnya di entri
  katalog, supaya yang terpasang bisa dicocokkan dengan yang ditinjau.
- Aturan sumber legal, tanpa pool akun, dan tanpa membobol perlindungan
  berlaku sama seperti addon HTTP. Token pribadi pengguna, bila suatu
  saat didukung, dimasukkan lewat pengaturan app dan hanya diteruskan
  ke host yang dinyatakan modul; token tidak pernah ditanam di kode
  modul yang dibagikan.

## Kesesuaian dengan protokol HTTP

| Protokol HTTP | Modul JS |
| --- | --- |
| `GET /manifest.json` | Field `id`/`name`/`version`/`resources`/`settings` pada ekspor |
| `GET /search?q=&quality=&atmos=auto` | `search(ctx)` |
| `GET /stream/{id}?quality=` | `stream(ctx, id)` |
| Jawaban `{tracks: [...]}` | Nilai balik `search` |
| Jawaban `{url, format}` | Nilai balik `stream` |
| 401/403 lalu jeda 10 menit | Exception/timeout berulang lalu jeda yang sama |

Penulis yang sudah punya addon HTTP bisa memindahkan logika pencariannya
ke modul JS tanpa mengubah bentuk datanya, dan sebaliknya.
