# =====================================================================
#  DASHBOARD ANALISIS DATA BELANJA RITEL
#  Dataset: 2.393 rumah tangga, transaksi Januari–Juni 2017
#  Sumber angka: notebook Analisis_Ritel_revisi.ipynb (bagian 13)
#
#  Cara menjalankan di komputer/Colab:  streamlit run app.py
#  File ini sengaja ditulis sederhana (pandas + plotly + streamlit dasar)
#  supaya mudah dibaca dan diedit.
# =====================================================================

import os

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =====================================================================
# 1. PENGATURAN HALAMAN
#    Judul tab browser, ikon, dan layout lebar.
# =====================================================================
st.set_page_config(
    page_title="Dashboard Belanja Ritel",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================================
# 2. PALET WARNA (SATU TEMPAT)
#    Ganti kode warna di sini, semua grafik dan kartu ikut berubah.
# =====================================================================
WARNA = {
    "latar": "#F0F9F8",       # Candy Floss: latar halaman
    "kartu": "#FFFFFF",       # kartu putih
    "utama": "#3A345B",       # Jacarta: sidebar, judul, teks penting
    "sorot": "#D183A9",       # Middle Purple: HANYA untuk 1 hal terpenting
    "abu": "#C9C9D1",         # data pendukung
    "biru": "#BED1E3",        # Polar Sky: data pendukung kedua
    "mint": "#C6E6E3",        # latar kartu KPI
    "pink": "#F3C8DD",        # Queen Pink: latar kartu KPI
    "teks_redup": "#6B6787",  # teks keterangan kecil
}

# Folder tempat file CSV kecil hasil ekspor notebook
FOLDER_DATA = "dashboard_data/"


# =====================================================================
# 3. GAYA TAMPILAN (CSS)
#    Memuat font Poppins (judul & angka) dan Inter (teks lain) dari
#    Google Fonts, mewarnai sidebar, dan membuat kartu putih.
# =====================================================================
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&family=Inter:wght@400;500;600&display=swap');

    /* --- teks umum memakai Inter --- */
    html, body, .stApp, p, li, label, td, th, .stMarkdown {{
        font-family: 'Inter', sans-serif;
    }}
    .stApp p, .stApp li {{ font-size: 15px; }}

    /* --- judul memakai Poppins SemiBold --- */
    h1, h2, h3, .judul-halaman, .judul-grafik {{
        font-family: 'Poppins', sans-serif !important;
        font-weight: 600 !important;
        color: {WARNA["utama"]};
    }}
    .judul-halaman {{ font-size: 28px; margin: 0 0 2px 0; line-height: 1.3; }}
    .subjudul {{ font-family: 'Inter'; font-weight: 500; font-size: 16px;
                 color: {WARNA["teks_redup"]}; margin-bottom: 14px; }}
    .judul-grafik {{ font-size: 19px; text-align: left; margin: 0 0 4px 0; line-height: 1.35; }}
    .penjelasan {{ font-size: 14.5px; color: {WARNA["utama"]}; margin: 4px 0 8px 0; line-height: 1.55; }}

    /* --- kartu putih: semua container dengan key berawalan "kartu" --- */
    div[class*="st-key-kartu"] {{
        background: {WARNA["kartu"]};
        border-radius: 16px;
        padding: 18px 20px 12px 20px;
        box-shadow: 0 2px 10px rgba(58, 52, 91, 0.07);
    }}

    /* --- kartu KPI --- */
    .kpi {{ border-radius: 16px; padding: 14px 18px; height: 100%;
            box-shadow: 0 2px 8px rgba(58, 52, 91, 0.06); }}
    .kpi-label {{ font-family: 'Inter'; font-weight: 500; font-size: 14px; color: {WARNA["utama"]}; }}
    .kpi-angka {{ font-family: 'Poppins'; font-weight: 700; font-size: 26px; color: {WARNA["utama"]}; line-height: 1.25; white-space: nowrap; }}
    .kpi-catatan {{ font-family: 'Inter'; font-size: 12.5px; color: {WARNA["teks_redup"]}; }}

    /* --- kotak pesan utama dan kotak aksi --- */
    .kotak-pesan {{ background: {WARNA["utama"]}; color: white; border-radius: 16px;
                    padding: 20px 24px; margin-bottom: 14px; }}
    .kotak-pesan p, .kotak-pesan li {{ color: white; font-size: 16px; line-height: 1.6; }}
    .kotak-pesan b {{ color: {WARNA["pink"]}; }}
    .kotak-aksi {{ background: {WARNA["pink"]}; border-radius: 16px; padding: 16px 22px; margin-top: 8px; }}
    .kotak-aksi h4 {{ font-family: 'Poppins'; font-weight: 600; margin: 0 0 6px 0; color: {WARNA["utama"]}; }}
    .kotak-aksi li {{ font-size: 15px; color: {WARNA["utama"]}; }}
    .angka-besar {{ font-family: 'Poppins'; font-weight: 700; font-size: 26px; color: {WARNA["sorot"]}; line-height: 1.2; white-space: nowrap; }}

    /* --- sidebar ungu gelap dengan teks putih --- */
    section[data-testid="stSidebar"] {{ background-color: {WARNA["utama"]}; }}
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] li,
    section[data-testid="stSidebar"] [data-testid="stTickBarMin"],
    section[data-testid="stSidebar"] [data-testid="stTickBarMax"] {{ color: white !important; }}
    section[data-testid="stSidebar"] button p {{ color: {WARNA["utama"]} !important; }}
    section[data-testid="stSidebar"] button {{ background: white; border: none; }}
    section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,0.25); }}

    /* --- sedikit rapikan jarak atas --- */
    .block-container {{ padding-top: 4rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================================
# 4. FUNGSI KECIL UNTUK FORMAT ANGKA INDONESIA
#    Contoh: 2251408 -> "$2,25 juta", 0.583 -> "58%", 12345 -> "12.345"
# =====================================================================
def angka(x, desimal=0):
    """Angka format Indonesia: titik untuk ribuan, koma untuk desimal."""
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "#").replace(".", ",").replace("#", ".")


def dolar(x):
    """Uang dalam dolar, disingkat juta/ribu supaya mudah dibaca."""
    if abs(x) >= 1_000_000:
        return "$" + angka(x / 1_000_000, 2) + " juta"
    if abs(x) >= 1_000:
        return "$" + angka(x / 1_000, 1) + " ribu"
    return "$" + angka(x, 2)


def teks_p(p):
    """p-value dalam format Indonesia."""
    if p < 0.001:
        return "< 0,001"
    return angka(p, 3)


# =====================================================================
# 5. FUNGSI KECIL UNTUK TAMPILAN
#    Dipakai berulang di semua halaman supaya gaya seragam.
# =====================================================================
def kartu(nama):
    """Kartu putih (container). 'nama' harus unik di satu halaman."""
    return st.container(key="kartu_" + nama)


def judul_grafik(teks):
    """Lapis 1: judul berupa kesimpulan, rata kiri."""
    st.markdown(f'<div class="judul-grafik">{teks}</div>', unsafe_allow_html=True)


def penjelasan(teks):
    """Lapis 2: penjelasan singkat untuk orang awam."""
    st.markdown(f'<div class="penjelasan">{teks}</div>', unsafe_allow_html=True)


def detail_statistik(teks_markdown):
    """Lapis 3: kotak tertutup untuk orang statistik."""
    with st.expander("📐 Detail statistik"):
        st.markdown(teks_markdown)


def kotak_aksi(daftar_aksi):
    """Penutup setiap halaman: 1–2 aksi konkret untuk toko."""
    isi = "".join(f"<li>{a}</li>" for a in daftar_aksi)
    st.markdown(
        f'<div class="kotak-aksi"><h4>💡 Jadi, apa yang harus dilakukan toko?</h4><ul>{isi}</ul></div>',
        unsafe_allow_html=True,
    )


def rapikan(fig, tinggi=340):
    """Gaya grafik ala Storytelling with Data: tanpa grid, tanpa bingkai."""
    fig.update_layout(
        height=tinggi,
        margin=dict(l=10, r=30, t=10, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Inter, sans-serif", size=13, color=WARNA["utama"]),
        separators=",.",          # desimal koma, ribuan titik
        showlegend=False,
        hoverlabel=dict(font_family="Inter", bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, ticks="")
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, ticks="")
    return fig


def tampilkan(fig):
    """Menampilkan grafik plotly (interaktif: tooltip & zoom)."""
    st.plotly_chart(fig, config={"displaylogo": False})


# =====================================================================
# 6. MEMBACA DATA (dengan cache supaya cepat)
#    Hanya file CSV kecil dari folder dashboard_data/.
# =====================================================================
@st.cache_data
def baca(nama_file, **opsi):
    return pd.read_csv(FOLDER_DATA + nama_file, **opsi)


rt_asli = baca("rumah_tangga.csv")
rt_departemen = baca("rt_departemen.csv")
rt_mingguan = baca("rt_mingguan.csv")
rt_hari_jam = baca("rt_hari_jam.csv")
kategori_populer = baca("kategori_populer.csv")
kpi_asli = baca("kpi.csv")
pemilihan_k = baca("pemilihan_k.csv")
kampanye8 = baca("kampanye8_perubahan.csv")
tukar_tipe = baca("tukar_per_tipe.csv")
kampanye_aktif = baca("kampanye_aktif.csv", parse_dates=["start_date", "end_date"])
kruskal = baca("kruskal_wallis.csv")
chi_segmen = baca("chi_square_segmen.csv")
normalitas = baca("normalitas.csv")
odds_ratio = baca("odds_ratio.csv")
regresi = baca("regresi_linear.csv")
korelasi = baca("korelasi_spearman.csv", index_col=0)
aturan = baca("aturan_keranjang.csv")
masalah = baca("masalah_data.csv")
hasil_uji = baca("hasil_uji.csv")

# File tambahan dari revisi notebook (dibaca hanya jika ada)
def baca_jika_ada(nama_file):
    if os.path.exists(FOLDER_DATA + nama_file):
        return baca(nama_file)
    return None

ketahanan = baca_jika_ada("kampanye8_ketahanan.csv")
lilliefors = baca_jika_ada("normalitas_lilliefors.csv")
kruskal_holm = baca_jika_ada("kruskal_wallis_holm.csv")
tukar_cluster = baca_jika_ada("tukar_tipe_cluster.csv")
auc_cv = baca_jika_ada("auc_validasi_silang.csv")
regresi_hc3 = baca_jika_ada("regresi_linear_hc3.csv")


# =====================================================================
# 7. MERAPIKAN DATA UNTUK TAMPILAN
#    Nama segmen diberi emoji, demografi kosong diberi "Tidak diketahui",
#    nama departemen & kategori diberi terjemahan.
# =====================================================================
NAMA_SEGMEN = {
    "1. Juara": "🏆 Juara",
    "2. Setia": "💜 Setia",
    "3. Sesekali": "🛍️ Sesekali",
    "4. Hampir Hilang": "💤 Hampir Hilang",
}
URUTAN_SEGMEN = list(NAMA_SEGMEN.values())

rt = rt_asli.copy()
rt["segmen"] = rt["segmen"].map(NAMA_SEGMEN)
for kolom in ["umur_grup", "pendapatan_grup", "punya_anak"]:
    rt[kolom] = rt[kolom].fillna("Tidak diketahui")
rt["penerima_kampanye"] = np.where(rt["jml_kampanye"] > 0, "Ya", "Tidak")

# Terjemahan departemen (nama asli tetap ditulis dalam kurung)
NAMA_DEPT = {
    "GROCERY": "Bahan makanan kemasan", "DRUG GM": "Obat & kebutuhan rumah",
    "PRODUCE": "Sayur & buah", "FUEL": "BBM", "MEAT": "Daging segar",
    "MEAT-PCKGD": "Daging kemasan", "DELI": "Makanan siap saji (deli)",
    "MISCELLANEOUS": "Lain-lain", "PASTRY": "Kue & roti manis",
    "NUTRITION": "Produk nutrisi", "SEAFOOD-PCKGD": "Seafood kemasan",
    "FLORAL": "Bunga", "SALAD BAR": "Salad bar", "COSMETICS": "Kosmetik",
    "SEAFOOD": "Seafood segar", "SPIRITS": "Minuman beralkohol",
    "GARDEN CENTER": "Perlengkapan kebun",
}

def nama_dept(d):
    return f"{NAMA_DEPT[d]} ({d})" if d in NAMA_DEPT else d

# Terjemahan kategori produk
NAMA_KATEGORI = {
    "SOFT DRINKS": "Minuman ringan", "FLUID MILK PRODUCTS": "Susu cair",
    "BAKED BREAD/BUNS/ROLLS": "Roti", "CHEESE": "Keju", "BAG SNACKS": "Keripik kemasan",
    "BEEF": "Daging sapi", "TROPICAL FRUIT": "Buah tropis (pisang dll.)", "EGGS": "Telur",
    "REFRGRATD JUICES/DRNKS": "Jus & minuman dingin", "COLD CEREAL": "Sereal",
    "CANDY - CHECKLANE": "Permen dekat kasir", "LUNCHMEAT": "Daging olahan (ham, sosis)",
    "FRZN MEAT/MEAT DINNERS": "Daging & lauk beku", "FROZEN PIZZA": "Pizza beku", "SOUP": "Sup",
    "ONIONS": "Bawang", "POTATOES": "Kentang", "DRY NOODLES/PASTA": "Mi & pasta kering",
    "VEGETABLES - SHELF STABLE": "Sayur kaleng", "VEGETABLES - ALL OTHERS": "Sayur segar lainnya",
    "DRY BN/VEG/POTATO/RICE": "Beras, kacang & kentang kering", "TOMATOES": "Tomat",
    "SALAD MIX": "Salad siap saji", "SALD DRSNG/SNDWCH SPRD": "Saus salad & olesan roti",
    "CONVENIENT BRKFST/WHLSM SNACKS": "Snack sarapan", "CONDIMENTS/SAUCES": "Bumbu & saus",
    "MEAT - SHELF STABLE": "Daging kaleng",
}

def nama_kategori(k):
    return NAMA_KATEGORI.get(k, k.title())

URUTAN_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

# Kamus istilah (dipakai di sidebar dan di halaman Rekomendasi)
KAMUS = {
    "RFM": "Cara menilai pelanggan dari 3 hal: kapan terakhir belanja (Recency), seberapa sering (Frequency), dan berapa banyak uangnya (Monetary).",
    "Segmen": "Kelompok pelanggan yang cara belanjanya mirip.",
    "K-Means": "Cara komputer mengelompokkan pelanggan secara otomatis berdasarkan kemiripan.",
    "p-value": "Peluang hasil ini muncul hanya karena kebetulan; di bawah 0,05 berarti dianggap nyata.",
    "Ukuran efek": "Seberapa besar perbedaannya dalam praktik, bukan hanya nyata atau tidak.",
    "Odds ratio": "Berapa kali lebih mungkin sesuatu terjadi dibanding kelompok pembanding.",
    "AUC": "Nilai 0,5–1 yang menunjukkan seberapa baik model menebak; 0,5 = menebak asal, 1 = sempurna.",
    "Lift": "Berapa kali dua produk lebih sering dibeli bersama dibanding jika hanya kebetulan.",
    "Uji plasebo": "Mengulang uji di waktu SEBELUM promosi dimulai; kalau sudah ada selisih, berarti selisih itu bukan karena promosi.",
}


# =====================================================================
# 8. SIDEBAR: MENU HALAMAN + FILTER + TOMBOL RESET
# =====================================================================
HALAMAN = [
    "🏪 Ringkasan",
    "🧹 Masalah Data",
    "📊 Pola Belanja",
    "👥 Segmen Pelanggan",
    "🎟️ Kampanye & Kupon",
    "🧑‍🤝‍🧑 Siapa Pelanggannya",
    "🧺 Produk Dibeli Bersama",
    "💡 Rekomendasi",
]

# Nilai awal semua filter (dipakai juga oleh tombol reset)
FILTER_AWAL = {
    "f_segmen": [], "f_umur": [], "f_pendapatan": [], "f_anak": [],
    "f_dept": [], "f_minggu": (2, 26), "f_kampanye": "Semua",
}
for kunci, nilai in FILTER_AWAL.items():
    if kunci not in st.session_state:
        st.session_state[kunci] = nilai


def reset_filter():
    for kunci, nilai in FILTER_AWAL.items():
        st.session_state[kunci] = nilai


with st.sidebar:
    st.markdown("## 🛒 Toko Kita")
    st.caption("Data belanja Jan–Jun 2017")
    halaman = st.radio("Menu", HALAMAN, label_visibility="collapsed")

    st.markdown("---")
    st.markdown("### 🏷️ Filter")
    st.caption("Kosong = semua. Filter mengubah KPI dan grafik yang dihitung dari data pelanggan.")

    st.multiselect("Segmen pelanggan", URUTAN_SEGMEN, key="f_segmen", placeholder="Semua")
    st.multiselect("Kelompok umur", sorted(rt["umur_grup"].unique()), key="f_umur", placeholder="Semua")
    st.multiselect("Kelompok pendapatan", sorted(rt["pendapatan_grup"].unique()), key="f_pendapatan", placeholder="Semua")
    st.multiselect("Punya anak", sorted(rt["punya_anak"].unique()), key="f_anak", placeholder="Semua")

    daftar_dept = (rt_departemen.groupby("department")["penjualan"].sum()
                   .sort_values(ascending=False).index.tolist())
    st.multiselect("Departemen produk", daftar_dept, key="f_dept", placeholder="Semua",
                   format_func=nama_dept)
    st.slider("Rentang minggu", 2, 26, key="f_minggu",
              help="Minggu 1 dan 27 tidak lengkap, jadi tidak ditampilkan.")
    st.radio("Penerima kampanye", ["Semua", "Ya", "Tidak"], key="f_kampanye", horizontal=True)

    st.button("↺ Reset filter", on_click=reset_filter, use_container_width=True)


# =====================================================================
# 9. MENERAPKAN FILTER
#    rt_f        = rumah tangga yang lolos filter
#    mingguan_f  = belanja per minggu (ikut filter minggu)
#    dept_f      = belanja per departemen (ikut filter departemen)
# =====================================================================
rt_f = rt.copy()
if st.session_state.f_segmen:
    rt_f = rt_f[rt_f["segmen"].isin(st.session_state.f_segmen)]
if st.session_state.f_umur:
    rt_f = rt_f[rt_f["umur_grup"].isin(st.session_state.f_umur)]
if st.session_state.f_pendapatan:
    rt_f = rt_f[rt_f["pendapatan_grup"].isin(st.session_state.f_pendapatan)]
if st.session_state.f_anak:
    rt_f = rt_f[rt_f["punya_anak"].isin(st.session_state.f_anak)]
if st.session_state.f_kampanye != "Semua":
    rt_f = rt_f[rt_f["penerima_kampanye"] == st.session_state.f_kampanye]

id_terpilih = rt_f["household_id"]
minggu_awal, minggu_akhir = st.session_state.f_minggu
minggu_penuh = (minggu_awal, minggu_akhir) == (2, 26)
ada_filter_dept = len(st.session_state.f_dept) > 0

mingguan_f = rt_mingguan[rt_mingguan["household_id"].isin(id_terpilih)
                         & rt_mingguan["week"].between(minggu_awal, minggu_akhir)]
dept_f = rt_departemen[rt_departemen["household_id"].isin(id_terpilih)]
if ada_filter_dept:
    dept_f = dept_f[dept_f["department"].isin(st.session_state.f_dept)]
hari_jam_f = rt_hari_jam[rt_hari_jam["household_id"].isin(id_terpilih)]
kampanye8_f = kampanye8[kampanye8["household_id"].isin(id_terpilih)]

# Tombol unduh data yang sedang difilter
with st.sidebar:
    st.markdown("---")
    st.download_button(
        "⬇️ Unduh data terfilter (CSV)",
        data=rt_f.to_csv(index=False).encode("utf-8"),
        file_name="rumah_tangga_terfilter.csv",
        mime="text/csv",
        use_container_width=True,
    )
    with st.expander("📖 Kamus Istilah"):
        for istilah, arti in KAMUS.items():
            st.markdown(f"**{istilah}**: {arti}")

if len(rt_f) == 0:
    st.warning("Tidak ada rumah tangga yang cocok dengan filter ini. Coba longgarkan filter atau tekan **Reset filter**.")
    st.stop()


# =====================================================================
# 10. KARTU KPI (tampil di atas setiap halaman, ikut filter)
# =====================================================================
# Penjualan: jika departemen dipilih -> dari tabel departemen;
#            jika minggu dipersempit -> dari tabel mingguan;
#            selain itu -> total belanja per rumah tangga (periode penuh).
if ada_filter_dept:
    total_penjualan = dept_f["penjualan"].sum()
    catatan_penjualan = "departemen terpilih, Jan–Jun"
elif not minggu_penuh:
    total_penjualan = mingguan_f["penjualan"].sum()
    catatan_penjualan = f"minggu {minggu_awal}–{minggu_akhir}"
else:
    total_penjualan = rt_f["monetary"].sum()
    catatan_penjualan = "Jan–Jun 2017"

if not minggu_penuh:
    total_kunjungan = mingguan_f["kunjungan"].sum()
    catatan_kunjungan = f"minggu {minggu_awal}–{minggu_akhir}"
else:
    total_kunjungan = rt_f["frequency"].sum()
    catatan_kunjungan = "Jan–Jun 2017"

jumlah_rt = len(rt_f)
rt_tukar = int(rt_f["tukar_kupon"].sum())


def baris_kpi():
    isi = [
        ("🛒 Total Kunjungan", angka(total_kunjungan), catatan_kunjungan, WARNA["mint"]),
        ("💰 Total Penjualan", dolar(total_penjualan), catatan_penjualan, WARNA["pink"]),
        ("🏠 Jumlah Rumah Tangga", angka(jumlah_rt), f"dari {angka(len(rt))} rumah tangga", WARNA["mint"]),
        ("🎟️ Rumah Tangga Tukar Kupon", angka(rt_tukar),
         f"{angka(rt_tukar / jumlah_rt * 100, 1)}% dari yang terpilih", WARNA["pink"]),
    ]
    kolom = st.columns(4)
    for k, (label, nilai, catatan, latar) in zip(kolom, isi):
        k.markdown(
            f'<div class="kpi" style="background:{latar}"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-angka">{nilai}</div><div class="kpi-catatan">{catatan}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")


def kepala_halaman(judul, subjudul):
    st.markdown(f'<div class="judul-halaman">{judul}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subjudul">{subjudul}</div>', unsafe_allow_html=True)
    baris_kpi()


CATATAN_UJI = "ℹ️ Hasil uji statistik di halaman ini dihitung dari **seluruh data** di notebook, jadi tidak ikut berubah saat filter dipakai."


# =====================================================================
# Hitungan bersama: profil segmen dan kurva Pareto (ikut filter)
# =====================================================================
profil = (rt_f.groupby("segmen")
          .agg(jumlah_rt=("household_id", "count"),
               hari_sejak=("recency", "median"),
               kunjungan=("frequency", "median"),
               belanja=("monetary", "median"),
               per_kunjungan=("rata_keranjang", "median"),
               penjualan=("monetary", "sum"),
               tukar_kupon=("tukar_kupon", "mean"))
          .reindex(URUTAN_SEGMEN).dropna(subset=["jumlah_rt"]))
profil["persen_rt"] = profil["jumlah_rt"] / profil["jumlah_rt"].sum() * 100
profil["persen_penjualan"] = profil["penjualan"] / profil["penjualan"].sum() * 100
profil["tukar_kupon"] = profil["tukar_kupon"] * 100

belanja_urut = rt_f["monetary"].sort_values(ascending=False).reset_index(drop=True)
pareto = pd.DataFrame({
    "persen_rt": (np.arange(1, len(belanja_urut) + 1)) / len(belanja_urut) * 100,
    "persen_penjualan": belanja_urut.cumsum() / belanja_urut.sum() * 100,
})
porsi_20 = pareto.loc[pareto["persen_rt"] <= 20, "persen_penjualan"].max()
if pd.isna(porsi_20):
    porsi_20 = pareto["persen_penjualan"].iloc[0]


# =====================================================================
# ===== Halaman 1: RINGKASAN =====
# Big Idea, KPI, dan 3 temuan utama.
# =====================================================================
if halaman == "🏪 Ringkasan":
    kepala_halaman("🏪 Ringkasan: Siapa Pelanggan Kita dan Apakah Promosi Berhasil?",
                   "Analisis belanja 2.393 rumah tangga di sebuah supermarket, Januari–Juni 2017")

    # --- 3 kalimat pesan utama ---
    st.markdown(
        """
        <div class="kotak-pesan">
        <p>1. Penjualan toko sangat bergantung pada <b>sekelompok kecil pelanggan setia</b>: 28% rumah tangga menyumbang 58% penjualan.</p>
        <p>2. Promosi terbesar di periode ini <b>tidak terbukti menambah belanja</b>, karena penerimanya memang sudah rajin belanja sebelum promosi.</p>
        <p>3. Pilih target promosi dari <b>cara orang berbelanja</b>, bukan dari umur atau pendapatan, dan uji setiap promosi dengan kelompok pembanding acak.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- 3 temuan utama dalam 3 kartu ---
    k1, k2, k3 = st.columns(3)
    with k1:
        with kartu("temuan1"):
            st.markdown("🏆 **Pelanggan Juara**")
            st.markdown('<div class="angka-besar">28% → 58%</div>', unsafe_allow_html=True)
            penjelasan("28 dari 100 rumah tangga menghasilkan 58 dari setiap 100 dolar penjualan. Kehilangan mereka = kehilangan lebih dari separuh omzet.")
    with k2:
        with kartu("temuan2"):
            st.markdown("🎟️ **Kampanye terbesar (no. 8)**")
            st.markdown('<div class="angka-besar">+2,9%</div>', unsafe_allow_html=True)
            penjelasan("Tambahan belanja yang benar-benar karena promosi hanya sekitar 3%, dan itu masih bisa terjadi karena kebetulan.")
    with k3:
        with kartu("temuan3"):
            st.markdown("🧑‍🤝‍🧑 **Latar belakang keluarga**")
            st.markdown('<div class="angka-besar">6 dari 100</div>', unsafe_allow_html=True)
            penjelasan("Umur, pendapatan, dan jumlah anak hanya menjelaskan 6 dari 100 bagian perbedaan belanja. Kebiasaan belanja jauh lebih menentukan.")

    st.write("")

    # --- grafik pendukung: porsi rumah tangga vs porsi penjualan per segmen ---
    kiri, kanan = st.columns([3, 2])
    with kiri:
        with kartu("ringkas_segmen"):
            seg_juara = profil.loc["🏆 Juara"] if "🏆 Juara" in profil.index else None
            if seg_juara is not None:
                judul_grafik(f"Pelanggan Juara hanya {angka(seg_juara.persen_rt)}% rumah tangga, tapi menyumbang {angka(seg_juara.persen_penjualan)}% penjualan")
            else:
                judul_grafik("Porsi rumah tangga dan porsi penjualan tiap segmen")
            data = profil.reset_index()
            fig = go.Figure()
            fig.add_bar(y=data["segmen"], x=data["persen_rt"], orientation="h", name="% rumah tangga",
                        marker_color=WARNA["abu"], text=[angka(v) + "%" for v in data["persen_rt"]],
                        textposition="outside", hovertemplate="%{y}: %{x:.1f}% rumah tangga<extra></extra>")
            fig.add_bar(y=data["segmen"], x=data["persen_penjualan"], orientation="h", name="% penjualan",
                        marker_color=WARNA["sorot"], text=[angka(v) + "%" for v in data["persen_penjualan"]],
                        textposition="outside", hovertemplate="%{y}: %{x:.1f}% penjualan<extra></extra>")
            fig.update_layout(barmode="group", bargap=0.35)
            rapikan(fig, 300)
            fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12, x=0))
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(showticklabels=False)
            tampilkan(fig)
            penjelasan("Batang abu-abu = berapa persen pelanggan. Batang pink = berapa persen uang yang mereka belanjakan. Makin jauh selisihnya, makin penting segmen itu bagi toko.")

    with kanan:
        with kartu("cara_baca"):
            judul_grafik("Cara membaca dashboard ini")
            st.markdown(
                """
                - **Judul grafik** = kesimpulannya, dalam bahasa sehari-hari.
                - **Teks di bawah grafik** = apa artinya bagi toko.
                - **📐 Detail statistik** = rincian uji untuk pembaca yang paham statistik.
                - **Warna pink** = hal terpenting di grafik itu. Abu-abu = pembanding.
                - Pakai **filter di kiri** untuk melihat kelompok pelanggan tertentu.
                """
            )
            st.markdown("**Urutan cerita:** masalah data → pola belanja → segmen → kampanye → demografi → produk → rekomendasi.")

    kotak_aksi([
        "Jaga pelanggan <b>🏆 Juara</b> dengan program loyalitas, karena lebih dari separuh penjualan datang dari mereka.",
        "Sebelum menambah anggaran promosi, <b>uji dulu dengan kelompok pembanding acak</b> agar terlihat apakah promosi benar-benar menambah belanja.",
    ])


# =====================================================================
# ===== Halaman 2: MASALAH DATA =====
# Tabel masalah, dampak, penanganan + alasan memakai uji non-parametrik.
# =====================================================================
elif halaman == "🧹 Masalah Data":
    kepala_halaman("🧹 Masalah Data dan Cara Menanganinya",
                   "Data yang tidak diperiksa bisa membuat kesimpulan salah. Ini yang kami temukan dan perbaiki.")

    # --- tabel masalah data ---
    with kartu("tabel_masalah"):
        judul_grafik("Ada 10 masalah data, dan semuanya sudah ditangani sebelum analisis")
        dampak = [
            "Deskripsi bilang 1 tahun, padahal transaksi hanya 6 bulan. Kalau tidak sadar, analisis kupon semester 2 jadi salah.",
            "Bukan pembelian sungguhan (retur, barang gratis, atau salah catat).",
            "Jumlah barang BBM tercatat sampai puluhan ribu, membuat rata-rata menyesatkan.",
            "Departemen produk tidak diketahui.",
            "Analisis umur/pendapatan hanya bisa memakai ±800 rumah tangga.",
            "Status rumah tidak lengkap.",
            "Status menikah tidak lengkap.",
            "Toko memilih sendiri penerima promosi, jadi perbandingan langsung bisa bias.",
            "Sebagian penerima kampanye 8 juga dapat promosi lain sebelumnya.",
            "Satu rumah tangga terhitung beberapa kali, jadi datanya tidak saling lepas.",
        ]
        tabel = masalah.copy()
        tabel.insert(1, "Dampak", dampak[: len(tabel)])
        tabel["Jumlah"] = tabel["Jumlah"].apply(lambda v: "–" if pd.isna(v) else angka(v))
        tabel.loc[0, "Jumlah"] = "6 bulan"
        tabel = tabel.rename(columns={"Jumlah": "Jumlah baris / rumah tangga"})
        st.dataframe(tabel, hide_index=True, use_container_width=True)
        penjelasan("Masalah terbesar: transaksi hanya Januari–Juni, data keluarga hanya ada untuk sepertiga pelanggan, dan promosi tidak dibagikan secara acak.")

    st.write("")
    kiri, kanan = st.columns(2)

    # --- donut: berapa rumah tangga yang punya data demografi ---
    with kiri:
        with kartu("donut_demo"):
            ada = int((rt_f["punya_demografi"] == "Ya").sum())
            tidak = len(rt_f) - ada
            judul_grafik(f"Hanya {angka(ada / len(rt_f) * 100)}% rumah tangga punya data latar belakang keluarga")
            fig = go.Figure(go.Pie(
                labels=["Punya data keluarga", "Tidak punya"], values=[ada, tidak], hole=0.6,
                marker_colors=[WARNA["sorot"], WARNA["abu"]], sort=False,
                textinfo="label+percent", textposition="outside",
                hovertemplate="%{label}: %{value:,.0f} rumah tangga<extra></extra>",
            ))
            rapikan(fig, 300)
            tampilkan(fig)
            penjelasan("Kesimpulan tentang umur, pendapatan, dan anak hanya berlaku untuk rumah tangga yang datanya ada. Hasilnya belum tentu mewakili semua pelanggan.")

    # --- langkah prapemrosesan ---
    with kanan:
        with kartu("langkah"):
            judul_grafik("Langkah membersihkan data")
            st.markdown(
                """
                1. **Batasi periode** ke Januari–Juni 2017 (transaksi, kampanye, dan kupon).
                2. **Hapus 5.247 baris** bernilai belanja 0 (kurang dari 1% data).
                3. **Gabungkan** transaksi dengan info produk; produk tanpa info diberi label *TIDAK DIKETAHUI*.
                4. **Ubah teks jadi angka** ("5+" → 5) dan sederhanakan 12 kelompok pendapatan jadi 4.
                5. **Ringkas** 723.724 baris transaksi menjadi **1 baris per rumah tangga** (kapan terakhir belanja, berapa kali, berapa banyak).
                """
            )
            penjelasan("Setelah dibersihkan, data siap dipakai untuk segmentasi, uji, dan pemodelan.")

    st.write("")

    # --- histogram total belanja: alasan memakai uji non-parametrik ---
    with kartu("histogram"):
        judul_grafik("Kebanyakan rumah tangga belanja sedikit, hanya segelintir yang belanja sangat banyak")
        median_belanja = rt_f["monetary"].median()
        fig = px.histogram(rt_f, x="monetary", nbins=50, color_discrete_sequence=[WARNA["abu"]])
        fig.add_vline(x=median_belanja, line_color=WARNA["sorot"], line_width=3)
        fig.add_annotation(x=median_belanja, y=1, yref="paper", text=f"Median {dolar(median_belanja)}",
                           showarrow=False, xanchor="left", xshift=6, font_color=WARNA["sorot"])
        fig.update_traces(hovertemplate="Belanja $%{x:,.0f}: %{y} rumah tangga<extra></extra>")
        rapikan(fig, 300)
        fig.update_xaxes(title="Total belanja per rumah tangga, Jan–Jun ($)")
        fig.update_yaxes(title="Jumlah rumah tangga")
        tampilkan(fig)
        penjelasan("Bentuknya miring ke kanan. Karena itu kami memakai <b>median</b> (nilai tengah) untuk menggambarkan pelanggan biasa, dan memakai uji yang tidak mensyaratkan data berbentuk lonceng.")
        teks = (
            "**Uji normalitas Kolmogorov–Smirnov (KS) dan Lilliefors**\n\n"
            "- H₀: data berdistribusi normal. H₁: tidak normal. α = 0,05.\n"
        )
        for _, b in normalitas.iterrows():
            teks += f"- {b['Variabel']} ({b['Bentuk']}): KS = {angka(b['Statistik KS'], 3)}, p = {teks_p(b['p-value'])}, skewness = {angka(b['Skewness'], 2)} → {b['Kesimpulan']}\n"
        if lilliefors is not None:
            teks += "\n**Lilliefors** (KS yang dikoreksi karena mean dan simpangan baku dihitung dari data):\n"
            for _, b in lilliefors.iterrows():
                teks += f"- {b['Variabel']} ({b['Bentuk']}): D = {angka(b['Statistik Lilliefors'], 3)}, p = {teks_p(b['p-value'])} → {b['Kesimpulan']}\n"
        teks += "\nKesimpulan: semua variabel tidak normal (termasuk setelah log menurut Lilliefors), sehingga dipakai uji **non-parametrik**: Wilcoxon, Mann-Whitney U, Kruskal-Wallis, dan korelasi Spearman."
        detail_statistik(teks)

    kotak_aksi([
        "Simpan data transaksi <b>setahun penuh</b> dan lengkapi data pelanggan lewat pendaftaran kartu member.",
        "Saat membagikan promosi berikutnya, <b>sisihkan kelompok pembanding acak</b> agar hasilnya bisa diukur dengan adil.",
    ])


# =====================================================================
# ===== Halaman 3: POLA BELANJA =====
# Tren mingguan, hari & jam ramai, departemen, kategori, kurva Pareto.
# =====================================================================
elif halaman == "📊 Pola Belanja":
    kepala_halaman("📊 Pola Belanja: Kapan Ramai dan Apa yang Dibeli",
                   "Gambaran umum kebiasaan belanja pelanggan")

    # --- tren penjualan mingguan ---
    with kartu("tren"):
        per_minggu = mingguan_f.groupby("week")["penjualan"].sum().reset_index()
        judul_grafik("Penjualan mingguan stabil, dan tidak melonjak saat kampanye terbesar berjalan")
        fig = go.Figure()
        # area pink = masa kampanye 8 (8 Mei – 25 Juni = minggu 19–26)
        fig.add_vrect(x0=18.5, x1=26.5, fillcolor=WARNA["pink"], opacity=0.45, line_width=0)
        fig.add_annotation(x=22.5, y=1.02, yref="paper", text="Masa kampanye 8", showarrow=False,
                           font_color=WARNA["sorot"])
        fig.add_scatter(x=per_minggu["week"], y=per_minggu["penjualan"], mode="lines+markers",
                        line=dict(color=WARNA["utama"], width=3), marker=dict(size=6),
                        hovertemplate="Minggu %{x}: $%{y:,.0f}<extra></extra>")
        rapikan(fig, 320)
        fig.update_xaxes(title="Minggu ke-", dtick=2)
        fig.update_yaxes(title="Penjualan ($)", rangemode="tozero", tickprefix="$")
        tampilkan(fig)
        if len(per_minggu) > 0:
            penjelasan(f"Rata-rata penjualan sekitar {dolar(per_minggu['penjualan'].mean())} per minggu untuk pelanggan terpilih. Saat kampanye 8 (area pink), garis tidak naik tajam.")

    st.write("")
    kiri, kanan = st.columns(2)

    # --- hari paling ramai ---
    with kiri:
        with kartu("hari"):
            per_hari = hari_jam_f.groupby("hari")["kunjungan"].sum().reindex(URUTAN_HARI).fillna(0)
            dua_teratas = per_hari.sort_values(ascending=False).index[:2].tolist()
            judul_grafik(f"Paling ramai di hari {dua_teratas[0]} dan {dua_teratas[1]}")
            warna = [WARNA["sorot"] if h in dua_teratas else WARNA["abu"] for h in per_hari.index]
            fig = go.Figure(go.Bar(x=per_hari.index, y=per_hari.values, marker_color=warna,
                                   text=[angka(v / 1000, 1) + " rb" for v in per_hari.values],
                                   textposition="outside",
                                   hovertemplate="%{x}: %{y:,.0f} kunjungan<extra></extra>"))
            rapikan(fig, 300)
            fig.update_yaxes(showticklabels=False, rangemode="tozero")
            tampilkan(fig)
            penjelasan("Angka = jumlah kunjungan (rb = ribu). Akhir pekan sedikit lebih ramai dari hari kerja.")

    # --- jam paling ramai (heatmap hari x jam) ---
    with kanan:
        with kartu("heatmap"):
            peta = (hari_jam_f.groupby(["hari", "jam"])["kunjungan"].sum().unstack(fill_value=0)
                    .reindex(URUTAN_HARI).fillna(0))
            judul_grafik("Jam tersibuk: sore hari, sekitar pukul 15.00–19.00")
            fig = go.Figure(go.Heatmap(
                z=peta.values, x=peta.columns, y=peta.index,
                colorscale=[[0, "#FFFFFF"], [1, WARNA["sorot"]]], showscale=False,
                hovertemplate="%{y} pukul %{x}.00: %{z:,.0f} kunjungan<extra></extra>"))
            rapikan(fig, 300)
            fig.update_xaxes(title="Jam", dtick=2)
            fig.update_yaxes(autorange="reversed")
            tampilkan(fig)
            penjelasan("Makin pink, makin ramai. Pagi hari kerja paling sepi, cocok untuk promo jam sepi.")

    st.write("")
    kiri, kanan = st.columns(2)

    # --- departemen dengan penjualan terbesar ---
    with kiri:
        with kartu("dept"):
            per_dept = dept_f.groupby("department")["penjualan"].sum().sort_values(ascending=False).head(10)
            porsi = per_dept / dept_f["penjualan"].sum() * 100   # porsi dari semua penjualan yang ditampilkan
            if len(per_dept) > 0:
                judul_grafik(f"{nama_dept(per_dept.index[0]).split(' (')[0]} adalah tulang punggung toko")
                data = pd.DataFrame({"dept": [nama_dept(d) for d in per_dept.index],
                                     "penjualan": per_dept.values, "porsi": porsi.values})
                warna = [WARNA["sorot"] if i == 0 else WARNA["abu"] for i in range(len(data))]
                fig = go.Figure(go.Bar(y=data["dept"], x=data["penjualan"], orientation="h", marker_color=warna,
                                       text=[dolar(v) for v in data["penjualan"]],
                                       textposition="outside",
                                       hovertemplate="%{y}: $%{x:,.0f}<extra></extra>"))
                rapikan(fig, 380)
                fig.update_yaxes(autorange="reversed")
                fig.update_xaxes(showticklabels=False)
                tampilkan(fig)
                penjelasan(f"Departemen teratas menyumbang {angka(data['porsi'].iloc[0])}% dari penjualan yang ditampilkan.")

    # --- kategori paling sering dibeli ---
    with kanan:
        with kartu("kategori"):
            judul_grafik("Minuman ringan, susu, dan roti paling sering masuk keranjang")
            data = kategori_populer.head(10).copy()
            data["nama"] = data["product_category"].apply(nama_kategori)
            warna = [WARNA["sorot"] if i < 3 else WARNA["abu"] for i in range(len(data))]
            fig = go.Figure(go.Bar(y=data["nama"], x=data["keranjang"], orientation="h", marker_color=warna,
                                   text=[angka(v) for v in data["keranjang"]], textposition="outside",
                                   hovertemplate="%{y}: %{x:,.0f} kunjungan<extra></extra>"))
            rapikan(fig, 380)
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(showticklabels=False)
            tampilkan(fig)
            penjelasan("Angka = berapa kunjungan yang membeli kategori ini. Barang harian seperti ini cocok jadi \"magnet\" promosi. (Grafik ini dari seluruh data, tidak ikut filter.)")

    st.write("")

    # --- kurva Pareto ---
    with kartu("pareto"):
        judul_grafik(f"20% pelanggan teratas menyumbang {angka(porsi_20)}% penjualan")
        fig = go.Figure()
        fig.add_scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color=WARNA["abu"], dash="dot"),
                        hoverinfo="skip")
        fig.add_scatter(x=pareto["persen_rt"], y=pareto["persen_penjualan"], mode="lines",
                        line=dict(color=WARNA["utama"], width=3),
                        hovertemplate="%{x:.0f}% pelanggan teratas = %{y:.0f}% penjualan<extra></extra>")
        fig.add_scatter(x=[20], y=[porsi_20], mode="markers+text", marker=dict(color=WARNA["sorot"], size=14),
                        text=[f"  20% → {angka(porsi_20)}%"], textposition="middle right",
                        textfont=dict(color=WARNA["sorot"], size=15), hoverinfo="skip")
        rapikan(fig, 330)
        fig.update_xaxes(title="% pelanggan (diurutkan dari belanja terbesar)", ticksuffix="%")
        fig.update_yaxes(title="% penjualan terkumpul", ticksuffix="%")
        tampilkan(fig)
        penjelasan("Garis titik-titik = kalau semua pelanggan belanja sama besar. Garis kita jauh di atasnya: kehilangan satu pelanggan besar jauh lebih merugikan daripada kehilangan satu pelanggan kecil.")
        deskriptif = rt_f[["recency", "frequency", "monetary", "rata_keranjang", "porsi_diskon", "porsi_merek_toko"]].describe().T
        deskriptif.index = ["Hari sejak belanja terakhir", "Jumlah kunjungan", "Total belanja ($)",
                            "Belanja per kunjungan ($)", "Porsi diskon (%)", "Porsi merek toko (%)"]
        with st.expander("📐 Detail statistik"):
            st.markdown("**Statistik deskriptif per rumah tangga (ikut filter).** Rata-rata (*mean*) lebih besar dari median → data miring ke kanan.")
            st.dataframe(deskriptif.round(2), use_container_width=True)

    kotak_aksi([
        "Tambah kasir dan stok di <b>sore hari dan akhir pekan</b>.",
        "Beri <b>promo jam sepi</b> (pagi hari kerja) agar kunjungan lebih merata.",
    ])


# =====================================================================
# ===== Halaman 4: SEGMEN PELANGGAN =====
# Penjelasan RFM, alasan k = 4, profil dan strategi tiap segmen.
# =====================================================================
elif halaman == "👥 Segmen Pelanggan":
    kepala_halaman("👥 Segmen Pelanggan: 4 Kelompok dengan Kebiasaan Berbeda",
                   "Pelanggan dikelompokkan berdasarkan kapan, seberapa sering, dan seberapa banyak mereka belanja")

    # --- penjelasan RFM ---
    r1, r2, r3 = st.columns(3)
    with r1:
        with kartu("rfm_r"):
            st.markdown("**⏱️ R – Kapan terakhir belanja?**")
            penjelasan("Jumlah hari sejak kunjungan terakhir. Makin kecil, makin baru.")
    with r2:
        with kartu("rfm_f"):
            st.markdown("**🔁 F – Seberapa sering?**")
            penjelasan("Jumlah kunjungan selama Januari–Juni 2017.")
    with r3:
        with kartu("rfm_m"):
            st.markdown("**💰 M – Berapa banyak uangnya?**")
            penjelasan("Total uang yang dibelanjakan selama Januari–Juni 2017.")

    st.write("")

    # --- grafik % rumah tangga vs % penjualan ---
    with kartu("segmen_porsi"):
        juara_ada = "🏆 Juara" in profil.index
        if juara_ada:
            j = profil.loc["🏆 Juara"]
            judul_grafik(f"Juara: {angka(j.persen_rt)}% pelanggan, {angka(j.persen_penjualan)}% penjualan")
        else:
            judul_grafik("Porsi pelanggan dan porsi penjualan tiap segmen")
        data = profil.reset_index()
        fig = go.Figure()
        fig.add_bar(y=data["segmen"], x=data["persen_rt"], orientation="h", name="% rumah tangga",
                    marker_color=WARNA["abu"], text=[angka(v) + "%" for v in data["persen_rt"]], textposition="outside")
        fig.add_bar(y=data["segmen"], x=data["persen_penjualan"], orientation="h", name="% penjualan",
                    marker_color=WARNA["sorot"], text=[angka(v) + "%" for v in data["persen_penjualan"]], textposition="outside")
        fig.update_layout(barmode="group", bargap=0.35)
        rapikan(fig, 300)
        fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12, x=0))
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(showticklabels=False)
        tampilkan(fig)
        penjelasan("Dua segmen teratas (Juara + Setia) menghasilkan hampir seluruh penjualan. Segmen Hampir Hilang hampir tidak menyumbang apa-apa.")

    st.write("")

    # --- profil dan strategi tiap segmen ---
    STRATEGI = {
        "🏆 Juara": ("Belanja paling baru, paling sering (±2x seminggu), dan paling banyak.",
                     "Pertahankan: program loyalitas, layanan prioritas, kupon ulang tahun."),
        "💜 Setia": ("Rutin belanja ±1x seminggu dengan belanja menengah.",
                     "Naikkan nilai belanja: rekomendasi produk dan paket bundling."),
        "🛍️ Sesekali": ("Masih aktif, tapi jarang datang dan belanjanya kecil.",
                        "Dorong datang lebih sering: kupon untuk kunjungan berikutnya."),
        "💤 Hampir Hilang": ("Sudah ±2 bulan tidak belanja dan hanya datang beberapa kali.",
                             "Pesan \"kami rindu Anda\" yang murah (email/SMS). Jangan habiskan anggaran besar."),
    }
    kolom = st.columns(len(profil))
    for k, (nama, b) in zip(kolom, profil.iterrows()):
        with k:
            with kartu("seg_" + str(URUTAN_SEGMEN.index(nama))):
                st.markdown(f"#### {nama}")
                st.markdown(
                    f"- **{angka(b.jumlah_rt)}** rumah tangga\n"
                    f"- Terakhir belanja: **{angka(b.hari_sejak)} hari** lalu\n"
                    f"- Kunjungan: **{angka(b.kunjungan)} kali**\n"
                    f"- Belanja: **{dolar(b.belanja)}**\n"
                    f"- Tukar kupon: **{angka(b.tukar_kupon, 1)}%**"
                )
                penjelasan(f"<i>{STRATEGI[nama][0]}</i><br><b>Strategi:</b> {STRATEGI[nama][1]}")
    st.caption("Angka hari, kunjungan, dan belanja adalah median (nilai tengah) tiap segmen, ikut filter.")

    st.write("")

    # --- alasan memilih k = 4 ---
    with kartu("pilih_k"):
        judul_grafik("Empat kelompok adalah pilihan yang paling seimbang: cukup rinci dan tetap jelas terpisah")
        kiri, kanan = st.columns(2)
        warna = [WARNA["sorot"] if k == 4 else WARNA["abu"] for k in pemilihan_k["k"]]
        with kiri:
            fig = go.Figure()
            fig.add_scatter(x=pemilihan_k["k"], y=pemilihan_k["inertia"], mode="lines+markers",
                            line=dict(color=WARNA["abu"], width=2), marker=dict(color=warna, size=12),
                            hovertemplate="k = %{x}: inersia %{y:,.0f}<extra></extra>")
            rapikan(fig, 260)
            fig.update_xaxes(title="Jumlah kelompok (k)", dtick=1)
            fig.update_yaxes(title="Inersia (elbow)")
            tampilkan(fig)
        with kanan:
            fig = go.Figure(go.Bar(x=pemilihan_k["k"], y=pemilihan_k["silhouette"], marker_color=warna,
                                   text=[angka(v, 2) for v in pemilihan_k["silhouette"]], textposition="outside",
                                   hovertemplate="k = %{x}: silhouette %{y:.2f}<extra></extra>"))
            rapikan(fig, 260)
            fig.update_xaxes(title="Jumlah kelompok (k)", dtick=1)
            fig.update_yaxes(title="Silhouette", showticklabels=False)
            tampilkan(fig)
        penjelasan("Kiri: setelah 4 kelompok, garisnya mulai landai (menambah kelompok tidak banyak membantu). Kanan: 2 kelompok paling rapi, tapi terlalu kasar (\"rajin\" vs \"jarang\") untuk strategi promosi.")
        detail_statistik(
            "**K-Means pada fitur RFM**\n\n"
            "- Fitur: recency, frequency, monetary → transformasi log(1+x) karena miring → distandardisasi (z-score).\n"
            "- k dicoba 2–8, `n_init = 10`, `random_state = 42`.\n"
            "- **Elbow**: inersia (jumlah kuadrat jarak ke pusat kelompok) mulai melandai di k = 4.\n"
            "- **Silhouette** k = 4 ≈ 0,30 (struktur wajar); tertinggi di k = 2 (0,45) tetapi kurang informatif.\n"
            "- Nama segmen diberikan berdasarkan urutan median *monetary* tiap kelompok.\n"
            "- Keterbatasan: K-Means mengasumsikan kelompok berbentuk bulat dan ukurannya mirip; hasil bisa sedikit berubah jika data berubah."
        )

    kotak_aksi([
        "Fokuskan anggaran loyalitas pada <b>🏆 Juara</b> dan <b>💜 Setia</b>, yang bersama-sama menghasilkan ±90% penjualan.",
        "Untuk <b>💤 Hampir Hilang</b>, pakai pesan murah saja; jangan habiskan anggaran besar di sana.",
    ])


# =====================================================================
# ===== Halaman 5: KAMPANYE & KUPON =====
# Kampanye 8 (slopegraph + uji plasebo) dan tingkat tukar kupon per tipe.
# =====================================================================
elif halaman == "🎟️ Kampanye & Kupon":
    kepala_halaman("🎟️ Kampanye & Kupon: Apakah Promosi Berhasil?",
                   "Fokus pada kampanye 8 (Type A, 8 Mei – 25 Juni 2017), kampanye terbesar dengan ±1.000 penerima")
    st.caption(CATATAN_UJI)

    # --- jadwal kampanye aktif ---
    with kartu("jadwal"):
        judul_grafik("Kampanye 8 adalah promosi terbesar di periode ini")
        data = kampanye_aktif.copy()
        data["nama"] = "Kampanye " + data["campaign_id"].astype(str) + " (" + data["campaign_type"] + ")"
        data["warna"] = np.where(data["campaign_id"] == 8, "Kampanye 8", "Lainnya")
        fig = px.timeline(data, x_start="start_date", x_end="end_date", y="nama", color="warna",
                          color_discrete_map={"Kampanye 8": WARNA["sorot"], "Lainnya": WARNA["abu"]},
                          hover_data={"jml_penerima": True, "warna": False, "nama": False})
        fig.update_traces(hovertemplate="%{y}<br>%{base|%d %b %Y} – %{x|%d %b %Y}<extra></extra>")
        rapikan(fig, 380)
        fig.update_yaxes(autorange="reversed", title=None)
        fig.update_xaxes(range=["2016-11-01", "2017-08-01"], title=None)
        fig.add_vrect(x0="2017-01-01", x1="2017-06-30", fillcolor=WARNA["mint"], opacity=0.25, line_width=0)
        tampilkan(fig)
        penjelasan(f"Kampanye 8 dikirim ke {angka(int(data.loc[data.campaign_id == 8, 'jml_penerima'].iloc[0]))} rumah tangga. Area hijau muda = periode data transaksi (Jan–Jun).")

    st.write("")
    kiri, kanan = st.columns(2)

    # --- slopegraph sebelum vs selama ---
    with kiri:
        with kartu("slope"):
            judul_grafik("Penerima promosi tidak belanja lebih banyak saat promosi berjalan")
            med = kampanye8_f.groupby("kelompok")[["per_minggu_sebelum", "per_minggu_selama"]].median()
            fig = go.Figure()
            for nama_kel, warna in [("Bukan penerima", WARNA["abu"]), ("Penerima kampanye 8", WARNA["sorot"])]:
                if nama_kel in med.index:
                    y = med.loc[nama_kel].values
                    fig.add_scatter(x=["Sebelum", "Selama"], y=y, mode="lines+markers+text",
                                    line=dict(color=warna, width=4), marker=dict(size=12),
                                    text=[f"${angka(y[0], 0)}", f"${angka(y[1], 0)}  {nama_kel}"],
                                    textposition=["middle left", "middle right"],
                                    textfont=dict(color=warna if warna == WARNA["sorot"] else WARNA["teks_redup"], size=14),
                                    hovertemplate=nama_kel + "<br>%{x}: $%{y:.2f}/minggu<extra></extra>")
            rapikan(fig, 330)
            fig.update_xaxes(range=[-0.5, 2.3])
            fig.update_yaxes(title="Median belanja per minggu ($)", rangemode="tozero")
            tampilkan(fig)
            penjelasan("Penerima memang belanja ±3,5 kali lebih banyak, tapi itu sudah begitu <b>sebelum</b> promosi. Garisnya datar: promosi tidak menaikkan belanja mereka.")
            detail_statistik(
                "**Uji 1 – Wilcoxon signed-rank** (berpasangan, penerima saja)\n"
                "- H₀: belanja per minggu penerima tidak berubah. H₁: berubah.\n"
                "- Median sebelum $46,06 vs selama $44,96; **p = 0,668** → H₀ tidak ditolak.\n\n"
                "**Uji 2 – Mann-Whitney U** (perubahan: penerima vs bukan penerima)\n"
                "- H₀: distribusi perubahan sama. H₁: berbeda.\n"
                "- Median perubahan −$0,07 vs −$0,61; U = 586.017, **p = 0,620**, ukuran efek r = 0,01 (hampir nol).\n\n"
                "Periode *sebelum* = 13 Mar – 7 Mei 2017, *selama* = 8 Mei – 25 Jun 2017 (dinormalkan per minggu). Grafik ikut filter; uji memakai seluruh data."
            )

    # --- uji plasebo / efek bersih ---
    with kanan:
        with kartu("plasebo"):
            judul_grafik("Kampanye terbesar tidak membuat pelanggan belanja lebih banyak")
            if ketahanan is not None:
                d_plasebo = ketahanan.iloc[3]
                b_selama = ketahanan.iloc[1]
                e_bersih = ketahanan.iloc[4]
                data = pd.DataFrame({
                    "label": ["Selisih SEBELUM kampanye<br>(uji plasebo)", "Selisih SELAMA kampanye",
                              "Efek bersih kampanye"],
                    "nilai": [d_plasebo["Estimasi selisih (%)"], b_selama["Estimasi selisih (%)"], e_bersih["Estimasi selisih (%)"]],
                    "bawah": [d_plasebo["Batas bawah 95% (%)"], b_selama["Batas bawah 95% (%)"], e_bersih["Batas bawah 95% (%)"]],
                    "atas": [d_plasebo["Batas atas 95% (%)"], b_selama["Batas atas 95% (%)"], e_bersih["Batas atas 95% (%)"]],
                })
                fig = go.Figure(go.Bar(
                    y=data["label"], x=data["nilai"], orientation="h",
                    marker_color=[WARNA["abu"], WARNA["abu"], WARNA["sorot"]],
                    error_x=dict(type="data", symmetric=False, array=data["atas"] - data["nilai"],
                                 arrayminus=data["nilai"] - data["bawah"], color=WARNA["teks_redup"], thickness=1.5),
                    text=["+" + angka(v, 1) + "%" for v in data["nilai"]], textposition="inside",
                    insidetextanchor="start", textfont=dict(color=WARNA["utama"], size=14),
                    hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
                fig.add_vline(x=0, line_color=WARNA["utama"], line_width=1)
                rapikan(fig, 330)
                fig.update_yaxes(autorange="reversed")
                fig.update_xaxes(title="Penerima vs bukan penerima (%)", ticksuffix="%")
                tampilkan(fig)
                penjelasan("Pelanggan yang dapat promosi memang belanja lebih banyak, tapi ternyata mereka sudah begitu sejak sebelum promosi dikirim. Jadi promosinya sendiri hampir tidak menambah apa-apa.")
                teks = (
                    "**Uji ketahanan kampanye 8** (garis = interval kepercayaan 95%)\n\n"
                    "| Skenario | Metode | Selisih | p-value | Kesimpulan |\n|---|---|---|---|---|\n"
                )
                for _, b in ketahanan.iterrows():
                    ik = ""
                    if not pd.isna(b["Batas bawah 95% (%)"]):
                        ik = f" (IK {angka(b['Batas bawah 95% (%)'], 1)}% s.d. {angka(b['Batas atas 95% (%)'], 1)}%)"
                    teks += f"| {b['Skenario']} | {b['Metode']} | {angka(b['Estimasi selisih (%)'], 1)}%{ik} | {teks_p(b['p-value'])} | {b['Kesimpulan']} |\n"
                teks += (
                    "\n- **Selisih ganda** (ANCOVA, periode selama − plasebo): **+2,9%**, IK 95% bootstrap (1.000×) −8,4% s.d. +16,2%, **p = 0,29** → H₀ (tidak ada efek) tidak ditolak.\n"
                    "- Skenario A–C tampak \"berhasil\" karena penerima dipilih toko (bias seleksi). Uji plasebo D menunjukkan selisih ±31% **sudah ada sebelum** kampanye.\n"
                    "- Asumsi: tren selisih penerima vs bukan penerima akan tetap sama tanpa kampanye (*parallel trends*); tidak bisa dibuktikan 100% tanpa kelompok kontrol acak."
                )
                detail_statistik(teks)
            else:
                st.info("File kampanye8_ketahanan.csv tidak ditemukan.")

    st.write("")

    # --- tingkat tukar kupon per tipe kampanye ---
    kiri, kanan = st.columns([3, 2])
    with kiri:
        with kartu("tukar"):
            terbaik = tukar_tipe.loc[tukar_tipe["% tukar"].idxmax()]
            judul_grafik(f"Kupon dari kampanye {terbaik['campaign_type']} paling sering ditukar")
            warna = [WARNA["sorot"] if t == terbaik["campaign_type"] else WARNA["abu"] for t in tukar_tipe["campaign_type"]]
            fig = go.Figure(go.Bar(
                y=tukar_tipe["campaign_type"], x=tukar_tipe["% tukar"], orientation="h", marker_color=warna,
                text=[angka(v, 1) + "%" for v in tukar_tipe["% tukar"]], textposition="outside",
                customdata=tukar_tipe[["Tukar", "Tidak tukar"]],
                hovertemplate="%{y}: %{x:.1f}% (%{customdata[0]} tukar, %{customdata[1]} tidak)<extra></extra>"))
            rapikan(fig, 240)
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(showticklabels=False)
            tampilkan(fig)
            penjelasan("Sekitar 13 dari 100 penerima Type A menukar kupon, dibanding 5–6 dari 100 untuk Type B. Tapi ingat: kupon yang ditukar belum tentu menambah belanja (lihat grafik di atas).")
            teks = (
                "**Chi-square independensi** (tipe kampanye × tukar kupon)\n"
                "- H₀: tipe kampanye tidak berhubungan dengan menukar kupon. H₁: berhubungan.\n"
                "- χ² = 44,35, df = 2, **p < 0,001**, Cramér's V = 0,13 (hubungan lemah).\n\n"
            )
            if tukar_cluster is not None:
                teks += "**Koreksi data tidak saling lepas** (regresi logistik, SE cluster per rumah tangga; 2.466 pasangan dari 1.271 rumah tangga):\n"
                for _, b in tukar_cluster.iterrows():
                    teks += (f"- {b['Tipe']}: odds ratio (berapa kali lebih mungkin) = **{angka(b['Odds Ratio (vs Type A)'], 2)}** vs Type A, "
                             f"IK 95% {angka(b['Batas bawah 95%'], 2)}–{angka(b['Batas atas 95%'], 2)}, p = {teks_p(b['p-value (cluster)'])}\n")
                teks += "\nType C hanya punya 3 penukaran, jadi intervalnya lebar. Kampanye 9 dan 10 (Type B) terpotong 30 Juni, sehingga tingkat tukar Type B sedikit diremehkan."
            detail_statistik(teks)

    # --- korelasi ≠ sebab-akibat ---
    with kanan:
        with kartu("korelasi"):
            judul_grafik("Hati-hati: \"sering dapat promosi\" tidak sama dengan \"promosi membuat belanja naik\"")
            r = korelasi.loc["jml_kampanye", "monetary"]
            st.markdown(f'<div class="angka-besar">r = {angka(r, 2)}</div>', unsafe_allow_html=True)
            penjelasan("Pelanggan yang menerima banyak kampanye memang belanja lebih banyak. Tapi itu karena toko <b>memilih pelanggan besar</b> sebagai penerima, bukan karena kampanyenya.")
            label = {"recency": "Hari sejak belanja", "frequency": "Kunjungan", "monetary": "Total belanja",
                     "rata_keranjang": "Belanja/kunjungan", "porsi_diskon": "Porsi diskon",
                     "porsi_merek_toko": "Porsi merek toko", "jml_kampanye": "Jumlah kampanye"}
            kor = korelasi.rename(index=label, columns=label)
            segitiga = kor.where(np.tril(np.ones(kor.shape), k=-1).astype(bool))
            with st.expander("📐 Detail statistik"):
                st.markdown("**Korelasi Spearman** (dipakai karena data tidak normal; −1 s.d. +1). Kampanye vs total belanja r = 0,66, porsi diskon vs kunjungan r = 0,03 (tidak berhubungan).")
                fig = go.Figure(go.Heatmap(
                    z=segitiga.values, x=segitiga.columns, y=segitiga.index, zmin=-1, zmax=1,
                    colorscale=[[0, WARNA["biru"]], [0.5, "#FFFFFF"], [1, WARNA["sorot"]]],
                    text=segitiga.round(2).values, texttemplate="%{text}", showscale=False,
                    hovertemplate="%{y} vs %{x}: %{z:.2f}<extra></extra>"))
                rapikan(fig, 360)
                fig.update_yaxes(autorange="reversed")
                tampilkan(fig)

    kotak_aksi([
        "Jangan langsung menambah anggaran Type A. <b>Uji dulu dengan kelompok pembanding acak</b>, lalu ukur tambahan belanja, bukan hanya jumlah kupon ditukar.",
        "Hindari mengirim promosi besar ke pelanggan yang <b>tanpa promosi pun sudah rajin</b>; alihkan ke segmen yang perlu didorong.",
    ])


# =====================================================================
# ===== Halaman 6: SIAPA PELANGGANNYA (DEMOGRAFI) =====
# Kruskal-Wallis, Chi-square segmen, regresi linear, regresi logistik.
# =====================================================================
elif halaman == "🧑‍🤝‍🧑 Siapa Pelanggannya":
    kepala_halaman("🧑‍🤝‍🧑 Siapa Pelanggannya: Apakah Latar Belakang Keluarga Menentukan Belanja?",
                   "Hanya memakai ±800 rumah tangga yang punya data umur, pendapatan, dan keluarga")
    st.caption(CATATAN_UJI)

    rt_demo = rt_f[rt_f["punya_demografi"] == "Ya"]
    if len(rt_demo) == 0:
        st.warning("Filter saat ini tidak menyisakan rumah tangga yang punya data keluarga.")
        st.stop()

    kiri, kanan = st.columns(2)

    # --- median belanja per kelompok pendapatan ---
    with kiri:
        with kartu("pendapatan"):
            judul_grafik("Keluarga berpendapatan tinggi belanja paling banyak, kelompok lain mirip")
            med = rt_demo.groupby("pendapatan_grup")["monetary"].median().sort_index()
            warna = [WARNA["sorot"] if "Tinggi" in g else WARNA["abu"] for g in med.index]
            fig = go.Figure(go.Bar(x=[g[2:] for g in med.index], y=med.values, marker_color=warna,
                                   text=[dolar(v) for v in med.values], textposition="outside",
                                   hovertemplate="%{x}: median $%{y:,.0f}<extra></extra>"))
            rapikan(fig, 300)
            fig.update_yaxes(showticklabels=False, rangemode="tozero")
            tampilkan(fig)
            penjelasan("Angka = median total belanja Jan–Jun. Perbedaannya nyata secara statistik, tapi kecil secara praktis.")
            teks = "**Kruskal-Wallis** (H₀: median belanja sama di semua kelompok; H₁: minimal satu berbeda)\n\n| Faktor | H | p-value | ε² (ukuran efek) | Kesimpulan |\n|---|---|---|---|---|\n"
            for _, b in kruskal.iterrows():
                teks += f"| {b['Faktor']} | {angka(b['Statistik H'], 2)} | {teks_p(b['p-value'])} | {angka(b['Efek ε²'], 3)} | {b['Kesimpulan']} |\n"
            if kruskal_holm is not None:
                teks += "\n**Koreksi Holm** (karena 4 uji sekaligus):\n"
                for _, b in kruskal_holm.iterrows():
                    teks += f"- {b['Faktor']}: p (Holm) = {teks_p(b['p-value (Holm)'])} → {b['Kesimpulan setelah koreksi']}\n"
            teks += (
                "\n**Uji lanjut Dunn (Bonferroni):**\n"
                "- Pendapatan: kelompok **Tinggi ($125K+)** berbeda nyata dari semua kelompok lain; tiga kelompok lain tidak berbeda jauh.\n"
                "- Umur: satu-satunya pasangan berbeda adalah **Dewasa (35–54) vs Senior (55+)** (p ≈ 0,001; median ±$1.404 vs ±$1.030).\n"
                "- Ukuran keluarga: hampir tidak ada pasangan yang berbeda; setelah Holm hanya nyaris lolos (p = 0,049).\n\n"
                "ε² ≤ 0,04 = efek kecil: **nyata secara statistik, tapi tidak terlalu penting secara praktis**."
            )
            detail_statistik(teks)

    # --- porsi Juara per kelompok pendapatan (Chi-square) ---
    with kanan:
        with kartu("juara_pendapatan"):
            judul_grafik("Pelanggan Juara ada di semua kelompok pendapatan")
            porsi = (rt_demo.assign(juara=rt_demo["segmen"] == "🏆 Juara")
                     .groupby("pendapatan_grup")["juara"].mean().sort_index() * 100)
            # semua batang warna netral: pesannya "sama rata", tidak ada satu yang disorot
            fig = go.Figure(go.Bar(x=[g[2:] for g in porsi.index], y=porsi.values, marker_color=WARNA["biru"],
                                   text=[angka(v) + "%" for v in porsi.values], textposition="outside",
                                   hovertemplate="%{x}: %{y:.1f}% Juara<extra></extra>"))
            rapikan(fig, 300)
            fig.update_yaxes(showticklabels=False, rangemode="tozero")
            tampilkan(fig)
            penjelasan("Porsi pelanggan Juara hampir sama di setiap kelompok pendapatan. Kalau promosi hanya menyasar \"keluarga kaya\", toko akan melewatkan banyak pelanggan terbaiknya.")
            teks = "**Chi-square independensi** (segmen × faktor demografi). H₀: segmen tidak berhubungan dengan faktor tersebut.\n\n| Faktor | χ² | df | p-value | Cramér's V | Kesimpulan |\n|---|---|---|---|---|---|\n"
            for _, b in chi_segmen.iterrows():
                cramer = b["Cramér's V"]
                teks += f"| {b['Faktor']} | {angka(b['Chi-square'], 2)} | {int(b['df'])} | {teks_p(b['p-value'])} | {angka(cramer, 3)} | {b['Kesimpulan']} |\n"
            teks += "\nSemua p > 0,05 dan Cramér's V ≤ 0,09 → segmen **tidak berhubungan** dengan demografi."
            detail_statistik(teks)

    st.write("")
    kiri, kanan = st.columns(2)

    # --- regresi linear: pengaruh demografi pada belanja ---
    with kiri:
        with kartu("regresi"):
            judul_grafik("Latar belakang keluarga hanya menjelaskan 6 dari 100 bagian perbedaan belanja")
            nama_faktor = {
                "C(pendapatan_grup)[T.2 Menengah Bawah (35-74K)]": "Pendapatan menengah bawah",
                "C(pendapatan_grup)[T.3 Menengah Atas (75-124K)]": "Pendapatan menengah atas",
                "C(pendapatan_grup)[T.4 Tinggi (125K+)]": "Pendapatan tinggi",
                "C(umur_grup)[T.2 Dewasa (35-54)]": "Umur dewasa (35–54)",
                "C(umur_grup)[T.3 Senior (55+)]": "Umur senior (55+)",
                "C(punya_anak)[T.Ya]": "Punya anak",
                "C(menikah)[T.Ya]": "Menikah",
                "household_size_angka": "+1 anggota keluarga",
            }
            data = regresi.copy()
            data["nama"] = data["Faktor"].map(nama_faktor).fillna(data["Faktor"])
            data = data.sort_values("% perubahan belanja")
            warna = [WARNA["sorot"] if s.startswith("Ya") else WARNA["abu"] for s in data["Signifikan?"]]
            fig = go.Figure(go.Bar(y=data["nama"], x=data["% perubahan belanja"], orientation="h", marker_color=warna,
                                   text=[("+" if v > 0 else "") + angka(v) + "%" for v in data["% perubahan belanja"]],
                                   textposition="outside",
                                   hovertemplate="%{y}: %{x:.1f}% belanja<extra></extra>"))
            fig.add_vline(x=0, line_color=WARNA["utama"], line_width=1)
            rapikan(fig, 330)
            fig.update_xaxes(showticklabels=False)
            tampilkan(fig)
            penjelasan("Hanya keluarga berpendapatan tinggi (pink) yang jelas belanja lebih banyak: ±63% di atas keluarga berpendapatan rendah. Faktor lain tidak berpengaruh nyata.")
            teks = (
                "**Regresi linear berganda** — Y = log(total belanja); pembanding: pendapatan rendah, umur muda, tidak punya anak, tidak menikah.\n\n"
                "- R² = 0,058 (adj. R² = 0,049); uji F p < 0,001.\n"
                "- % perubahan = (e^koefisien − 1) × 100.\n"
                "- VIF semua < 5 (maks. 2,88) → tidak ada multikolinearitas serius.\n\n"
            )
            if regresi_hc3 is not None:
                teks += "| Faktor | Koefisien | p biasa | p HC3 (robust) |\n|---|---|---|---|\n"
                for _, b in regresi_hc3.iterrows():
                    teks += f"| {nama_faktor.get(b['Faktor'], b['Faktor'])} | {angka(b['Koefisien'], 3)} | {teks_p(b['p-value biasa'])} | {teks_p(b['p-value HC3'])} |\n"
                teks += "\nUmur senior berada tepat di batas (p = 0,053 biasa; 0,045 HC3) → sebut \"ada indikasi\", bukan dasar keputusan."
            detail_statistik(teks)

    # --- regresi logistik: siapa yang menukar kupon ---
    with kanan:
        with kartu("logit"):
            judul_grafik("Yang paling rajin menukar kupon adalah pelanggan yang sering dan banyak belanja")
            nama_or = {
                "pendapatan_grup = 2 Menengah Bawah (35-74K)": "Pendapatan menengah bawah",
                "pendapatan_grup = 3 Menengah Atas (75-124K)": "Pendapatan menengah atas",
                "pendapatan_grup = 4 Tinggi (125K+)": "Pendapatan tinggi",
                "umur_grup = 2 Dewasa (35-54)": "Umur dewasa (35–54)",
                "umur_grup = 3 Senior (55+)": "Umur senior (55+)",
                "punya_anak = Ya": "Punya anak",
                "menikah = Ya": "Menikah",
                "household_size_angka": "+1 anggota keluarga",
                "log_frekuensi": "Lebih sering datang",
                "log_keranjang": "Belanja lebih besar per kunjungan",
                "jml_kampanye": "+1 kampanye diterima",
            }
            data = odds_ratio.copy()
            data["nama"] = data["Faktor"].map(nama_or).fillna(data["Faktor"])
            data = data.sort_values("Odds Ratio")
            warna = [WARNA["sorot"] if s.startswith("Ya") else WARNA["abu"] for s in data["Signifikan?"]]
            fig = go.Figure()
            fig.add_scatter(x=data["Odds Ratio"], y=data["nama"], mode="markers+text",
                            marker=dict(color=warna, size=13),
                            error_x=dict(type="data", symmetric=False,
                                         array=data["Batas atas 95%"] - data["Odds Ratio"],
                                         arrayminus=data["Odds Ratio"] - data["Batas bawah 95%"],
                                         color=WARNA["abu"], thickness=1.5),
                            text=[angka(v, 1) + "×" for v in data["Odds Ratio"]], textposition="top center",
                            hovertemplate="%{y}: %{x:.2f} kali lebih mungkin<extra></extra>")
            fig.add_vline(x=1, line_color=WARNA["utama"], line_dash="dot")
            rapikan(fig, 380)
            fig.update_xaxes(title="Berapa kali lebih mungkin menukar kupon (garis = 1, tidak berpengaruh)")
            tampilkan(fig)
            penjelasan("Titik pink = berpengaruh nyata. Contoh: keluarga berpendapatan menengah bawah 2,5 kali lebih mungkin menukar kupon dibanding berpendapatan rendah.")
            teks = (
                "**Regresi logistik** — Y = pernah menukar kupon (1/0), n = 643 rumah tangga penerima kampanye yang punya demografi; 150 (23%) menukar.\n\n"
                "| Faktor | Odds ratio | IK 95% | p-value |\n|---|---|---|---|\n"
            )
            for _, b in odds_ratio.iterrows():
                teks += f"| {nama_or.get(b['Faktor'], b['Faktor'])} | {angka(b['Odds Ratio'], 2)} | {angka(b['Batas bawah 95%'], 2)}–{angka(b['Batas atas 95%'], 2)} | {teks_p(b['p-value'])} |\n"
            teks += "\nAUC data latih = 0,739; pseudo R² = 0,123. Catatan: jumlah kampanye dan frekuensi sebagian berhubungan \"otomatis\" dengan menukar kupon (lebih banyak kesempatan), jadi odds ratio-nya adalah asosiasi, bukan sebab-akibat."
            detail_statistik(teks)

    st.write("")

    # --- AUC validasi silang ---
    if auc_cv is not None:
        with kartu("auc"):
            judul_grafik("Kebiasaan belanja menebak penukar kupon jauh lebih baik daripada data keluarga")
            data = auc_cv.sort_values("AUC validasi silang")
            warna = [WARNA["abu"] if "Demografi" in m else WARNA["sorot"] for m in data["Model"]]
            fig = go.Figure(go.Bar(
                y=data["Model"], x=data["AUC validasi silang"], orientation="h", marker_color=warna,
                error_x=dict(type="data", array=data["Simpangan baku"], color=WARNA["teks_redup"], thickness=1.5),
                text=[angka(v, 2) for v in data["AUC validasi silang"]], textposition="inside",
                insidetextanchor="end", textfont=dict(color=WARNA["utama"], size=14),
                hovertemplate="%{y}: AUC %{x:.2f}<extra></extra>"))
            fig.add_vline(x=0.5, line_color=WARNA["utama"], line_dash="dot")
            fig.add_annotation(x=0.5, y=1.08, yref="paper", text="0,5 = menebak asal", showarrow=False,
                               font_color=WARNA["teks_redup"])
            rapikan(fig, 250)
            fig.update_xaxes(range=[0.4, 0.8], title="AUC (0,5 = menebak asal, 1 = sempurna)")
            tampilkan(fig)
            penjelasan("Model yang hanya memakai kebiasaan belanja sama baiknya dengan model lengkap (0,71). Model data keluarga saja hanya 0,60, tidak jauh dari menebak asal.")
            detail_statistik(
                "**AUC validasi silang 5-fold** (bertingkat/stratified) untuk 3 model regresi logistik. "
                "Dipakai karena AUC data latih (0,74) terlalu optimistis. Batang galat = simpangan baku AUC antar-fold. "
                "AUC ≥ 0,7 tergolong *acceptable*."
            )

    kotak_aksi([
        "Pilih target promosi dari <b>segmen belanja (RFM)</b>, bukan dari umur atau pendapatan saja.",
        "Kupon cocok untuk segmen <b>💜 Setia</b>, keluarga berpendapatan menengah bawah, dan pelanggan senior.",
    ])


# =====================================================================
# ===== Halaman 7: PRODUK YANG SERING DIBELI BERSAMA =====
# 10 pasangan kategori dengan lift tertinggi.
# =====================================================================
elif halaman == "🧺 Produk Dibeli Bersama":
    kepala_halaman("🧺 Produk yang Sering Dibeli Bersama",
                   "Analisis keranjang belanja dari 58.775 kunjungan dan 40 kategori produk terpopuler")
    st.caption("ℹ️ Hasil di halaman ini dihitung dari seluruh data, tidak ikut filter.")

    data = aturan.copy()
    data["pasangan"] = data["Jika membeli"].apply(nama_kategori) + " → " + data["Juga membeli"].apply(nama_kategori)
    data = data.sort_values("lift", ascending=False).reset_index(drop=True)
    teratas = data.iloc[0]

    with kartu("lift"):
        judul_grafik(f"Pembeli {nama_kategori(teratas['Jika membeli']).lower()} {angka(teratas['lift'], 1)} kali lebih mungkin juga membeli {nama_kategori(teratas['Juga membeli']).lower()}")
        warna = [WARNA["sorot"] if i == 0 else WARNA["abu"] for i in range(len(data))]
        fig = go.Figure(go.Bar(
            y=data["pasangan"], x=data["lift"], orientation="h", marker_color=warna,
            text=[angka(v, 1) + "×" for v in data["lift"]], textposition="outside",
            customdata=np.stack([data["support"] * 100, data["confidence"] * 100], axis=1),
            hovertemplate="%{y}<br>Lift %{x:.2f}×<br>Ada di %{customdata[0]:.1f}% keranjang"
                          "<br>Peluang beli kedua: %{customdata[1]:.0f}%<extra></extra>"))
        fig.add_vline(x=1, line_color=WARNA["utama"], line_dash="dot")
        rapikan(fig, 430)
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(showticklabels=False)
        tampilkan(fig)
        penjelasan("Pasangan terkuat adalah bahan masakan (bawang + kentang, bawang + tomat, pasta + sayur kaleng) dan pasangan pelengkap (salad + saus salad, sereal + snack sarapan).")
        detail_statistik(
            "**Market basket analysis (algoritma Apriori, mlxtend)** pada 40 kategori terpopuler.\n\n"
            "- **Support** = % keranjang yang berisi kedua produk.\n"
            "- **Confidence** = peluang membeli produk kedua jika sudah membeli produk pertama.\n"
            "- **Lift** = confidence ÷ support produk kedua; > 1 berarti dibeli bersama lebih sering dari kebetulan.\n"
            "- Kategori BBM dan COUPON/MISC tidak dipakai karena jumlah barangnya tidak wajar."
        )

    st.write("")
    kiri, kanan = st.columns([3, 2])
    with kiri:
        with kartu("tabel_aturan"):
            judul_grafik("Rincian 10 pasangan produk")
            tabel = pd.DataFrame({
                "Jika membeli": data["Jika membeli"].apply(nama_kategori),
                "Juga membeli": data["Juga membeli"].apply(nama_kategori),
                "Ada di % keranjang": (data["support"] * 100).round(1),
                "Peluang beli keduanya (%)": (data["confidence"] * 100).round(0),
                "Lift (×)": data["lift"].round(2),
            })
            st.dataframe(tabel, hide_index=True, use_container_width=True)
    with kanan:
        with kartu("arti_lift"):
            judul_grafik("Apa artinya?")
            st.markdown(
                """
                - **Ada di % keranjang** (*support*): seberapa umum pasangan ini.
                - **Peluang beli keduanya** (*confidence*): dari orang yang membeli produk pertama, berapa persen juga membeli produk kedua.
                - **Lift**: berapa kali lebih sering dibeli bersama daripada kebetulan. Lift 3,9 = hampir 4 kali lebih sering.
                """
            )

    kotak_aksi([
        "Buat <b>paket bundling</b> dan <b>kupon silang</b> (beli bawang, dapat kupon kentang) untuk pasangan di atas.",
        "<b>Dekatkan raknya</b>, misalnya saus salad di samping salad siap saji.",
    ])


# =====================================================================
# ===== Halaman 8: REKOMENDASI =====
# Tabel temuan, aksi, segmen + keterbatasan + kamus istilah.
# =====================================================================
elif halaman == "💡 Rekomendasi":
    kepala_halaman("💡 Rekomendasi untuk Toko",
                   "Ringkasan temuan dan langkah yang bisa langsung dijalankan")

    with kartu("rekomendasi"):
        judul_grafik("8 langkah dari temuan analisis")
        rekom = pd.DataFrame([
            ["Juara (28% pelanggan) menyumbang 58% penjualan.", "Buat program loyalitas: poin, layanan prioritas, kupon ulang tahun.", "🏆 Juara"],
            ["Kampanye 8 tidak menambah belanja; efek bersih hanya ±3% dan tidak nyata.", "Jangan kirim promosi besar ke pelanggan yang sudah rajin. Selalu sisakan kelompok pembanding acak (uji A/B).", "Semua"],
            ["Kupon Type A paling sering ditukar (13,5% vs 5,5% dan 3,4%).", "Uji Type A dengan kelompok pembanding; ukur tambahan belanja, bukan hanya kupon ditukar.", "Semua"],
            ["Segmen tidak berhubungan dengan latar belakang keluarga; data keluarga hanya menjelaskan 6%.", "Pilih target promosi dari segmen belanja (RFM), bukan umur atau pendapatan saja.", "💜 Setia, 🛍️ Sesekali"],
            ["Penukar kupon: pelanggan sering & besar belanja, keluarga menengah bawah, dan senior.", "Arahkan kupon ke kelompok ini.", "💜 Setia"],
            ["Toko ramai di sore hari dan akhir pekan.", "Tambah kasir dan stok di jam sibuk; promo jam sepi di pagi hari kerja.", "Semua"],
            ["Bawang + kentang, pasta + sayur kaleng, salad + saus sering dibeli bersama (lift 3,3–3,9).", "Paket bundling, kupon silang, rak berdekatan.", "💜 Setia"],
            ["Hampir Hilang sudah ±2 bulan tidak belanja.", "Pesan \"kami rindu Anda\" yang murah lewat email/SMS.", "💤 Hampir Hilang"],
        ], columns=["Temuan", "Aksi", "Untuk segmen"])
        rekom.index = rekom.index + 1
        st.dataframe(rekom, use_container_width=True)
        penjelasan("Urutan dimulai dari dampak terbesar: menjaga pelanggan Juara dan memperbaiki cara mengukur promosi.")

    st.write("")
    kiri, kanan = st.columns(2)
    with kiri:
        with kartu("keterbatasan"):
            judul_grafik("⚠️ Keterbatasan analisis")
            st.markdown(
                """
                - Transaksi hanya **Januari–Juni 2017**, bukan setahun penuh.
                - Data keluarga hanya ada untuk **±1/3 rumah tangga**.
                - Promosi **tidak dibagikan acak**, jadi efeknya adalah perkiraan terbaik, bukan bukti sebab-akibat sempurna.
                - 55% penerima kampanye 8 juga menerima kampanye lain (sudah dicek, hasil tidak berubah).
                - Uji plasebo mengandalkan asumsi tren yang sejajar.
                - Kupon dari kampanye yang berakhir setelah 30 Juni terpotong, jadi tingkat tukarnya sedikit diremehkan.
                - Data dari ritel di **Amerika Serikat** (dolar, produk AS).
                """
            )
    with kanan:
        with kartu("kamus"):
            judul_grafik("📖 Kamus Istilah")
            for istilah, arti in KAMUS.items():
                st.markdown(f"**{istilah}**: {arti}")

    kotak_aksi([
        "Mulai minggu depan: luncurkan <b>program loyalitas untuk 🏆 Juara</b>.",
        "Untuk promosi berikutnya: <b>sisihkan 10–20% calon penerima sebagai kelompok pembanding acak</b>, lalu bandingkan belanjanya.",
    ])


# =====================================================================
# Catatan kaki
# =====================================================================
st.markdown("---")
st.caption("Sumber: dataset belanja ritel (2.393 rumah tangga, Jan–Jun 2017) · Analisis: notebook Analisis_Ritel_revisi.ipynb · Dibuat dengan Streamlit + Plotly")
