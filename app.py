from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Customer Shopping", layout="wide")

BIRU, JINGGA = "#2E86AB", "#D97706"


@st.cache_data
def muat_data():
    berkas = Path("data") / "processed" / "02_teks_terstandarisasi.csv"
    df = pd.read_csv(berkas)

    if "invoice_date" in df.columns:
        tgl_a = pd.to_datetime(df["invoice_date"], format="%d/%m/%Y", errors="coerce")
        tgl_b = pd.to_datetime(df["invoice_date"], format="%Y-%m-%d", errors="coerce")
        df["tanggal"] = tgl_a.fillna(tgl_b)
    elif "tanggal" in df.columns:
        df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")

    df = df.dropna(subset=["tanggal"]).copy()

    if "total_pendapatan" not in df.columns and {"quantity", "price"}.issubset(df.columns):
        df["total_pendapatan"] = df["quantity"] * df["price"]

    df["bulan"] = df["tanggal"].dt.to_period("M").dt.to_timestamp()
    df["kuartal"] = df["tanggal"].dt.to_period("Q").astype(str)
    return df


def hitung_kpi(data):
    pendapatan = data["total_pendapatan"].sum()
    transaksi = data["invoice_no"].nunique() if "invoice_no" in data.columns else len(data)
    unit = data["quantity"].sum() if "quantity" in data.columns else len(data)
    rata_transaksi = pendapatan / transaksi if transaksi > 0 else 0
    return {
        "pendapatan": pendapatan,
        "transaksi": transaksi,
        "unit": unit,
        "rata_transaksi": rata_transaksi,
    }


def ribuan(angka):
    return f"{angka:,.0f}".replace(",", ".")


def rupiah(angka):
    if abs(angka) >= 1_000_000_000:
        teks = f"{angka / 1_000_000_000:.2f} M"
    elif abs(angka) >= 1_000_000:
        teks = f"{angka / 1_000_000:.1f} jt"
    else:
        return "Rp " + ribuan(angka)
    return "Rp " + teks.replace(".", ",")


def persen(angka, tanda=False):
    pola = "+.1%" if tanda else ".1%"
    return format(angka, pola).replace(".", ",")


def rapikan(fig):
    fig.update_layout(
        separators=",.",
        plot_bgcolor="white",
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(title="", orientation="h", y=1.08, x=1, xanchor="right"),
    )
    fig.update_xaxes(title="", gridcolor="#EEF1F4")
    fig.update_yaxes(title="", gridcolor="#EEF1F4")
    return fig


df = muat_data()

tgl_min = df["tanggal"].min().date()
tgl_max = df["tanggal"].max().date()

st.sidebar.header("Filter Interaktif")
rentang = st.sidebar.date_input(
    "Rentang tanggal",
    value=(tgl_min, tgl_max),
    min_value=tgl_min,
    max_value=tgl_max,
    format="DD/MM/YYYY",
)

semua_kategori = sorted(df["category"].dropna().unique())
pilih_kategori = st.sidebar.multiselect(
    "Kategori produk", semua_kategori, default=semua_kategori
)

semua_mall = sorted(df["shopping_mall"].dropna().unique())
pilih_mall = st.sidebar.multiselect(
    "Shopping mall", semua_mall, default=semua_mall
)

semua_bayar = sorted(df["payment_method"].dropna().unique())
pilih_bayar = st.sidebar.multiselect(
    "Metode pembayaran", semua_bayar, default=semua_bayar
)

if len(rentang) != 2:
    st.info("Pilih juga tanggal akhir pada filter.")
    st.stop()

cocok = (
    df["category"].isin(pilih_kategori)
    & df["shopping_mall"].isin(pilih_mall)
    & df["payment_method"].isin(pilih_bayar)
)
pilihan = df[cocok]

awal, akhir = pd.Timestamp(rentang[0]), pd.Timestamp(rentang[1])
data = pilihan[pilihan["tanggal"].between(awal, akhir)]

setahun = pd.DateOffset(years=1)
lalu = pilihan[pilihan["tanggal"].between(awal - setahun, akhir - setahun)]

if data.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Longgarkan filter Anda.")
    st.stop()

st.title("Dashboard Analisis Penjualan Customer Shopping")
st.caption(
    f"Periode {awal:%d/%m/%Y} sampai {akhir:%d/%m/%Y} | "
    f"{len(pilih_mall)} mall, {len(pilih_kategori)} kategori."
)

kpi = hitung_kpi(data)
bandingkan = not lalu.empty and (awal - setahun) >= pd.Timestamp(tgl_min)
ubah = dict.fromkeys(kpi)

if bandingkan:
    kpi_lalu = hitung_kpi(lalu)
    for k in ["pendapatan", "transaksi", "unit", "rata_transaksi"]:
        if kpi_lalu[k] > 0:
            ubah[k] = persen(kpi[k] / kpi_lalu[k] - 1, tanda=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Pendapatan", rupiah(kpi["pendapatan"]), ubah["pendapatan"])
k2.metric("Jumlah Transaksi", ribuan(kpi["transaksi"]), ubah["transaksi"])
k3.metric("Total Unit Terjual", ribuan(kpi["unit"]), ubah["unit"])
k4.metric("Rata-rata / Transaksi", rupiah(kpi["rata_transaksi"]), ubah["rata_transaksi"])

tab1, tab2, tab3 = st.tabs(["Ringkasan", "Pivot & Mall", "Data Bersih"])

with tab1:
    st.markdown("**Pertanyaan:** *Bagaimana tren pendapatan dari waktu ke waktu?*")
    tren = data.groupby("bulan", as_index=False)["total_pendapatan"].sum()
    fig_tren = px.line(
        tren,
        x="bulan",
        y="total_pendapatan",
        markers=True,
        title="Tren Pendapatan per Bulan",
        color_discrete_sequence=[BIRU],
    )
    fig_tren.update_xaxes(tickformat="%m/%Y")
    fig_tren.update_yaxes(rangemode="tozero")
    st.plotly_chart(rapikan(fig_tren), use_container_width=True)

    kiri, kanan = st.columns(2)
    with kiri:
        st.markdown("**Pertanyaan:** *Kategori produk apa yang paling menghasilkan pendapatan?*")
        per_kat = (
            data.groupby("category", as_index=False)["total_pendapatan"]
            .sum()
            .sort_values("total_pendapatan")
        )
        fig_kat = px.bar(
            per_kat,
            x="total_pendapatan",
            y="category",
            orientation="h",
            title="Total Pendapatan per Kategori",
            color_discrete_sequence=[BIRU],
        )
        st.plotly_chart(rapikan(fig_kat), use_container_width=True)

    with kanan:
        st.markdown("**Pertanyaan:** *Bagaimana preferensi metode pembayaran pelanggan?*")
        per_bayar = (
            data["payment_method"]
            .value_counts(normalize=True)
            .mul(100)
            .sort_values()
            .reset_index()
        )
        per_bayar.columns = ["payment_method", "persen"]
        fig_bayar = px.bar(
            per_bayar,
            x="persen",
            y="payment_method",
            orientation="h",
            text_auto=".1f",
            title="Porsi Metode Pembayaran (%)",
            color_discrete_sequence=[JINGGA],
        )
        st.plotly_chart(rapikan(fig_bayar), use_container_width=True)

with tab2:
    st.markdown("**Pertanyaan:** *Bagaimana perbandingan pendapatan antara kategori produk dan metode pembayaran?*")
    pivot_kat_bayar = pd.pivot_table(
        data,
        values="total_pendapatan",
        index="category",
        columns="payment_method",
        aggfunc="sum",
        fill_value=0,
    ).round(0)
    fig_heat_kat = px.imshow(
        pivot_kat_bayar,
        text_auto=".2s",
        aspect="auto",
        color_continuous_scale="Blues",
        title="Peta Panas Pendapatan: Kategori vs Metode Pembayaran",
    )
    fig_heat_kat.update_coloraxes(showscale=False)
    st.plotly_chart(rapikan(fig_heat_kat), use_container_width=True)

    st.markdown("**Pertanyaan:** *Mall mana yang memiliki transaksi terbanyak setiap kuartalnya?*")
    pivot_mall_q = pilihan.pivot_table(
        index="shopping_mall",
        columns="kuartal",
        values="total_pendapatan",
        aggfunc="count",
        fill_value=0,
    )
    fig_heat_mall = px.imshow(
        pivot_mall_q,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Blues",
        title="Jumlah Transaksi per Mall dan Kuartal",
    )
    fig_heat_mall.update_coloraxes(showscale=False)
    st.plotly_chart(rapikan(fig_heat_mall), use_container_width=True)
    st.caption("Catatan: Peta panas kuartal menampilkan seluruh periode agar tren antar kuartal tetap terbaca.")

with tab3:
    st.subheader("Rincian Dataset Bersih (Hasil Filter)")
    tabel = data.sort_values("tanggal", ascending=False)
    st.dataframe(tabel, hide_index=True, use_container_width=True)

    st.download_button(
        "Unduh data terfilter (CSV)",
        data=tabel.to_csv(index=False).encode("utf-8"),
        file_name="customer_shopping_terfilter.csv",
        mime="text/csv",
    )