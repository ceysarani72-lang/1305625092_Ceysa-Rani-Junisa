from pathlib import Path
import pandas as pd

# 1. Tentukan lokasi file mentah (input) dan file hasil tahap 1 (output)
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = BASE_DIR / "data" / "raw" / "customer_shopping_data.csv"
OUT_FILE = BASE_DIR / "data" / "processed" / "01_tanpa_duplikat.csv"

# Buat folder tujuan otomatis jika belum ada
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

# 2. Baca dataset mentah
df = pd.read_csv(RAW_FILE)
print(f"Jumlah baris awal: {len(df)}")
print(f"Jumlah baris duplikat: {df.duplicated().sum()}")

# 3. Hapus baris yang identik/duplikat
df_bersih = df.drop_duplicates().copy()
print(f"Jumlah baris setelah hapus duplikat: {len(df_bersih)}")

# 4. Simpan ke CSV tanpa kolom index
df_bersih.to_csv(OUT_FILE, index=False)
print(f"Tersimpan di: {OUT_FILE}")