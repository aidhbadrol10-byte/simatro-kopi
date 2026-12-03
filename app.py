import streamlit as st
import matplotlib.pyplot as plt
from fuzzy_simatro import hitung_fuzzy_mamdani, plot_hasil_defuzzifikasi

st.set_page_config(
    page_title="SIMATRO - Sistem Kematangan & Panen Buah Kopi",
    page_icon="🍒",
    layout="wide",
    initial_sidebar_state="collapsed",
)

FONT_STACK = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
TINGGI_HEADER = "3.5rem"

st.markdown(
    f"""
    <style>
    html, body, .stApp,
    p, h1, h2, h3, h4, h5, h6, label, li, td, th, div, button, input, textarea {{
        font-family: {FONT_STACK} !important;
    }}

    /* Judul & subjudul */
    h2, h3 {{
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em;
    }}

    [data-testid="stMetricLabel"] p {{
        font-size: 0.8rem !important;
        font-weight: 500 !important;
        opacity: 0.75;
    }}
    [data-testid="stMetricValue"] {{
        font-size: 1.35rem !important;
        font-weight: 600 !important;
    }}
    [data-testid="stMetricValue"] > div {{
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        line-height: 1.25 !important;
    }}

    [data-testid="stAlert"] p {{ font-size: 0.9rem !important; }}
    [data-testid="stTable"] td, [data-testid="stTable"] th {{ font-size: 0.85rem !important; }}
    [data-testid="stExpander"] summary p {{ font-size: 0.9rem !important; font-weight: 600 !important; }}

    .simatro-header {{
        position: fixed;
        top: 0; left: 0; right: 0;
        height: {TINGGI_HEADER};
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0 8rem 0 1.5rem;
        color: inherit;
        background: transparent;
        border-bottom: 1px solid rgba(128, 128, 128, 0.25);
        z-index: 999980;
    }}
    .simatro-header .brand {{
        font-size: 1.15rem; font-weight: 800; letter-spacing: -0.02em; white-space: nowrap;
    }}
    .simatro-header .tagline {{
        font-size: 0.8rem; opacity: 0.7; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }}


    header[data-testid="stHeader"] {{
        background: transparent !important;
        position: fixed !important;
        top: 0 !important; right: 0 !important; left: auto !important;
        width: auto !important;
        height: {TINGGI_HEADER} !important;
        z-index: 999990 !important;
    }}

     [data-testid="stAppDeployButton"], [data-testid="stDeployButton"],
    .stAppDeployButton, .stDeployButton {{
        display: none !important;
    }}

    [data-testid="stAppViewContainer"] {{
        top: {TINGGI_HEADER} !important;
        height: calc(100% - {TINGGI_HEADER}) !important;
    }}
    .block-container {{ padding-top: 1.5rem !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Helvetica", "Arial", "DejaVu Sans"]

st.markdown(
    '<div class="simatro-header">'
    '<span class="brand">🍒 SIMATRO</span>'
    '<span class="tagline">Sistem Penentuan Tingkat Kematangan &amp; Rekomendasi Panen Buah Kopi'
    ' · Fuzzy Mamdani (Centroid) · Kopi Robusta</span>'
    '</div>',
    unsafe_allow_html=True,
)

opsi_warna = {
    "Hijau (10)": 10.0,
    "Oranye (50)": 50.0,
    "Merah (90)": 100.0,
}

with st.container(border=True):
    st.subheader("Parameter Kondisi Buah Kopi")
    c_in1, c_in2 = st.columns(2, gap="large")
    with c_in1:
        pilihan = st.selectbox(
            "1. Kondisi Warna Kulit Buah",
            list(opsi_warna.keys()),
            index=1,  # default: Oranye (50)
        )
    with c_in2:
        umur_val = st.slider(
            "2. Umur Buah Sejak Berbunga (Bulan)",
            min_value=1,
            max_value=12,
            value=9,  # default: 9 bulan sesuai simulasi Bab 2.5
        )
warna_val = opsi_warna[pilihan]

# PERHITUNGAN
hasil = hitung_fuzzy_mamdani(warna_val, umur_val)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Indeks Kematangan (Z)", f"{hasil['skor']} / 100")
col2.metric("Kategori Kematangan", hasil["kategori"])
col3.metric("Waktu Proses", f"{hasil['waktu_ms']} ms")
col4.metric("Aturan Aktif", f"{len(hasil['aturan_aktif'])} dari 12")

if hasil["kategori"] == "Kurang Matang":
    st.warning(f"**Rekomendasi Panen:** {hasil['rekomendasi']}")
elif hasil["kategori"] == "Matang":
    st.success(f"**Rekomendasi Panen:** {hasil['rekomendasi']}")
else:
    st.error(f"**Rekomendasi Panen:** {hasil['rekomendasi']}")

st.subheader("Visualisasi Kurva Fungsi Keanggotaan & Area Agregasi")
fig = plot_hasil_defuzzifikasi(warna_val, umur_val, hasil)
st.pyplot(fig)

with st.expander("Lihat Rincian Proses Fuzzifikasi & Evaluasi Aturan (Mamdani)", expanded=True):
    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("**1. Derajat Keanggotaan Warna Buah**")
        st.json({k: round(v, 2) for k, v in hasil["mu_warna"].items()})
    with c_right:
        st.markdown("**2. Derajat Keanggotaan Umur Buah**")
        st.json({k: round(v, 2) for k, v in hasil["mu_umur"].items()})

    st.markdown("**3. Evaluasi Aturan Aktif (Implikasi MIN)**")
    st.table(hasil["aturan_aktif"])
