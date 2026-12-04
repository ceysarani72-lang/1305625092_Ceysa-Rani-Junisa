from pathlib import Path
import pandas as pd

# ==============================================================================
# TUJUAN ANALISIS (DASHBOARD):
# Menganalisis performa penjualan ritel: KPI utama, kontribusi kategori produk,
# performa cabang mall, metode pembayaran, serta tren bulanan & pertumbuhan tahunan.
# ==============================================================================

# 1. PERSIAPAN DATA & FOLDER OUTPUT
BASE_DIR = Path(__file__).resolve().parent
DATA_BERSIH = BASE_DIR / "data" / "processed" / "02_teks_terstandarisasi.csv"
FOLDER_HASIL = BASE_DIR / "hasil_analisis"

# Buat folder khusus hasil analisis jika belum tersedia
FOLDER_HASIL.mkdir(parents=True, exist_ok=True)

# Baca dataset bersih hasil tahap data cleaning
df = pd.read_csv(DATA_BERSIH)

# 2. PEMETAAN KOLOM
kolom_waktu = ["invoice_date"]
kolom_angka = ["quantity", "price", "age"]
kolom_kategori = ["category", "shopping_mall", "payment_method", "gender"]
kolom_identitas = ["invoice_no", "customer_id"]

# Hitung total nilai transaksi per baris (quantity x price)
df["total_pendapatan"] = df["quantity"] * df["price"]

# 3. KOLOM TURUNAN DARI KOLOM WAKTU
df["invoice_date"] = pd.to_datetime(df["invoice_date"], format="%d/%m/%Y")
df["tahun"] = df["invoice_date"].dt.year
df["bulan_angka"] = df["invoice_date"].dt.month
df["nama_bulan"] = df["invoice_date"].dt.strftime("%B")
df["tahun_bulan"] = df["invoice_date"].dt.to_period("M").astype(str)
df["kuartal"] = "Q" + df["invoice_date"].dt.quarter.astype(str)

# 4. PERHITUNGAN KPI UTAMA (5 KPI)
total_pendapatan = df["total_pendapatan"].sum()
total_transaksi = df["invoice_no"].nunique()
total_barang_terjual = df["quantity"].sum()
rata_rata_nilai_transaksi = df["total_pendapatan"].mean()
rata_rata_usia_pelanggan = df["age"].mean()

kpi_df = pd.DataFrame([
    {"nama_kpi": "Total Pendapatan", "nilai": round(total_pendapatan, 2)},
    {"nama_kpi": "Total Transaksi", "nilai": int(total_transaksi)},
    {"nama_kpi": "Total Barang Terjual", "nilai": int(total_barang_terjual)},
    {"nama_kpi": "Rata-rata Nilai Transaksi", "nilai": round(rata_rata_nilai_transaksi, 2)},
    {"nama_kpi": "Rata-rata Usia Pelanggan", "nilai": round(rata_rata_usia_pelanggan, 2)},
])
kpi_df.to_csv(FOLDER_HASIL / "01_kpi_utama.csv", index=False)

# 5. PENGELOMPOKAN (GROUPING) BERDASARKAN KATEGORI (DIURUTKAN TERBESAR)
def ringkas_kategori(kolom_grup: str) -> pd.DataFrame:
    hasil = (
        df.groupby(kolom_grup, as_index=False)
        .agg(
            jumlah_transaksi=("invoice_no", "count"),
            total_kuantitas=("quantity", "sum"),
            total_pendapatan=("total_pendapatan", "sum"),
            rata_rata_pendapatan=("total_pendapatan", "mean"),
        )
        .sort_values(by="total_pendapatan", ascending=False)
    )
    hasil["total_pendapatan"] = hasil["total_pendapatan"].round(2)
    hasil["rata_rata_pendapatan"] = hasil["rata_rata_pendapatan"].round(2)
    hasil["porsi_persen"] = (hasil["total_pendapatan"] / total_pendapatan * 100).round(2)
    return hasil

grup_category = ringkas_kategori("category")
grup_mall = ringkas_kategori("shopping_mall")
grup_payment = ringkas_kategori("payment_method")

grup_category.to_csv(FOLDER_HASIL / "02_grouping_kategori.csv", index=False)
grup_mall.to_csv(FOLDER_HASIL / "03_grouping_mall.csv", index=False)
grup_payment.to_csv(FOLDER_HASIL / "04_grouping_pembayaran.csv", index=False)

# 6. ANALISIS TREN & PERINGKAT
# 6a. Tabel tren per bulan
tren_bulanan = (
    df.groupby(["tahun", "bulan_angka", "tahun_bulan"], as_index=False)
    .agg(
        jumlah_transaksi=("invoice_no", "count"),
        total_kuantitas=("quantity", "sum"),
        total_pendapatan=("total_pendapatan", "sum"),
    )
    .sort_values(by=["tahun", "bulan_angka"])
)
tren_bulanan["total_pendapatan"] = tren_bulanan["total_pendapatan"].round(2)
tren_bulanan.to_csv(FOLDER_HASIL / "05_tren_bulanan.csv", index=False)

# 6b. Tabel pertumbuhan per tahun (YoY Growth %)
tren_tahunan = (
    df.groupby("tahun", as_index=False)
    .agg(
        jumlah_transaksi=("invoice_no", "count"),
        total_kuantitas=("quantity", "sum"),
        total_pendapatan=("total_pendapatan", "sum"),
    )
    .sort_values(by="tahun")
)
tren_tahunan["total_pendapatan"] = tren_tahunan["total_pendapatan"].round(2)
tren_tahunan["pertumbuhan_yoy_persen"] = (
    tren_tahunan["total_pendapatan"].pct_change() * 100
).round(2)
tren_tahunan.to_csv(FOLDER_HASIL / "06_pertumbuhan_tahunan.csv", index=False)

# 6c. Peringkat periode tertinggi & kategori/mall dengan porsi terbesar
bulan_tertinggi = tren_bulanan.sort_values(by="total_pendapatan", ascending=False).iloc[0]
tahun_tertinggi = tren_tahunan.sort_values(by="total_pendapatan", ascending=False).iloc[0]
kategori_terbesar = grup_category.iloc[0]
mall_terbesar = grup_mall.iloc[0]
transaksi_tertinggi = df.sort_values(by="total_pendapatan", ascending=False).iloc[0]

peringkat_df = pd.DataFrame([
    {
        "kategori_peringkat": "Bulan dengan Pendapatan Tertinggi",
        "item": bulan_tertinggi["tahun_bulan"],
        "nilai": bulan_tertinggi["total_pendapatan"],
        "porsi_persen": round(bulan_tertinggi["total_pendapatan"] / total_pendapatan * 100, 2),
    },
    {
        "kategori_peringkat": "Tahun dengan Pendapatan Tertinggi",
        "item": str(int(tahun_tertinggi["tahun"])),
        "nilai": tahun_tertinggi["total_pendapatan"],
        "porsi_persen": round(tahun_tertinggi["total_pendapatan"] / total_pendapatan * 100, 2),
    },
    {
        "kategori_peringkat": "Kategori Produk Porsi Terbesar",
        "item": kategori_terbesar["category"],
        "nilai": kategori_terbesar["total_pendapatan"],
        "porsi_persen": kategori_terbesar["porsi_persen"],
    },
    {
        "kategori_peringkat": "Shopping Mall Porsi Terbesar",
        "item": mall_terbesar["shopping_mall"],
        "nilai": mall_terbesar["total_pendapatan"],
        "porsi_persen": mall_terbesar["porsi_persen"],
    },
    {
        "kategori_peringkat": "Transaksi Tunggal Nilai Tertinggi",
        "item": f"{transaksi_tertinggi['invoice_no']} ({transaksi_tertinggi['category']})",
        "nilai": round(transaksi_tertinggi["total_pendapatan"], 2),
        "porsi_persen": round(transaksi_tertinggi["total_pendapatan"] / total_pendapatan * 100, 4),
    },
])
peringkat_df.to_csv(FOLDER_HASIL / "07_peringkat_tertinggi.csv", index=False)

print("Analisis selesai. Seluruh file CSV berhasil disimpan di folder:", FOLDER_HASIL)