from pathlib import Path
import pandas as pd

# 1. Tentukan lokasi input (hasil tahap 2) dan output analisis
BASE_DIR = Path(__file__).resolve().parent.parent
IN_FILE = BASE_DIR / "data" / "processed" / "02_teks_terstandarisasi.csv"
OUT_FILE = BASE_DIR / "data" / "analysis" / "03_ringkasan_kategori.csv"

OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 2. Baca data yang sudah terstandarisasi
df = pd.read_csv(IN_FILE)

# 3. Hitung nilai transaksi dan ringkas per kategori
df["total_nilai"] = df["quantity"] * df["price"]
ringkasan = (
    df.groupby("category", as_index=False)
    .agg(
        jumlah_transaksi=("invoice_no", "count"),
        total_kuantitas=("quantity", "sum"),
        total_nilai=("total_nilai", "sum"),
        rata_rata_usia=("age", "mean"),
    )
    .sort_values(by="total_nilai", ascending=False)
)

ringkasan["rata_rata_usia"] = ringkasan["rata_rata_usia"].round(2)

# 4. Simpan hasil analisis ke CSV tanpa kolom index
ringkasan.to_csv(OUT_FILE, index=False)
print(f"Tersimpan di: {OUT_FILE}")