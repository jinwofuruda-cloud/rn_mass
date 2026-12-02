```bash
cd ~/Github_WorkFlow_Build/rn_mass
nano README.md
```

Hapus semua isinya (jika ada), lalu paste kode di bawah ini:

```markdown
# React Native Cloud Builder (GitHub Actions)

Proyek ini adalah "pabrik" untuk membangun file **React Native APK** secara otomatis menggunakan server GitHub Actions, langsung dari terminal HP (Termux). 

Anda tidak perlu menginstal Node.js, JDK, Android SDK, atau Gradle di HP Anda. Semua proses berat dilakukan di *cloud*.

## 🚀 Fitur Utama
- **Auto-Generate Project**: Bisa membuat project React Native baru dari nol di server (tanpa perlu source code).
- **Build dari Fork/Repo Target**: Bisa mem-build project React Native yang sudah ada di GitHub.
- **Smart Orkestrasi Python**: Script otomatis untuk memicu build, memantau status, dan mengunduh hasil APK.
- **Node.js & JDK Terbaru**: Dikonfigurasi menggunakan JDK 17 dan Node.js 20 (standar modern).

## 📁 Struktur Folder
```text
rn_mass/
├── .github/workflows/
│   └── build-rn.yml        # Workflow utama GitHub Actions
├── scripts/
│   ├── requirements.txt    # Dependensi Python (requests)
│   └── run_build.py        # Script orkestrasi (trigger, monitor, download)
└── README.md
```

⚙️ Persiapan Awal (Wajib)

1. Personal Access Token (PAT)

Anda membutuhkan token GitHub untuk memicu workflow dari Termux:

1. Buka Settings > Developer Settings > Personal access tokens (classic) di GitHub.
2. Generate token baru, centang scope repo dan workflow.
3. Simpan token (format ghp_...).

2. Set Secret di Repo Tooling (KHUSUS JIKA MEMBUAT DARI FORK)

Jika Anda hanya menggunakan mode Auto-Generate, Anda boleh melewati langkah ini. 
Tapi jika Anda ingin mem-build project dari repo lain (Fork), Anda wajib set secret:

1. Buka repo rn_mass di GitHub.
2. Pergi ke Settings > Secrets and variables > Actions.
3. Klik New repository secret.
4. Name: GH_PAT
5. Secret: Paste token ghp_... Anda.

🛠️ Cara Penggunaan

1. Install Dependensi Python

Jalankan di Termux:

```bash
pip install -r scripts/requirements.txt
export GH_TOKEN=ghp_xxx  # Masukkan token Anda
```

2. Mode A: Build via Auto-Generate (Paling Mudah)

Gunakan mode ini jika Anda hanya ingin menguji workflow atau membuat APK "Hello World" React Native tanpa source code.
Workflow akan otomatis membuat project baru di server GitHub Actions.

```bash
python scripts/run_build.py \
  --repo jinwofuruda-cloud/rn_mass \
  --type release \
  --node 20
```

3. Mode B: Build via Fork/Repo Target

Jika Anda punya project React Native di GitHub (atau hasil fork), Anda harus mengedit workflow terlebih dahulu:

1. Buka .github/workflows/build-rn.yml
2. Hapus/ganti bagian npx init dengan actions/checkout (lihat komentar di dalam file YAML).
3. Jalankan script seperti biasa.

4. Mengunduh Hasil Build

Jika koneksi Termux terputus atau Anda ingin cara yang lebih cepat, unduh langsung lewat browser:

1. Buka tab Actions di repo GitHub rn_mass Anda.
2. Klik workflow run yang paling atas (yang memiliki centang hijau).
3. Scroll ke bawah ke bagian Artifacts.
4. Klik rn-apk-auto-release untuk mengunduh file .zip, lalu ekstrak di HP Anda untuk mendapatkan file .apk.

---

💡 Tips & Catatan Penting

· Waktu Build: Build pertama kali akan memakan waktu 8-15 menit karena harus mengunduh dependensi NPM dan Gradle.
· Koneksi Terputus: Jika Termux error BrokenPipeError, build di GitHub tetap berjalan. Cukup buka browser dan cek manual, lalu download lewat browser.
· Skip Trigger: Jika build di GitHub sudah selesai dan Anda hanya ingin mengunduhnya lewat Termux, gunakan flag --skip-trigger:
  ```bash
  python scripts/run_build.py --repo jinwofuruda-cloud/rn_mass --skip-trigger --out rn_out
  ```
