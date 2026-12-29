Setelah `pipeline_etl_dw.py` selesai dijalankan dan menghasilkan file **`staging.duckdb`** serta **`dw.duckdb`**, alur kerja berikutnya adalah menghubungkan database Star Schema tersebut ke **`duckdb.exe`** (yang sudah ada di folder Downloads kamu) dan ke **tahap akhir pada gambar papan tulis** (ikon grafik/visualisasi di paling kanan).

Berikut urutan lengkap untuk menyambungkan seluruh prosesnya dari awal sampai menjadi grafik:

---

### 1. Satukan File di Satu Folder Kerja

Agar rapi dan mudah dipanggil dari terminal, kumpulkan file dalam satu folder proyek (misalnya `D:\project_dw`):

1. Salin file **`duckdb.exe`** dari `Downloads\Compressed\duckdb_cli-windows-amd64` ke folder `D:\project_dw`.
2. Simpan **`pipeline_etl_dw.py`** di folder yang sama.
3. Pastikan CockroachDB menyala, lalu jalankan pipeline ETL:

```powershell
python pipeline_etl_dw.py

```

Setelah selesai, di dalam folder `D:\project_dw` akan muncul dua file baru: **`staging.duckdb`** dan **`dw.duckdb`**.

---

### 2. Hubungkan `dw.duckdb` ke `duckdb.exe` (Inspeksi Star Schema & Data Prob)

Buka PowerShell di folder `D:\project_dw`, lalu hubungkan `duckdb.exe` langsung ke file hasil ETL:

- **Buka lewat Web UI di Browser (Paling Praktis):**

```powershell
.\duckdb.exe -ui dw.duckdb

```

Browser akan otomatis membuka `http://localhost:4213`. Di panel kiri, kamu bisa langsung melihat tabel `fact_tickets`, `dim_date`, `dim_event`, `dim_user`, `dim_status`, dan `data_prob`, lalu menjalankan query SQL dan membuat chart langsung di browser.

- **Atau Cek Cepat lewat Terminal CLI:**

```powershell
.\duckdb.exe dw.duckdb

```

Lalu jalankan:

```sql
SHOW TABLES;
SELECT error_reason, COUNT(*) FROM data_prob GROUP BY error_reason;
.exit

```

---

### 3. Hubungkan `dw.duckdb` ke Visualisasi Python (`visualisasi_dw.py`)

Untuk menyambungkan panah terakhir di diagram papan tulis (**DW Star Schema → Grafik**), buat file kedua bernama **`visualisasi_dw.py`** di folder yang sama. Script ini membaca `dw.duckdb` dalam mode `READ_ONLY` dan otomatis menghasilkan dashboard grafik dari 10 juta data tersebut.

Install library grafik terlebih dahulu:

```powershell
pip install matplotlib

```

Lalu jalankan script **`visualisasi_dw.py`** berikut:

```python
import duckdb
import matplotlib.pyplot as plt

DW_DB = "dw.duckdb"
OUTPUT_IMAGE = "dashboard_dw_tickets.png"


def generate_dashboard():
    # Hubungkan ke Data Warehouse dalam mode READ_ONLY agar aman
    con = duckdb.connect(DW_DB, read_only=True)

    print("Mengambil agregasi dari Star Schema (dw.duckdb)...")

    # Query 1: Tren Revenue Tahunan per Kategori Event
    df_trend = con.execute("""
        SELECT
            d.year,
            e.event_category,
            SUM(f.ticket_price) / 1e9 AS revenue_miliar
        FROM fact_tickets f
        JOIN dim_date d ON f.date_key = d.date_key
        JOIN dim_event e ON f.event_key = e.event_key
        JOIN dim_status s ON f.status_key = s.status_key
        WHERE s.is_valid_revenue = TRUE
        GROUP BY d.year, e.event_category
        ORDER BY d.year ASC;
    """).df()

    # Query 2: Distribusi Status Tiket (10 Juta Baris)
    df_status = con.execute("""
        SELECT
            s.status_code,
            COUNT(f.ticket_id) AS total_transaksi
        FROM fact_tickets f
        JOIN dim_status s ON f.status_key = s.status_key
        GROUP BY s.status_code
        ORDER BY total_transaksi DESC;
    """).df()

    # Query 3: Total Revenue berdasarkan Tier User
    df_user = con.execute("""
        SELECT
            u.user_tier,
            SUM(f.ticket_price) / 1e9 AS revenue_miliar
        FROM fact_tickets f
        JOIN dim_user u ON f.user_key = u.user_key
        JOIN dim_status s ON f.status_key = s.status_key
        WHERE s.is_valid_revenue = TRUE
        GROUP BY u.user_tier
        ORDER BY revenue_miliar DESC;
    """).df()

    # Query 4: Ringkasan Data Bersih vs Data Bermasalah (data_prob)
    clean_count = con.execute("SELECT COUNT(*) FROM fact_tickets;").fetchone()[0]
    prob_count = con.execute("SELECT COUNT(*) FROM data_prob;").fetchone()[0]

    con.close()

    # =========================================================================
    # MEMBUAT GRAFIK DASHBOARD (2x2 GRID)
    # =========================================================================
    plt.style.use("dark_background")
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle(
        f"Data Warehouse Analytics (Star Schema) — Valid: {clean_count:,} | Data Prob: {prob_count:,}",
        fontsize=14,
        fontweight="bold",
        color="#D4AF37"
    )

    # Panel 1: Line Chart Tren Revenue per Kategori
    ax1 = axes[0, 0]
    for category, group in df_trend.groupby("event_category"):
        ax1.plot(group["year"].astype(str), group["revenue_miliar"], marker="o", linewidth=2, label=category)
    ax1.set_title("Tren Revenue Valid per Tahun (Miliar Rp)")
    ax1.set_ylabel("Miliar Rp")
    ax1.grid(True, linestyle="--", alpha=0.3)
    ax1.legend()

    # Panel 2: Bar Chart Distribusi Status Tiket
    ax2 = axes[0, 1]
    bars = ax2.bar(df_status["status_code"], df_status["total_transaksi"] / 1e6, color="#1F79AE")
    ax2.set_title("Jumlah Transaksi per Status (Juta Baris)")
    ax2.set_ylabel("Juta Transaksi")
    ax2.grid(axis="y", linestyle="--", alpha=0.3)
    for bar in bars:
        yval = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, yval + 0.05, f"{yval:.2f}M", ha="center", fontsize=9)

    # Panel 3: Horizontal Bar Revenue per Tier User
    ax3 = axes[1, 0]
    ax3.barh(df_user["user_tier"], df_user["revenue_miliar"], color="#E67E22")
    ax3.set_title("Total Revenue Valid per User Tier (Miliar Rp)")
    ax3.set_xlabel("Miliar Rp")
    ax3.invert_yaxis()
    ax3.grid(axis="x", linestyle="--", alpha=0.3)

    # Panel 4: Pie Chart Proporsi Kualitas Data (Fact vs Data Prob)
    ax4 = axes[1, 1]
    ax4.pie(
        [clean_count, max(prob_count, 1)],
        labels=[f"Clean Fact ({clean_count:,})", f"Data Prob ({prob_count:,})"],
        autopct="%1.4f%%",
        colors=["#2ECC71", "#E74C3C"],
        startangle=140
    )
    ax4.set_title("Kualitas Data ETL (Clean vs Karantina)")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(OUTPUT_IMAGE, dpi=150)
    print(f"Grafik berhasil disimpan ke: {OUTPUT_IMAGE}")
    plt.show()


if __name__ == "__main__":
    generate_dashboard()

```

### Ringkasan Eksekusi Lengkap (Dari Awal sampai Akhir)

```powershell
# 1. Jalankan ETL (CockroachDB -> Staging DuckDB -> DW Star Schema + Data Prob)
python pipeline_etl_dw.py

# 2. Generate Grafik dari DW Star Schema
python visualisasi_dw.py

```

Jika kamu ingin visualisasinya berupa **web dashboard interaktif** (bisa filter tahun, kategori event, dan status secara real-time di browser pakai Streamlit) dibandingkan gambar PNG statis, beri tahu saja agar langsung dibuatkan versinya.
