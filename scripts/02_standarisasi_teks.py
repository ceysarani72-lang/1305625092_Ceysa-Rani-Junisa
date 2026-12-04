from pathlib import Path
import pandas as pd

# 1. Tentukan lokasi input (hasil tahap 1) dan output tahap 2
BASE_DIR = Path(__file__).resolve().parent.parent
IN_FILE = BASE_DIR / "data" / "processed" / "01_tanpa_duplikat.csv"
OUT_FILE = BASE_DIR / "data" / "processed" / "02_teks_terstandarisasi.csv"

OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 2. Baca hasil tahap sebelumnya
df = pd.read_csv(IN_FILE)

# 3. Hapus spasi berlebih di awal dan akhir pada semua kolom teks
kolom_teks = df.select_dtypes(include=["object", "string"]).columns
for col in kolom_teks:
    df[col] = df[col].astype("string").str.strip()

# 4. Samakan format kapitalisasi kategori dengan str.title()
kolom_kategori = ["gender", "category", "payment_method", "shopping_mall"]
for col in kolom_kategori:
    if col in df.columns:
        df[col] = df[col].str.title()
# 5. Cek ulang duplikat setelah format teks dirapikan
if df.duplicated().sum() > 0:
    df = df.drop_duplicates().copy()

# 6. Simpan ke CSV tanpa kolom index
df.to_csv(OUT_FILE, index=False)
print(f"Tersimpan di: {OUT_FILE}")