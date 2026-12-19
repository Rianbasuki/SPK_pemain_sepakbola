import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Konfigurasi Halaman
st.set_page_config(
    page_title="SPK Pemilihan Pemain Sepak Bola (AHP)",
    page_icon="⚽",
    layout="wide"
)

# Nilai Random Index (RI) berdasarkan ukuran matriks (Saaty)
RI_DICT = {1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}

def calculate_ahp(matrix):
    """Fungsi inti untuk menghitung Bobot Prioritas (Eigenvector) dan Consistency Ratio."""
    n = matrix.shape[0]
    
    # 1. Normalisasi Matriks
    col_sums = np.sum(matrix, axis=0)
    norm_matrix = matrix / col_sums
    
    # 2. Hitung Bobot Prioritas (Rata-rata baris)
    weights = np.mean(norm_matrix, axis=1)
    
    # 3. Hitung Lambda Max (Weighted Sum / Weights)
    weighted_sum = np.dot(matrix, weights)
    lambda_max = np.mean(weighted_sum / weights)
    
    # 4. Hitung Consistency Index (CI)
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0
    
    # 5. Hitung Consistency Ratio (CR)
    ri = RI_DICT.get(n, 1.24)
    cr = ci / ri if ri != 0 else 0
    
    return weights, lambda_max, ci, cr

# Header Aplikasi
st.title("⚽ Sistem Pendukung Keputusan: Pemilihan Pemain Sepak Bola")
st.markdown("""
**Metode: Analytical Hierarchy Process (AHP)**  
Aplikasi ini dirancang untuk membantu tim pencari bakat (*scout*) dan pelatih dalam menentukan prioritas kriteria dan merangking pemain secara objektif.
""")

# Definisi Kriteria
criteria = ["Speed", "Stamina", "Durability", "Defense", "Passing", "Finishing"]
n = len(criteria)

# Sidebar untuk Input Perbandingan Berpasangan
st.sidebar.header("1. Pembobotan Kriteria (Skala Saaty 1-9)")
st.sidebar.info("""
**Panduan Skala:**
- **1:** Sama penting
- **3:** Sedikit lebih penting
- **5:** Lebih penting
- **7:** Sangat lebih penting
- **9:** Mutlak lebih penting
*(Gunakan slider: ke kanan = Kriteria A lebih penting, ke kiri = Kriteria B lebih penting)*
""")

# Inisialisasi matriks identitas
pairwise_matrix = np.ones((n, n))

# Membangun input slider di sidebar untuk segitiga atas matriks
for i in range(n):
    for j in range(i + 1, n):
        c1, c2 = criteria[i], criteria[j]
        # Slider dari -8 sampai 8 (0 berarti 1:1)
        val = st.sidebar.slider(
            f"{c1} vs {c2}",
            min_value=-8,
            max_value=8,
            value=0,
            key=f"{i}_{j}",
            help=f"Geser ke kiri jika {c2} lebih penting, ke kanan jika {c1} lebih penting."
        )
        
        if val > 0:
            score = val + 1
            pairwise_matrix[i, j] = score
            pairwise_matrix[j, i] = 1 / score
        elif val < 0:
            score = abs(val) + 1
            pairwise_matrix[i, j] = 1 / score
            pairwise_matrix[j, i] = score
        else:
            pairwise_matrix[i, j] = 1.0
            pairwise_matrix[j, i] = 1.0

# Kalkulasi AHP
weights, lambda_max, ci, cr = calculate_ahp(pairwise_matrix)

# Layout Tab Utama
tab1, tab2, tab3 = st.tabs(["📊 Analisis Bobot & Konsistensi", "🏃 Evaluasi & Ranking Pemain", "📖 Metodologi AHP"])

with tab1:
    st.subheader("Matriks Perbandingan Berpasangan")
    df_matrix = pd.DataFrame(pairwise_matrix, index=criteria, columns=criteria)
    st.dataframe(df_matrix.style.format("{:.2f}").background_gradient(cmap="Blues"))
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Bobot Prioritas Kriteria")
        df_weights = pd.DataFrame({
            "Kriteria": criteria,
            "Bobot": weights,
            "Persentase (%)": weights * 100
        }).sort_values(by="Bobot", ascending=False).reset_index(drop=True)
        
        st.dataframe(df_weights.style.format({"Bobot": "{:.4f}", "Persentase (%)": "{:.2f}%"}))
        
        # Status Konsistensi
        st.subheader("Uji Konsistensi (CR)")
        st.metric(label="Consistency Ratio (CR)", value=f"{cr:.4f}")
        if cr <= 0.10:
            st.success("✅ **KONSISTEN!** (CR ≤ 0.10). Pembobotan Anda dapat digunakan untuk pengambilan keputusan.")
        else:
            st.error("⚠️ **TIDAK KONSISTEN!** (CR > 0.10). Mohon sesuaikan kembali slider perbandingan di sidebar agar logika prioritas Anda lebih konsisten.")
            
        with st.expander("Lihat Detail Perhitungan Konsistensi"):
            st.write(f"- **Lambda Max (λmax):** {lambda_max:.4f}")
            st.write(f"- **Consistency Index (CI):** {ci:.4f}")
            st.write(f"- **Random Index (RI) untuk n={n}:** {RI_DICT[n]}")

    with col2:
        st.subheader("Visualisasi Bobot Kriteria")
        fig, ax = plt.subplots(figsize=(6, 4))
        bars = ax.barh(df_weights["Kriteria"], df_weights["Persentase (%)"], color="#1f77b4")
        ax.invert_yaxis()
        ax.set_xlabel("Persentase Kepentingan (%)")
        ax.set_title("Distribusi Prioritas Kriteria")
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{width:.1f}%', va='center')
        st.pyplot(fig)

with tab2:
    st.subheader("Input Data Skor Pemain (Skala 1 - 100)")
    st.write("Anda dapat mengedit langsung tabel di bawah ini untuk mensimulasikan statistik pemain atau menambah baris baru.")
    
    # Data default kandidat pemain
    default_players = pd.DataFrame([
        {"Nama Pemain": "Pemain A (Winger Cepat)", "Speed": 94, "Stamina": 85, "Durability": 78, "Defense": 45, "Passing": 80, "Finishing": 84},
        {"Nama Pemain": "Pemain B (Box-to-Box)", "Speed": 78, "Stamina": 96, "Durability": 92, "Defense": 82, "Passing": 88, "Finishing": 72},
        {"Nama Pemain": "Pemain C (Bek Tengah)", "Speed": 72, "Stamina": 80, "Durability": 90, "Defense": 95, "Passing": 75, "Finishing": 40},
        {"Nama Pemain": "Pemain D (Target Man)", "Speed": 75, "Stamina": 74, "Durability": 82, "Defense": 35, "Passing": 70, "Finishing": 93},
    ])
    
    # Editor tabel interaktif
    edited_df = st.data_editor(default_players, num_rows="dynamic", use_container_width=True)
    
    if not edited_df.empty:
        # Hitung Skor Akhir (Perkalian Matriks antara Skor Pemain & Bobot AHP)
        scores_matrix = edited_df[criteria].values
        final_scores = np.dot(scores_matrix, weights)
        
        result_df = edited_df.copy()
        result_df["Skor Akhir AHP"] = final_scores
        result_df = result_df.sort_values(by="Skor Akhir AHP", ascending=False).reset_index(drop=True)
        result_df.index = result_df.index + 1  # Ranking mulai dari 1
        
        st.subheader("🏆 Hasil Perangkingan Pemain")
        st.dataframe(
            result_df[["Nama Pemain", "Skor Akhir AHP"] + criteria].style.format({"Skor Akhir AHP": "{:.2f}"})
            .background_gradient(subset=["Skor Akhir AHP"], cmap="Greens")
        )
        
        # Grafik Perbandingan Skor Akhir
        st.bar_chart(result_df.set_index("Nama Pemain")["Skor Akhir AHP"])

with tab3:
    st.markdown("""
    ### Mengapa Menggunakan AHP dalam Sepak Bola?
    1. **Mengatasi Subjektivitas:** Pelatih sering memiliki bias. AHP mengubah intuisi menjadi angka matriks.
    2. **Validasi Logika (CR):** Jika Pelatih mengatakan *Speed > Stamina*, dan *Stamina > Defense*, maka secara logis *Speed* harus lebih penting dari *Defense*. Jika tidak, *Consistency Ratio (CR)* akan > 0.10 dan sistem akan memperingatkan.
    3. **Fleksibilitas Taktik:** 
       - Untuk taktik **Gegenpressing**, naikkan bobot *Stamina*, *Speed*, dan *Durability*.
       - Untuk taktik **Tiki-Taka**, naikkan bobot *Passing* dan *Stamina*.
    """)