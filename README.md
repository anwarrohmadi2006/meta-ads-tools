# 🎯 Meta Ads Tools — Video Merger & Folder Separator

> Tools otomatis untuk strategi **A/B Testing iklan Meta Ads** (Facebook & Instagram) berdasarkan metode Hook × Body × CTA.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![ffmpeg](https://img.shields.io/badge/ffmpeg-6.0+-green.svg)](https://ffmpeg.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📖 Tentang

Strategi ini berdasarkan fakta bahwa **80% ad spend budget habis di 5 detik pertama** karena orang swipe/skip jika tidak tertarik. Solusinya: test **HOOK variant** jauh lebih banyak dari BODY/CTA-nya.

```
Total Video = Total Varian Hook × Total Varian Body × Total Varian CTA
```

**Contoh:** 5 hook × 3 body × 1 CTA = **15 video iklan** siap upload

Tools ini mengotomatisasi proses penggabungan video dan pengorganisasian file yang sangat melelahkan jika dilakukan manual.

---

## 🚀 Fitur

### Video Merger (`video_merger.py`)
- ✅ Gabungkan semua kombinasi Hook × Body × CTA secara otomatis
- ✅ Normalisasi resolusi & frame rate (1080p, 30fps)
- ✅ Mode `--dry-run` untuk cek kombinasi sebelum proses
- ✅ Skip file yang sudah diproses (idempotent)
- ✅ Progress bar real-time
- ✅ Error handling per-clip (tidak gagal total jika 1 clip bermasalah)

### Folder Separator (`folder_separator.py`)
- ✅ Pisahkan video hasil merge ke folder per Ad Set
- ✅ Dukungan config JSON untuk mapping otomatis
- ✅ Mode interaktif untuk assign manual
- ✅ Pattern matching (`hook_01__*`, `hook_02__body_*`)
- ✅ Copy atau Move mode
- ✅ Folder `_unassigned` untuk video yang belum di-assign

---

## 📋 Persyaratan

| Dependency | Version | Install |
|------------|---------|---------|
| Python | 3.10+ | [python.org](https://python.org) |
| ffmpeg | 6.0+ | `apt install ffmpeg` / `brew install ffmpeg` |

Tidak ada dependency Python tambahan — menggunakan standar library saja.

---

## 📦 Instalasi

```bash
git clone https://github.com/YOUR_USERNAME/meta-ads-tools.git
cd meta-ads-tools
```

---

## 🎬 Cara Pakai

### Struktur Folder Awal

```
project/
├── HOOK/
│   ├── hook_01.mp4    ← "Kamu tau gak, 90% orang salah pakai produk ini..."
│   ├── hook_02.mp4    ← "STOP! Sebelum kamu beli, tonton ini dulu..."
│   ├── hook_03.mp4    ← "Aku udah coba 30 hari dan hasilnya..."
│   └── hook_04.mp4    ← "Kenapa semua influencer pakai ini?"
├── BODY/
│   ├── body_01.mp4    ← Penjelasan produk / value proposition
│   ├── body_02.mp4    ← Testimoni / social proof
│   └── body_03.mp4    ← Demo / tutorial singkat
└── CTA/
    ├── cta_01.mp4     ← "Klik link di bio sekarang!"
    └── cta_02.mp4     ← "Stok terbatas, order sekarang!"
```

> **⚠️ Tips Penting:** Pastikan setiap Hook, Body, dan CTA bisa ditukar-tukar tanpa merusak koherensi iklan. Gunakan **kalimat jembatan (bridge)** di baris setelah hook agar transisi terasa mulus.

---

### Langkah 1: Video Merger

Gabungkan semua kombinasi:

```bash
# Cek dulu kombinasi yang akan dibuat (tidak memproses)
python3 video_merger.py \
  --hook ./HOOK \
  --body ./BODY \
  --cta ./CTA \
  --dry-run
```

Output:
```
📊 Total kombinasi: 4 hook × 3 body × 2 cta = 24 video

🔍 Dry run - menampilkan kombinasi tanpa memproses:

  → hook_01__body_01__cta_01.mp4
  → hook_01__body_01__cta_02.mp4
  → hook_01__body_02__cta_01.mp4
  ...
```

Jika sudah yakin, proses semua:

```bash
python3 video_merger.py \
  --hook ./HOOK \
  --body ./BODY \
  --cta ./CTA \
  --output ./merged
```

#### Parameter

| Parameter | Required | Default | Deskripsi |
|-----------|----------|---------|-----------|
| `--hook` | ✅ | — | Folder berisi video Hook |
| `--body` | ✅ | — | Folder berisi video Body |
| `--cta` | ✅ | — | Folder berisi video CTA |
| `--output` / `-o` | ❌ | `./merged` | Folder output |
| `--dry-run` | ❌ | `false` | Tampilkan kombinasi tanpa memproses |

---

### Langkah 2: Folder Separator

Pisahkan video hasil merge ke folder per Ad Set.

#### Opsi A: Pakai Config JSON

Buat file `adsets.json`:

```json
[
  {
    "name": "AdSet_Pria_25-35",
    "pattern": "hook_01__*,hook_02__*"
  },
  {
    "name": "AdSet_Wanita_25-35",
    "pattern": "hook_03__*,hook_04__*"
  },
  {
    "name": "AdSet_Remarketing",
    "files": [
      "hook_01__body_01__cta_01.mp4",
      "hook_02__body_02__cta_01.mp4"
    ]
  }
]
```

Jalankan:

```bash
python3 folder_separator.py \
  --input ./merged \
  --config adsets.json \
  --output ./adsets
```

#### Opsi B: Mode Interaktif

```bash
python3 folder_separator.py \
  --input ./merged \
  --interactive \
  --output ./adsets
```

Tool akan menampilkan setiap video satu per satu dan meminta nama Ad Set.

#### Parameter

| Parameter | Required | Default | Deskripsi |
|-----------|----------|---------|-----------|
| `--input` / `-i` | ✅ | — | Folder berisi video merged |
| `--output` / `-o` | ❌ | `./adsets` | Folder output |
| `--config` / `-c` | ❌* | — | File JSON konfigurasi Ad Set |
| `--interactive` | ❌* | — | Mode interaktif |
| `--copy` | ❌ | `false` | Copy file (bukan move) |

*Pilih salah satu: `--config` atau `--interactive`

---

### Langkah 3: Upload ke Meta Ads Manager

1. Buka [Meta Ads Manager](https://ads.facebook.com)
2. Buat campaign baru atau edit yang existing
3. Setiap folder Ad Set → upload ke Ad Set yang sesuai di Meta
4. Set audience targeting sesuai nama Ad Set
5. Jalankan iklan! 🚀

> **💡 Bonus Tip:** Gunakan [adsuploader.com](https://adsuploader.com) untuk bulk upload otomatis ke Meta Ads Manager (ada free trial 7 hari).

---

## 🔧 Workflow Lengkap

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐     ┌────────────┐
│  1. SIAPKAN │────▶│  2. MERGE    │────▶│  3. SEPARATE │────▶│ 4. UPLOAD  │
│  HOOK/BODY/ │     │  video_      │     │  folder_     │     │  ke Meta   │
│  CTA clips  │     │  merger.py   │     │  separator.py│     │  Ads       │
└─────────────┘     └──────────────┘     └──────────────┘     └────────────┘
      │                    │                    │                    │
  Edit di CapCut      Semua kombinasi      Organisir per        Upload per
  Export per clip     tergabung otomatis   Ad Set targeting     Ad Set
```

---

## 💡 Tips & Best Practices

### Editing (CapCut)
- Edit semua HOOK dalam 1 file CapCut, gunakan **Compound Clips** (1 compound = 1 hook variant)
- Setelah selesai, select all compound clips → export sekaligus (bulk export)
- Rekomendasi: **1080p, 30fps**

### Scripting
- Total durasi sebaiknya **di bawah 1 menit**
- Hook harus kuat di 2-3 detik pertama
- Pastikan setiap variant bisa ditukar tanpa merusak alur cerita
- Gunakan **bridge sentence** setelah hook untuk transisi mulus

### Meta Ads
- 1 Ad Set maksimal **50 Ads** (untuk akun baru)
- Total active ads sekitar **250 Ads** untuk akun fresh
- Untuk akun besar/skala tinggi, Meta bisa handle hingga ribuan ads
- **Install Meta Pixel** jika redirect ke website untuk tracking conversion
- Jalankan **content organik** dulu → populate custom audience → buat lookalike audience
- Jangan terlalu spesifik dengan targeting — **content ad creative adalah targeting terbaik**
- Biarkan Meta AI yang cari audience yang relevan

---

## 📁 Struktur Project

```
meta-ads-tools/
├── video_merger.py        ← Tool 1: Gabung video
├── folder_separator.py    ← Tool 2: Organisir ke Ad Set
├── adsets_sample.json     ← Contoh config Ad Set
├── LICENSE                ← MIT License
└── README.md              ← Dokumentasi ini
```

---

## 🐛 Troubleshooting

| Masalah | Solusi |
|---------|--------|
| `ffmpeg not found` | Install ffmpeg: `apt install ffmpeg` atau `brew install ffmpeg` |
| Video output tidak ada suara | Pastikan semua clip punya audio track |
| Resolusi tidak konsisten | Tool auto-normalize ke 1080x1920 (portrait) |
| Proses lambat | Normalisasi clip butuh waktu. Untuk batch besar, pertimbangkan GPU encoding |
| File terlewati saat re-run | Tool bersifat idempotent — file yang sudah ada di-skip. Hapus file lama jika ingin re-process |

---

## 📄 License

MIT License — bebas digunakan, dimodifikasi, dan didistribusikan.

---

## 🙏 Credits

Strategi A/B testing Meta Ads berdasarkan tutorial dari **[@jasonnthn](https://instagram.com/jasonnthn)**

---

<div align="center">

**⭐ Star repo ini jika bermanfaat!**

Made with 🤖 by OpenClaw

</div>
