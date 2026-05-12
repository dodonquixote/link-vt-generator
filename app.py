"""
╔══════════════════════════════════════════════════════════════╗
║         TikTok Video Link Generator — Streamlit Dashboard    ║
║         Memproses data video TikTok dan generate URL         ║
╚══════════════════════════════════════════════════════════════╝

Author  : Generated via Claude
Version : 1.0.0
"""

import io
import time
import pandas as pd
import streamlit as st

# ─────────────────────────────────────────────────
# KONFIGURASI HALAMAN
# ─────────────────────────────────────────────────
st.set_page_config(
    page_title="TikTok Link Generator",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────
# CUSTOM CSS — Styling agar tampilan lebih menarik
# ─────────────────────────────────────────────────
st.markdown(
    """
    <style>
        /* Import Google Font */
        @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@400;500;700&display=swap');

        /* Root variables */
        :root {
            --pink:    #FE2C55;
            --black:   #010101;
            --teal:    #25F4EE;
            --card-bg: #1a1a2e;
            --border:  rgba(255,255,255,0.08);
        }

        /* Global font */
        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        /* App background */
        .stApp {
            background: linear-gradient(135deg, #0d0d0d 0%, #1a0a1a 50%, #0a0d1a 100%);
        }

        /* ── Metric cards ── */
        [data-testid="metric-container"] {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 1rem 1.2rem;
            backdrop-filter: blur(8px);
        }
        [data-testid="stMetricValue"] { color: var(--teal) !important; font-family: 'Space Mono', monospace; }
        [data-testid="stMetricLabel"] { color: rgba(255,255,255,0.55) !important; font-size: 0.8rem; }

        /* ── File uploader ── */
        [data-testid="stFileUploader"] {
            border: 2px dashed var(--pink);
            border-radius: 12px;
            background: rgba(254, 44, 85, 0.04);
            padding: 1rem;
        }

        /* ── Buttons ── */
        .stButton > button {
            background: linear-gradient(135deg, var(--pink), #a8003a);
            color: white;
            border: none;
            border-radius: 8px;
            font-family: 'Space Mono', monospace;
            font-weight: 700;
            letter-spacing: 0.5px;
            padding: 0.55rem 1.6rem;
            transition: opacity 0.2s, transform 0.15s;
        }
        .stButton > button:hover { opacity: 0.88; transform: translateY(-1px); }
        .stButton > button:active { transform: translateY(0); }

        /* ── Download button ── */
        .stDownloadButton > button {
            background: linear-gradient(135deg, var(--teal), #009e97) !important;
            color: #010101 !important;
            font-family: 'Space Mono', monospace;
            font-weight: 700;
            border-radius: 8px;
            border: none;
        }
        .stDownloadButton > button:hover { opacity: 0.85; }

        /* ── Dataframe ── */
        [data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

        /* ── Section headers ── */
        .section-title {
            font-family: 'Space Mono', monospace;
            font-size: 1rem;
            font-weight: 700;
            color: var(--teal);
            letter-spacing: 1px;
            text-transform: uppercase;
            margin-bottom: 0.5rem;
            border-left: 3px solid var(--pink);
            padding-left: 0.6rem;
        }

        /* ── Badge chip ── */
        .badge {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            font-family: 'Space Mono', monospace;
        }
        .badge-success { background: rgba(37,244,238,0.15); color: var(--teal); border: 1px solid var(--teal); }
        .badge-danger  { background: rgba(254,44,85,0.15);  color: var(--pink); border: 1px solid var(--pink); }

        /* ── Info/warning boxes ── */
        .stAlert { border-radius: 10px; }

        /* ── Sidebar ── */
        [data-testid="stSidebar"] {
            background: rgba(10,10,20,0.85);
            border-right: 1px solid var(--border);
        }
        [data-testid="stSidebar"] * { color: rgba(255,255,255,0.85) !important; }

        /* ── Progress bar color ── */
        .stProgress > div > div { background: linear-gradient(90deg, var(--pink), var(--teal)); }
    </style>
    """,
    unsafe_allow_html=True,
)


# ═══════════════════════════════════════════════════════════════
# KONSTANTA & KONFIGURASI
# ═══════════════════════════════════════════════════════════════

REQUIRED_COLUMNS = {"Creator name", "Video ID", "Post time"}
TIKTOK_URL_TEMPLATE = "https://www.tiktok.com/@{username}/video/{video_id}"
DELIMITER = ";"
OUTPUT_COLUMNS = ["Username", "Video ID", "Video Link", "Upload Date", "Status"]


# ═══════════════════════════════════════════════════════════════
# MODUL 1 — FILE READING
# Membaca file CSV atau XLSX yang diupload
# ═══════════════════════════════════════════════════════════════

def read_uploaded_file(uploaded_file) -> pd.DataFrame:
    """
    Membaca file yang diupload (CSV dengan delimiter ';' atau XLSX).
    Mengembalikan DataFrame mentah.

    Args:
        uploaded_file: File object dari st.file_uploader

    Returns:
        pd.DataFrame berisi data mentah

    Raises:
        ValueError: Jika format file tidak didukung
        Exception : Jika file rusak atau tidak bisa dibaca
    """
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file, delimiter=DELIMITER, dtype=str)
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file, dtype=str)
    else:
        raise ValueError(
            f"Format file **{uploaded_file.name}** tidak didukung. "
            "Gunakan file `.csv` (delimiter `;`) atau `.xlsx`."
        )

    # Strip whitespace dari nama kolom
    df.columns = df.columns.str.strip()
    return df


# ═══════════════════════════════════════════════════════════════
# MODUL 2 — VALIDASI
# Memeriksa kelengkapan kolom & kualitas data per baris
# ═══════════════════════════════════════════════════════════════

def validate_columns(df: pd.DataFrame) -> list[str]:
    """
    Memeriksa apakah semua kolom yang diperlukan ada di DataFrame.

    Returns:
        list[str] — daftar kolom yang hilang (kosong jika semua ada)
    """
    return [col for col in REQUIRED_COLUMNS if col not in df.columns]


def validate_row(username: str, video_id: str) -> tuple[bool, str]:
    """
    Memvalidasi satu baris data.

    Args:
        username : Nilai dari kolom 'Creator name'
        video_id : Nilai dari kolom 'Video ID'

    Returns:
        (is_valid: bool, reason: str)
    """
    if not username:
        return False, "Creator name kosong"
    if not video_id:
        return False, "Video ID kosong"
    return True, "OK"


# ═══════════════════════════════════════════════════════════════
# MODUL 3 — DATA CLEANING
# Membersihkan dan menyiapkan data sebelum diproses
# ═══════════════════════════════════════════════════════════════

def clean_value(value) -> str:
    """
    Membersihkan nilai string:
    - Ganti NaN/None dengan string kosong
    - Hapus spasi di awal/akhir
    """
    if pd.isna(value):
        return ""
    return str(value).strip()


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Membersihkan kolom-kolom yang relevan dari DataFrame.
    Mengembalikan DataFrame yang sudah bersih.
    """
    df = df.copy()
    df["Creator name"] = df["Creator name"].apply(clean_value)
    df["Video ID"]     = df["Video ID"].apply(clean_value)
    df["Post time"]    = df["Post time"].apply(clean_value)
    return df


# ═══════════════════════════════════════════════════════════════
# MODUL 4 — URL GENERATOR
# Memproses data dan menghasilkan TikTok link
# ═══════════════════════════════════════════════════════════════

def build_tiktok_url(username: str, video_id: str) -> str:
    """
    Membuat URL TikTok berdasarkan username dan video ID.

    Returns:
        str — URL TikTok lengkap
    """
    return TIKTOK_URL_TEMPLATE.format(username=username, video_id=video_id)


def generate_links(df: pd.DataFrame, progress_bar=None) -> pd.DataFrame:
    """
    Fungsi utama: memproses seluruh DataFrame dan menghasilkan
    tabel output berisi link TikTok.

    Args:
        df           : DataFrame yang sudah bersih
        progress_bar : Streamlit progress bar object (opsional)

    Returns:
        pd.DataFrame dengan kolom OUTPUT_COLUMNS
    """
    results = []
    total   = len(df)

    # Set untuk deteksi duplikat (username + video_id)
    seen_pairs: set[tuple] = set()

    for idx, row in df.iterrows():
        # Update progress bar jika ada
        if progress_bar is not None:
            progress_bar.progress((idx + 1) / total)

        username  = row["Creator name"]
        video_id  = row["Video ID"]
        post_time = row["Post time"]

        # Validasi data
        is_valid, reason = validate_row(username, video_id)
        if not is_valid:
            results.append({
                "Username"   : username or "—",
                "Video ID"   : video_id or "—",
                "Video Link" : "—",
                "Upload Date": post_time or "—",
                "Status"     : f"❌ Invalid: {reason}",
            })
            continue

        # Cek duplikat
        pair = (username.lower(), video_id)
        if pair in seen_pairs:
            results.append({
                "Username"   : username,
                "Video ID"   : video_id,
                "Video Link" : build_tiktok_url(username, video_id),
                "Upload Date": post_time,
                "Status"     : "⚠️ Duplikat",
            })
            continue
        seen_pairs.add(pair)

        # Baris valid & unik
        results.append({
            "Username"   : username,
            "Video ID"   : video_id,
            "Video Link" : build_tiktok_url(username, video_id),
            "Upload Date": post_time,
            "Status"     : "✅ Valid",
        })

    return pd.DataFrame(results, columns=OUTPUT_COLUMNS)


# ═══════════════════════════════════════════════════════════════
# MODUL 5 — EXPORT
# Mengonversi DataFrame ke format download
# ═══════════════════════════════════════════════════════════════

def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Konversi DataFrame ke bytes CSV (delimiter koma, UTF-8 BOM)."""
    return df.to_csv(index=False, sep=",").encode("utf-8-sig")


def to_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Konversi DataFrame ke bytes XLSX."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="TikTok Links")
    return buffer.getvalue()


# ═══════════════════════════════════════════════════════════════
# MODUL 6 — UI HELPERS
# Komponen UI yang digunakan berulang
# ═══════════════════════════════════════════════════════════════

def render_header():
    """Menampilkan header utama dashboard."""
    st.markdown(
        """
        <div style="text-align:center; padding: 2rem 0 1.5rem;">
            <h1 style="
                font-family: 'Space Mono', monospace;
                font-size: 2.4rem;
                font-weight: 700;
                background: linear-gradient(135deg, #FE2C55, #25F4EE);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin: 0;
                line-height: 1.2;
            ">🎵 TikTok Link Generator</h1>
            <p style="color: rgba(255,255,255,0.45); font-size: 0.9rem; margin-top: 0.5rem; letter-spacing: 1px;">
                PROSES · VALIDASI · EXPORT DATA VIDEO TIKTOK
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metrics(df_result: pd.DataFrame):
    """Menampilkan metrik ringkasan setelah pemrosesan."""
    total    = len(df_result)
    valid    = (df_result["Status"] == "✅ Valid").sum()
    invalid  = df_result["Status"].str.startswith("❌").sum()
    duplikat = df_result["Status"].str.startswith("⚠️").sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📦 Total Data",   total)
    col2.metric("✅ Valid",        valid)
    col3.metric("❌ Invalid",      invalid)
    col4.metric("⚠️ Duplikat",    duplikat)


def render_filter(df_result: pd.DataFrame) -> pd.DataFrame:
    """
    Menampilkan filter pencarian dan status,
    mengembalikan DataFrame yang sudah difilter.
    """
    st.markdown('<div class="section-title">🔍 Filter & Pencarian</div>', unsafe_allow_html=True)

    col_search, col_status = st.columns([3, 1])

    with col_search:
        search_query = st.text_input(
            "Cari username atau Video ID…",
            placeholder="Ketik username atau Video ID…",
            label_visibility="collapsed",
        )

    with col_status:
        status_filter = st.selectbox(
            "Filter status",
            options=["Semua", "✅ Valid", "❌ Invalid", "⚠️ Duplikat"],
            label_visibility="collapsed",
        )

    filtered = df_result.copy()

    # Filter berdasarkan status
    if status_filter != "Semua":
        filtered = filtered[filtered["Status"].str.startswith(status_filter[:2])]

    # Filter berdasarkan pencarian
    if search_query:
        mask = (
            filtered["Username"].str.contains(search_query, case=False, na=False)
            | filtered["Video ID"].str.contains(search_query, case=False, na=False)
        )
        filtered = filtered[mask]

    st.caption(f"Menampilkan **{len(filtered)}** dari **{len(df_result)}** data")
    return filtered


def render_download_buttons(df_result: pd.DataFrame):
    """Menampilkan tombol download CSV dan XLSX."""
    st.markdown('<div class="section-title">⬇️ Export Hasil</div>', unsafe_allow_html=True)

    # Hanya export baris valid (tanpa duplikat & invalid)
    df_export = df_result[df_result["Status"] == "✅ Valid"].drop(columns=["Status"])

    col1, col2, _ = st.columns([1, 1, 3])

    with col1:
        st.download_button(
            label="📄 Download CSV",
            data=to_csv_bytes(df_export),
            file_name="tiktok_links.csv",
            mime="text/csv",
        )

    with col2:
        st.download_button(
            label="📊 Download XLSX",
            data=to_xlsx_bytes(df_export),
            file_name="tiktok_links.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    st.caption(
        f"File export hanya berisi **{len(df_export)} baris valid** "
        "(duplikat & invalid dikecualikan)."
    )


# ═══════════════════════════════════════════════════════════════
# SIDEBAR — Panduan penggunaan
# ═══════════════════════════════════════════════════════════════

def render_sidebar():
    """Menampilkan panduan di sidebar."""
    with st.sidebar:
        st.markdown("## 📖 Panduan")
        st.markdown(
            """
            **Format file yang didukung:**
            - `.csv` dengan delimiter `;`
            - `.xlsx` / `.xls`

            **Kolom wajib:**
            - `Creator name` — username TikTok
            - `Video ID` — ID video
            - `Post time` — tanggal upload

            **Status data:**
            - ✅ **Valid** — link berhasil dibuat
            - ❌ **Invalid** — kolom penting kosong
            - ⚠️ **Duplikat** — kombinasi username+videoID sudah ada

            **Export:**
            File export hanya berisi baris ✅ Valid.
            """
        )

        st.markdown("---")
        st.markdown("### 🎯 Format URL Output")
        st.code(
            "https://www.tiktok.com/@USERNAME/video/VIDEO_ID",
            language="text",
        )

        st.markdown("---")
        st.caption("TikTok Link Generator v1.0.0")


# ═══════════════════════════════════════════════════════════════
# SESSION STATE — Menyimpan state antar interaksi
# ═══════════════════════════════════════════════════════════════

def init_session_state():
    """Inisialisasi session state Streamlit."""
    if "df_result" not in st.session_state:
        st.session_state["df_result"] = None
    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = None


# ═══════════════════════════════════════════════════════════════
# MAIN — Entry point dashboard
# ═══════════════════════════════════════════════════════════════

def main():
    init_session_state()
    render_sidebar()
    render_header()

    st.markdown("---")

    # ── STEP 1: Upload File ──────────────────────────────────────
    st.markdown('<div class="section-title">📂 Upload File Data</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        label="Pilih file CSV atau XLSX",
        type=["csv", "xlsx", "xls"],
        label_visibility="collapsed",
        help="File CSV harus menggunakan delimiter titik koma (;)",
    )

    if uploaded_file:
        try:
            df_raw = read_uploaded_file(uploaded_file)
            st.session_state["df_raw"] = df_raw

            # ── STEP 2: Preview Data ─────────────────────────────
            st.markdown("---")
            st.markdown('<div class="section-title">👁️ Preview Data Mentah</div>', unsafe_allow_html=True)
            st.caption(
                f"**{uploaded_file.name}** — {len(df_raw):,} baris · {len(df_raw.columns)} kolom"
            )
            st.dataframe(df_raw.head(20), use_container_width=True, height=260)

            # Validasi kolom
            missing_cols = validate_columns(df_raw)
            if missing_cols:
                st.error(
                    f"⛔ Kolom berikut tidak ditemukan di file: **{', '.join(missing_cols)}**\n\n"
                    "Pastikan header file sesuai dengan format yang ditentukan."
                )
                st.stop()
            else:
                st.success("✅ Semua kolom wajib ditemukan. File siap diproses.")

            # ── STEP 3: Generate ─────────────────────────────────
            st.markdown("---")
            if st.button("🚀 Generate TikTok Links", use_container_width=True):

                with st.spinner("Memproses data…"):
                    # Clean data
                    df_clean = clean_dataframe(df_raw)

                    # Progress bar
                    progress_bar = st.progress(0)
                    status_text  = st.empty()
                    status_text.caption("⏳ Sedang memproses baris data…")

                    # Generate
                    df_result = generate_links(df_clean, progress_bar=progress_bar)

                    # Selesai
                    progress_bar.progress(1.0)
                    time.sleep(0.3)
                    progress_bar.empty()
                    status_text.empty()

                st.session_state["df_result"] = df_result
                st.success(f"🎉 Selesai! **{len(df_result):,}** baris berhasil diproses.")

        except ValueError as e:
            st.error(f"⛔ {e}")
        except Exception as e:
            st.error(f"⛔ Gagal membaca file: {e}")

    # ── STEP 4: Tampilkan Hasil ──────────────────────────────────
    if st.session_state["df_result"] is not None:
        df_result = st.session_state["df_result"]

        st.markdown("---")
        st.markdown('<div class="section-title">📊 Ringkasan Hasil</div>', unsafe_allow_html=True)
        render_metrics(df_result)

        st.markdown("---")
        df_filtered = render_filter(df_result)

        # Tampilkan tabel hasil dengan highlight kolom link
        st.dataframe(
            df_filtered,
            use_container_width=True,
            height=400,
            column_config={
                "Video Link": st.column_config.LinkColumn(
                    "Video Link",
                ),
                "Status": st.column_config.TextColumn("Status", width="small"),
            },
        )

        # ── STEP 5: Download ─────────────────────────────────────
        st.markdown("---")
        render_download_buttons(df_result)

    elif not uploaded_file:
        # Placeholder saat belum ada file
        st.markdown(
            """
            <div style="
                text-align: center;
                padding: 4rem 2rem;
                color: rgba(255,255,255,0.2);
                font-family: 'Space Mono', monospace;
                font-size: 0.85rem;
                letter-spacing: 1px;
            ">
                ↑ UPLOAD FILE CSV ATAU XLSX UNTUK MEMULAI
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────
if __name__ == "__main__":
    main()