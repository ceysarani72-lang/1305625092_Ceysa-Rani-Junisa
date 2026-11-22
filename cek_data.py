import pandas as pd

df = pd.read_csv("customer_shopping_data.csv.zip", sep=",")

print("Ukuran data (baris, kolom):", df.shape)
print("\n5 baris pertama:")
print(df.head())

print("\nInfo tipe data:")
df.info()

# 1. Cek missing values dan baris duplikat
print("Jumlah missing values per kolom:")
print(df.isna().sum())
print("\nJumlah baris duplikat:", df.duplicated().sum())

# 2. Rapikan spasi berlebih dan konsistensi kapitalisasi pada kolom teks
# (Sesuaikan nama kolom dengan kolom aktual pada dataset, mis, category, payment_method, shopping_mall, gender)
kolom_teks = df.select_dtypes(include=["object", "str"]).columns
for col in kolom_teks:
    df[col] = df[col].str.strip()

# Contoh normalisasi kapitalisasi pada kolom kategori tertentu (jika ada)
for col in ["gender", "category", "payment_method", "shopping_mall"]:
    if col in df.columns:
        df[col] = df[col].str.title()
        print(f"\nDistribusi nilai {col}:")
        print(df[col].value_counts(dropna=False))

# 3. Hapus baris duplikat setelah teks dirapikan
df = df.drop_duplicates()

# 4. Cek ringkasan statistik kolom numerik untuk mendeteksi anomali (nilai min/max tidak wajar)
print("\nRingkasan statistik kolom numerik:")
print(df.describe().T[["min", "50%", "max"]])