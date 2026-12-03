import streamlit as st
from fuzzy_simatro import hitung_fuzzy_mamdani, plot_hasil_defuzzifikasi

st.set_page_config(
    page_title="SIMATRO - Sistem Kematangan & Panen Buah Kopi",
    page_icon="🍒",
    layout="wide",
)

st.title("SIMATRO: Sistem Penentuan Tingkat Kematangan & Rekomendasi Panen Buah Kopi")
st.caption("Metode Inferensi: Logika Fuzzy Mamdani (Defuzzifikasi Centroid) — Komoditas Kopi Robusta")

st.divider()

# Panel Input di Sidebar
with st.sidebar:
    st.header("Parameter Kondisi Buah Kopi")

    opsi_warna = {
        "Hijau Pekat (Mentah) — Nilai 15": 15.0,
        "Hijau Kekuningan — Nilai 35": 35.0,
        "Oranye — Nilai 50": 50.0,
        "Oranye Kemerahan — Nilai 65": 65.0,
        "Merah Cerah / Penuh — Nilai 85": 85.0,
        "Input Skala Manual (0–100)": None,
    }

    pilihan = st.selectbox(
        "1. Kondisi Warna Kulit Buah",
        list(opsi_warna.keys()),
        index=3,  # Default: Oranye Kemerahan (65) sesuai simulasi Bab 2.5
    )

    if opsi_warna[pilihan] is None:
        warna_val = st.slider("Masukkan Skala Warna (0 - 100)", 0, 100, 65)
    else:
        warna_val = opsi_warna[pilihan]

    umur_val = st.slider(
        "2. Umur Buah Sejak Berbunga (Bulan)",
        min_value=1,
        max_value=12,
        value=9,  # Default: 9 bulan sesuai simulasi Bab 2.5
    )

# Perhitungan otomatis setiap input berubah
hasil = hitung_fuzzy_mamdani(warna_val, umur_val)

# Ringkasan Output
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

# Visualisasi
st.subheader("Visualisasi Kurva Fungsi Keanggotaan & Area Agregasi")
fig = plot_hasil_defuzzifikasi(warna_val, umur_val, hasil)
st.pyplot(fig)

# Rincian proses Mamdani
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