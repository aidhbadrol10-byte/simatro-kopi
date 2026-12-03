import time
import numpy as np
import matplotlib.pyplot as plt


def trapmf(x, params):
    """Fungsi keanggotaan trapesium (sesuai Bab 3.2 laporan)."""
    a, b, c, d = params
    x_arr = np.asarray(x, dtype=float)
    y = np.zeros_like(x_arr, dtype=float)

    if b > a:
        idx = (x_arr > a) & (x_arr < b)
        y[idx] = (x_arr[idx] - a) / (b - a)

    idx = (x_arr >= b) & (x_arr <= c)
    y[idx] = 1.0

    if d > c:
        idx = (x_arr > c) & (x_arr < d)
        y[idx] = (d - x_arr[idx]) / (d - c)

    return float(y) if np.ndim(x) == 0 else y


def trimf(x, params):
    """Fungsi keanggotaan segitiga (sesuai Bab 3.2 laporan)."""
    a, b, c = params
    return trapmf(x, [a, b, b, c])


def hitung_fuzzy_mamdani(warna_input: float, umur_input: float):
    """
    4 tahap inferensi Fuzzy Mamdani sesuai Bab II:
    1. Fuzzifikasi
    2. Evaluasi 12 Aturan (Implikasi MIN)
    3. Agregasi Output (Komposisi MAX)
    4. Defuzzifikasi (Centroid)
    """
    start_time = time.perf_counter()

    # 1. FUZZIFIKASI
    mu_warna = {
        "Hijau": trapmf(warna_input, [0, 0, 25, 50]),
        "Oranye": trimf(warna_input, [25, 50, 75]),
        "Merah": trapmf(warna_input, [50, 75, 100, 100]),
    }

    mu_umur = {
        "1-3 Bulan": trapmf(umur_input, [1, 1, 2, 4]),
        "4-6 Bulan": trapmf(umur_input, [2, 4, 5, 7]),
        "7-9 Bulan": trapmf(umur_input, [5, 7, 8, 10]),
        "10-12 Bulan": trapmf(umur_input, [8, 10, 12, 12]),
    }

    # 2. BASIS ATURAN (12 aturan sesuai Tabel Bab 2.4)
    rules = [
        ("R1", "Hijau", "1-3 Bulan", "Kurang Matang"),
        ("R2", "Hijau", "4-6 Bulan", "Kurang Matang"),
        ("R3", "Hijau", "7-9 Bulan", "Kurang Matang"),
        ("R4", "Hijau", "10-12 Bulan", "Kurang Matang"),
        ("R5", "Oranye", "1-3 Bulan", "Kurang Matang"),
        ("R6", "Oranye", "4-6 Bulan", "Kurang Matang"),
        ("R7", "Oranye", "7-9 Bulan", "Matang"),
        ("R8", "Oranye", "10-12 Bulan", "Matang"),
        ("R9", "Merah", "1-3 Bulan", "Kurang Matang"),
        ("R10", "Merah", "4-6 Bulan", "Kurang Matang"),
        ("R11", "Merah", "7-9 Bulan", "Matang"),
        ("R12", "Merah", "10-12 Bulan", "Sangat Matang"),
    ]

    aturan_aktif = []
    alpha_output = {"Kurang Matang": 0.0, "Matang": 0.0, "Sangat Matang": 0.0}

    for kode, w_label, u_label, out_label in rules:
        alpha = min(mu_warna[w_label], mu_umur[u_label])  # Implikasi MIN
        if alpha > 0:
            aturan_aktif.append({
                "Kode": kode,
                "Premis": f"Warna = {w_label} ({mu_warna[w_label]:.2f}) AND Umur = {u_label} ({mu_umur[u_label]:.2f})",
                "Alpha": round(alpha, 4),
                "Konsekuen": out_label,
            })
        # 3. AGREGASI (MAX)
        if alpha > alpha_output[out_label]:
            alpha_output[out_label] = alpha

    # 4. DEFUZZIFIKASI (CENTROID, titik diskrit kelipatan 10 sesuai Bab 2.5)
    z_diskrit = np.arange(0, 101, 10, dtype=float)
    mu_km = np.minimum(trapmf(z_diskrit, [0, 0, 30, 50]), alpha_output["Kurang Matang"])
    mu_mt = np.minimum(trimf(z_diskrit, [35, 60, 85]), alpha_output["Matang"])
    mu_sm = np.minimum(trapmf(z_diskrit, [65, 85, 100, 100]), alpha_output["Sangat Matang"])
    mu_agregasi = np.maximum(mu_km, np.maximum(mu_mt, mu_sm))

    if np.sum(mu_agregasi) == 0:
        z_crisp = 0.0
    else:
        z_crisp = float(np.sum(mu_agregasi * z_diskrit) / np.sum(mu_agregasi))

    # Kategori & rekomendasi panen (cocokkan batas dengan Bab 2.3.2 & 2.4)
    if z_crisp < 45:
        kategori = "Kurang Matang"
        rekomendasi = "Tunda panen, buah masih muda"
    elif z_crisp <= 75:
        kategori = "Matang"
        rekomendasi = "Siap panen optimal (petik merah)"
    else:
        kategori = "Sangat Matang"
        rekomendasi = "Segera panen sebelum lewat matang/rontok"

    waktu_ms = (time.perf_counter() - start_time) * 1000

    return {
        "skor": round(z_crisp, 2),
        "kategori": kategori,
        "rekomendasi": rekomendasi,
        "mu_warna": mu_warna,
        "mu_umur": mu_umur,
        "aturan_aktif": aturan_aktif,
        "alpha_output": alpha_output,
        "waktu_ms": round(waktu_ms, 3),
    }


def plot_hasil_defuzzifikasi(warna_input: float, umur_input: float, hasil: dict):
    """Grafik 3 panel: Input Warna, Input Umur, Area Agregasi Output."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    # Grafik 1: Warna Buah
    x_w = np.linspace(0, 100, 500)
    axes[0].plot(x_w, trapmf(x_w, [0, 0, 25, 50]), "g-", label="Hijau")
    axes[0].plot(x_w, trimf(x_w, [25, 50, 75]), color="orange", label="Oranye")
    axes[0].plot(x_w, trapmf(x_w, [50, 75, 100, 100]), "r-", label="Merah")
    axes[0].axvline(warna_input, color="black", linestyle="--", label=f"Input ({warna_input})")
    axes[0].set_title("Input: Warna Buah Kopi")
    axes[0].set_xlabel("Skala Warna (0 - 100)")
    axes[0].set_ylabel("Derajat Keanggotaan (μ)")
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend(fontsize=8)

    # Grafik 2: Umur Buah
    x_u = np.linspace(1, 12, 500)
    axes[1].plot(x_u, trapmf(x_u, [1, 1, 2, 4]), label="1-3 Bln")
    axes[1].plot(x_u, trapmf(x_u, [2, 4, 5, 7]), label="4-6 Bln")
    axes[1].plot(x_u, trapmf(x_u, [5, 7, 8, 10]), label="7-9 Bln")
    axes[1].plot(x_u, trapmf(x_u, [8, 10, 12, 12]), label="10-12 Bln")
    axes[1].axvline(umur_input, color="black", linestyle="--", label=f"Input ({umur_input} bln)")
    axes[1].set_title("Input: Umur Buah Kopi")
    axes[1].set_xlabel("Umur Buah (Bulan)")
    axes[1].grid(True, linestyle="--", alpha=0.5)
    axes[1].legend(fontsize=8)

    # Grafik 3: Output & Area Agregasi
    z = np.linspace(0, 100, 500)
    km = trapmf(z, [0, 0, 30, 50])
    mt = trimf(z, [35, 60, 85])
    sm = trapmf(z, [65, 85, 100, 100])

    agregasi = np.maximum(
        np.minimum(km, hasil["alpha_output"]["Kurang Matang"]),
        np.maximum(
            np.minimum(mt, hasil["alpha_output"]["Matang"]),
            np.minimum(sm, hasil["alpha_output"]["Sangat Matang"]),
        ),
    )

    axes[2].plot(z, km, "b--", alpha=0.6, label="Kurang Matang")
    axes[2].plot(z, mt, "g--", alpha=0.6, label="Matang")
    axes[2].plot(z, sm, "r--", alpha=0.6, label="Sangat Matang")
    axes[2].fill_between(z, 0, agregasi, color="gold", alpha=0.45, label="Area Agregasi")
    axes[2].axvline(hasil["skor"], color="black", linewidth=2, label=f"Centroid = {hasil['skor']}")
    axes[2].set_title("Output: Indeks Kematangan")
    axes[2].set_xlabel("Indeks Kematangan (0 - 100)")
    axes[2].grid(True, linestyle="--", alpha=0.5)
    axes[2].legend(fontsize=8)

    plt.tight_layout()
    plt.close(fig)  # perbaikan: cegah penumpukan memori
    return fig