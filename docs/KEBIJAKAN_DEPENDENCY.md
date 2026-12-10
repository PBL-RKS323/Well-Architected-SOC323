# Kebijakan dependency

- Python yang didukung: 3.11 dan 3.12.
- Dependency produksi dikunci di `requirements.txt`; alat test dan scan di `requirements-dev.txt`.
- Jalankan `pip-audit -r requirements.txt` pada pull request dan sebelum rilis.
- Update patch keamanan diprioritaskan. Update mayor wajib membaca changelog dan menjalankan test penuh.
- Jangan menambah dependency hanya untuk fungsi kecil yang sudah tersedia di standard library.
- Hasil scan dicatat dengan tanggal, commit, perintah, dan pengecualian. Pengecualian wajib punya alasan dan tanggal tinjau ulang.
