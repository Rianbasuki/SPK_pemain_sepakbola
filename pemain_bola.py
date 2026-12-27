import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Konfigurasi Halaman
st.set_page_config(
    page_title="SPK Perekrutan Pemain Persebaya Surabaya (AHP)",
    page_icon="🐊",
    layout="wide"
)

# Nilai Random Index (RI) berdasarkan ukuran matriks (Saaty)
RI_DICT = {1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}

# Definisi Kriteria
criteria = ["Speed", "Stamina", "Durability", "Defense", "Passing", "Finishing"]
n = len(criteria)

# Preset Bobot Relatif (Rating 1-9 untuk menghasilkan matriks perbandingan yang PASTI KONSISTEN, CR ≈ 0)
TACTICAL_PRESETS = {
    "Manual (Atur Sendiri)": None,
    "⚡ Serangan Balik Cepat (Counter-Attack)": {
        "Speed": 9, "Stamina": 6, "Durability": 5, "Defense": 7, "Passing": 5, "Finishing": 8
    },
    "🚀 Umpan Panjang (Direct / Long Ball)": {
        "Speed": 5, "Stamina": 6, "Durability": 8, "Defense": 6, "Passing": 9, "Finishing": 8
    },
    "🎯 Penguasaan Bola (Possession / Tiki-Taka)": {
        "Speed": 6, "Stamina": 8, "Durability": 5, "Defense": 5, "Passing": 9, "Finishing": 6
    },
    "🔥 High Pressing / Ngeyel (Khas Bajul Ijo)": {
        "Speed": 8, "Stamina": 9, "Durability": 8, "Defense": 7, "Passing": 6, "Finishing": 6
    },
    "🛡️ Bertahan Solid (Low-Block)": {
        "Speed": 5, "Stamina": 7, "Durability": 8, "Defense": 9, "Passing": 4, "Finishing": 3
    }
}

def calculate_ahp(matrix):
    """Fungsi inti untuk menghitung Bobot Prioritas (Eigenvector) dan Consistency Ratio."""
    n = matrix.shape[0]
    col_sums = np.sum(matrix, axis=0)
    norm_matrix = matrix / col_sums
    weights = np.mean(norm_matrix, axis=1)
    weighted_sum = np.dot(matrix, weights)
    lambda_max = np.mean(weighted_sum / weights)
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0
    ri = RI_DICT.get(n, 1.24)
    cr = ci / ri if ri != 0 else 0
    return weights, lambda_max, ci, cr

def interpret_saaty(val):
    """Menerjemahkan nilai slider (-8 s.d. 8) menjadi kalimat skala Saaty."""
    labels = {
        1: "sama penting dengan",
        2: "sedikit mendekati lebih penting dari",
        3: "sedikit lebih penting dari",
        4: "cukup lebih penting dari",
        5: "lebih penting dari",
        6: "antara lebih penting dan sangat lebih penting dari",
        7: "sangat lebih penting dari",
        8: "sangat mendekati mutlak lebih penting dari",
        9: "mutlak lebih penting dari",
    }
    score = abs(val) + 1
    return score, labels.get(score, "lebih penting dari")

def update_sliders_from_preset():
    """Callback untuk otomatis mengubah nilai slider saat preset taktik dipilih."""
    selected = st.session_state.preset_selector
    preset_scores = TACTICAL_PRESETS[selected]
    if preset_scores is not None:
        for i in range(n):
            for j in range(i + 1, n):
                c1, c2 = criteria[i], criteria[j]
                diff = preset_scores[c1] - preset_scores[c2]
                # Membatasi rentang slider -8 sampai 8
                slider_val = int(max(-8, min(8, diff)))
                st.session_state[f"{i}_{j}"] = slider_val

# Header Aplikasi
st.title("🐊 SPK Perekrutan Pemain: Persebaya Surabaya")
st.markdown("""
**Metode: Analytical Hierarchy Process (AHP)**  
Aplikasi ini dirancang untuk membantu tim pelatih dan *scouting* **Persebaya Surabaya** dalam menentukan prioritas kriteria dan merangking kandidat pemain rekrutan baru sesuai gaya permainan *Bajul Ijo*.
""")

# Sidebar: 1. Pilihan Preset Gaya Permainan
st.sidebar.header("1. Pilih Skenario Gaya Permainan")
selected_preset = st.sidebar.selectbox(
    "Preset Taktik Pelatih:",
    options=list(TACTICAL_PRESETS.keys()),
    key="preset_selector",
    on_change=update_sliders_from_preset,
    help="Pilih gaya permainan untuk mengatur bobot slider secara otomatis dan konsisten."
)

# Sidebar: 2. Pembobotan Kriteria Manual (Skala Saaty)
st.sidebar.header("2. Pembobotan Kriteria (Skala Saaty 1-9)")
st.sidebar.info("""
**Panduan Skala:**
- **1:** Sama penting | **3:** Sedikit lebih penting
- **5:** Lebih penting | **7:** Sangat lebih penting
- **9:** Mutlak lebih penting
*(Geser ke kanan = Kriteria A lebih penting, ke kiri = Kriteria B lebih penting)*
""")

pairwise_matrix = np.ones((n, n))
pairwise_notes = []

for i in range(n):
    for j in range(i + 1, n):
        c1, c2 = criteria[i], criteria[j]
        key_name = f"{i}_{j}"
        if key_name not in st.session_state:
            st.session_state[key_name] = 0
            
        val = st.sidebar.slider(
            f"{c1} vs {c2}",
            min_value=-8,
            max_value=8,
            key=key_name,
            help=f"Geser ke kiri jika {c2} lebih penting, ke kanan jika {c1} lebih penting."
        )
        
        score, desc = interpret_saaty(val)
        if val > 0:
            pairwise_matrix[i, j] = score
            pairwise_matrix[j, i] = 1 / score
            pairwise_notes.append(f"**{c1}** {desc} **{c2}** (Skala {score}:1)")
        elif val < 0:
            pairwise_matrix[i, j] = 1 / score
            pairwise_matrix[j, i] = score
            pairwise_notes.append(f"**{c2}** {desc} **{c1}** (Skala {score}:1)")
        else:
            pairwise_matrix[i, j] = 1.0
            pairwise_matrix[j, i] = 1.0
            pairwise_notes.append(f"**{c1}** sama penting dengan **{c2}** (Skala 1:1)")

# Kalkulasi AHP
weights, lambda_max, ci, cr = calculate_ahp(pairwise_matrix)

# Layout Tab Utama
tab1, tab2, tab3 = st.tabs(["📊 Analisis Bobot & Konsistensi", "🏃 Evaluasi & Ranking Kandidat", "📖 Konteks & Metodologi AHP"])

with tab1:
    st.subheader("Matriks Perbandingan Berpasangan")
    df_matrix = pd.DataFrame(pairwise_matrix, index=criteria, columns=criteria)
    st.dataframe(df_matrix.style.format("{:.2f}").background_gradient(cmap="Greens"))
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Bobot Prioritas Kriteria")
        df_weights = pd.DataFrame({
            "Kriteria": criteria,
            "Bobot": weights,
            "Persentase (%)": weights * 100
        }).sort_values(by="Bobot", ascending=False).reset_index(drop=True)
        
        st.dataframe(df_weights.style.format({"Bobot": "{:.4f}", "Persentase (%)": "{:.2f}%"}))
        
        st.subheader("Uji Konsistensi (CR)")
        st.metric(label="Consistency Ratio (CR)", value=f"{cr:.4f}")
        if cr <= 0.10:
            st.success("✅ **KONSISTEN!** (CR ≤ 0.10). Pembobotan valid untuk perekrutan pemain Persebaya.")
        else:
            st.error("⚠️ **TIDAK KONSISTEN!** (CR > 0.10). Sesuaikan kembali slider di sidebar agar logika prioritas selaras.")
            
        with st.expander("Lihat Detail Perhitungan Konsistensi"):
            st.write(f"- **Lambda Max (λmax):** {lambda_max:.4f}")
            st.write(f"- **Consistency Index (CI):** {ci:.4f}")
            st.write(f"- **Random Index (RI) untuk n={n}:** {RI_DICT[n]}")

    with col2:
        st.subheader("Visualisasi Bobot Kriteria")
        fig, ax = plt.subplots(figsize=(6, 4))
        bars = ax.barh(df_weights["Kriteria"], df_weights["Persentase (%)"], color="#006B3C")
        ax.invert_yaxis()
        ax.set_xlabel("Persentase Kepentingan (%)")
        ax.set_title(f"Prioritas Kriteria: {selected_preset}")
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{width:.1f}%', va='center')
        st.pyplot(fig)

    # Keterangan & Interpretasi Otomatis
    st.divider()
    st.subheader("💡 Keterangan & Interpretasi Otomatis")

    top_crit = df_weights.iloc[0]["Kriteria"]
    top_pct = df_weights.iloc[0]["Persentase (%)"]
    low_crit = df_weights.iloc[-1]["Kriteria"]
    low_pct = df_weights.iloc[-1]["Persentase (%)"]

    tactical_map = {
        "Speed": "Cocok dengan identitas **transisi cepat & serangan balik eksplosif** khas Persebaya Surabaya.",
        "Stamina": "Cocok dengan karakter permainan **ngeyel & high pressing** selama 90 menit penuh.",
        "Durability": "Prioritas untuk menjaga **kebugaran skuad** di tengah padatnya jadwal kompetisi dan duel fisik.",
        "Defense": "Cocok untuk memperkuat **soliditas lini belakang / low-block** dan disiplin *man-marking*.",
        "Passing": "Cocok untuk **penguasaan bola (possession) maupun umpan panjang akurat** dari lini tengah/belakang.",
        "Finishing": "Berfokus pada **ketajaman lini serang** guna memaksimalkan setiap peluang di kotak penalti."
    }

    if cr <= 0.10:
        st.info(
            f"**Skenario Aktif:** {selected_preset}\n\n"
            f"**Prioritas Utama:** **{top_crit} ({top_pct:.2f}%)** menjadi faktor paling menentukan, "
            f"sementara **{low_crit} ({low_pct:.2f}%)** memiliki pengaruh paling kecil.\n\n"
            f"**Implikasi Taktik Bajul Ijo:** {tactical_map[top_crit]}\n\n"
            f"**Status Logika:** Rasio konsistensi (**{cr:.4f}**) valid (≤ 0.10)."
        )
    else:
        st.warning(
            f"**Perhatian Konsistensi:** Nilai CR saat ini **{cr:.4f}** (> 0.10). "
            f"Meskipun **{top_crit} ({top_pct:.2f}%)** sementara berada di puncak, "
            f"terdapat pertentangan logika antar slider perbandingan. Coba pilih salah satu **Preset Taktik** di sidebar atau sesuaikan slider."
        )

    with st.expander("Lihat Keterangan Lengkap Tiap Pasangan Kriteria", expanded=False):
        for note in pairwise_notes:
            st.markdown(f"- {note}")

with tab2:
    st.subheader("Input Data Skor Kandidat Pemain (Skala 1 - 100)")
    st.write("Edit langsung tabel di bawah ini sesuai data *scouting* kandidat rekrutan Persebaya Surabaya atau tambah baris baru.")
    
    default_players = pd.DataFrame([
        {"Nama Kandidat": "Kandidat A (Winger Cepat)", "Speed": 94, "Stamina": 86, "Durability": 79, "Defense": 48, "Passing": 81, "Finishing": 83},
        {"Nama Kandidat": "Kandidat B (Gelandang Box-to-Box)", "Speed": 79, "Stamina": 95, "Durability": 91, "Defense": 82, "Passing": 89, "Finishing": 74},
        {"Nama Kandidat": "Kandidat C (Bek Tengah Tangguh)", "Speed": 72, "Stamina": 82, "Durability": 92, "Defense": 95, "Passing": 76, "Finishing": 42},
        {"Nama Kandidat": "Kandidat D (Striker Target Man)", "Speed": 76, "Stamina": 75, "Durability": 84, "Defense": 38, "Passing": 72, "Finishing": 93},
    ])
    
    edited_df = st.data_editor(default_players, num_rows="dynamic", use_container_width=True)
    
    if not edited_df.empty:
        scores_matrix = edited_df[criteria].values
        final_scores = np.dot(scores_matrix, weights)
        
        result_df = edited_df.copy()
        result_df["Skor Akhir AHP"] = final_scores
        result_df = result_df.sort_values(by="Skor Akhir AHP", ascending=False).reset_index(drop=True)
        result_df.index = result_df.index + 1
        
        st.subheader(f"🏆 Ranking Kandidat — {selected_preset}")
        st.dataframe(
            result_df[["Nama Kandidat", "Skor Akhir AHP"] + criteria].style.format({"Skor Akhir AHP": "{:.2f}"})
            .background_gradient(subset=["Skor Akhir AHP"], cmap="Greens")
        )
        
        best_player = result_df.iloc[0]["Nama Kandidat"]
        best_score = result_df.iloc[0]["Skor Akhir AHP"]
        st.success(f"**Rekomendasi Rekrutmen Utama:** **{best_player}** menempati peringkat #1 dengan skor akhir **{best_score:.2f}**.")
        
        st.bar_chart(result_df.set_index("Nama Kandidat")["Skor Akhir AHP"])

with tab3:
    st.markdown("""
    ### Keunggulan Fitur Preset Gaya Permainan pada SPK AHP
    1. **Efisiensi Simulasi Taktik:** Pelatih dapat langsung berpindah antar filosofi (*Serangan Balik Cepat*, *Umpan Panjang*, *Penguasaan Bola*, *High Pressing*, hingga *Bertahan Solid*) tanpa menggeser 15 slider satu per satu.
    2. **Tetap Transparan & Fleksibel:** Setiap kali preset dipilih, seluruh slider di sidebar ikut bergerak sehingga pengguna tetap bisa melakukan penyesuaian manual sesuai kebutuhan skuad Persebaya.
    3. **Validasi Logika Otomatis:** Sistem tetap menghitung ulang *Consistency Ratio (CR)* setiap saat untuk memastikan seluruh keputusan memenuhi syarat validitas AHP (**CR ≤ 0.10**).
    """) 