import os
import duckdb
import time

# Konfigurasi koneksi CockroachDB (OLTP Source)
CRDB_URI = os.getenv("CRDB_URI", "postgresql://root@localhost:26257/app_db?sslmode=disable")

# File DuckDB untuk Staging (Bebek 1) & Data Warehouse (Bebek 2)
STAGING_DB = "staging.duckdb"
DW_DB = "dw.duckdb"

# Set True jika ingin menyuntikkan beberapa data kotor di Staging
# untuk menguji cabang "Data prob" pada diagram
SIMULATE_DIRTY_DATA = True


def run_etl_pipeline():
    total_start = time.time()

    # =========================================================================
    # TAHAP 1: OLTP (CockroachDB) -> TRANSFORM 1 -> STAGING / DATA LAKE
    # =========================================================================
    print("=== [1/3] Extract & Transform 1: CockroachDB -> Staging (DuckDB) ===")
    t1 = time.time()

    con = duckdb.connect(STAGING_DB)
    con.execute("INSTALL postgres;")
    con.execute("LOAD postgres;")

    # Hubungkan ke CockroachDB dalam mode READ_ONLY
    con.execute(f"ATTACH '{CRDB_URI}' AS crdb (TYPE POSTGRES, READ_ONLY);")

    # Transform 1: Tarik 10 juta data, rapikan format teks, dan catat waktu ingest
    con.execute("""
        CREATE OR REPLACE TABLE stg_tickets AS
        SELECT
            id::VARCHAR AS ticket_id,
            user_id,
            UPPER(TRIM(event_code)) AS event_code,
            UPPER(TRIM(status)) AS status,
            price::DECIMAL(12, 2) AS price,
            created_at,
            CURRENT_TIMESTAMP AS ingested_at
        FROM crdb.public.tickets;
    """)

    # Lepas koneksi CockroachDB setelah selesai ditarik
    con.execute("DETACH crdb;")

    # Opsional: Simulasi data bermasalah di Staging untuk uji cabang "Data prob"
    if SIMULATE_DIRTY_DATA:
        con.execute("""
            INSERT INTO stg_tickets VALUES
            ('err-001', 101, 'EVT-0001', 'PAID', -50000.00, NOW(), CURRENT_TIMESTAMP),
            ('err-002', -5, 'EVT-0002', 'UNKNOWN_STATUS', 120000.00, NOW(), CURRENT_TIMESTAMP),
            ('err-003', 202, '', 'CANCELLED', 0.00, NULL, CURRENT_TIMESTAMP);
        """)

    stg_count = con.execute("SELECT COUNT(*) FROM stg_tickets;").fetchone()[0]
    print(f"-> Berhasil memuat {stg_count:,} baris ke {STAGING_DB} ({time.time() - t1:.2f} detik)\n")

    # =========================================================================
    # TAHAP 2: STAGING -> TRANSFORM 2 -> DATA PROB & DW (STAR SCHEMA)
    # =========================================================================
    print("=== [2/3] Transform 2: Pemisahan Data Prob & Pembentukan Star Schema ===")
    t2 = time.time()

    # Attach database Data Warehouse (Bebek ke-2)
    con.execute(f"ATTACH '{DW_DB}' AS dw;")

    # A. CABANG BAWAH: Karantina Data Bermasalah (Data prob)
    con.execute("""
        CREATE OR REPLACE TABLE dw.data_prob AS
        SELECT
            ticket_id,
            user_id,
            event_code,
            status,
            price,
            created_at,
            ingested_at,
            CASE
                WHEN price IS NULL OR price <= 0 THEN 'INVALID_PRICE'
                WHEN user_id IS NULL OR user_id <= 0 THEN 'INVALID_USER_ID'
                WHEN status NOT IN ('PAID', 'PENDING', 'CANCELLED', 'USED') THEN 'INVALID_STATUS'
                WHEN event_code IS NULL OR event_code = '' THEN 'MISSING_EVENT_CODE'
                WHEN created_at IS NULL THEN 'NULL_TIMESTAMP'
                ELSE 'OTHER_ANOMALY'
            END AS error_reason
        FROM stg_tickets
        WHERE price IS NULL OR price <= 0
           OR user_id IS NULL OR user_id <= 0
           OR status NOT IN ('PAID', 'PENDING', 'CANCELLED', 'USED')
           OR event_code IS NULL OR event_code = ''
           OR created_at IS NULL;
    """)

    # Simpan data bersih sementara di view untuk membangun Star Schema
    con.execute("""
        CREATE OR REPLACE TEMP VIEW clean_tickets AS
        SELECT *
        FROM stg_tickets
        WHERE price > 0
          AND user_id > 0
          AND status IN ('PAID', 'PENDING', 'CANCELLED', 'USED')
          AND event_code IS NOT NULL AND event_code <> ''
          AND created_at IS NOT NULL;
    """)

    # B. CABANG UTAMA (DW -> STAR SCHEMA)
    # 1. Dimension Table: dim_date
    print("-> Membangun dim_date...")
    con.execute("""
        CREATE OR REPLACE TABLE dw.dim_date AS
        SELECT DISTINCT
            strftime(created_at, '%Y%m%d')::INT AS date_key,
            CAST(created_at AS DATE) AS full_date,
            EXTRACT(YEAR FROM created_at)::INT AS year,
            EXTRACT(QUARTER FROM created_at)::INT AS quarter,
            EXTRACT(MONTH FROM created_at)::INT AS month,
            monthname(created_at) AS month_name,
            EXTRACT(DAY FROM created_at)::INT AS day,
            dayname(created_at) AS day_name,
            CASE WHEN dayofweek(created_at) IN (0, 6) THEN TRUE ELSE FALSE END AS is_weekend
        FROM clean_tickets;
    """)

    # 2. Dimension Table: dim_event
    print("-> Membangun dim_event...")
    con.execute("""
        CREATE OR REPLACE TABLE dw.dim_event AS
        SELECT
            DENSE_RANK() OVER (ORDER BY event_code)::INT AS event_key,
            event_code,
            CASE
                WHEN TRY_CAST(SPLIT_PART(event_code, '-', 2) AS INT) <= 150 THEN 'Concert & Music'
                WHEN TRY_CAST(SPLIT_PART(event_code, '-', 2) AS INT) <= 350 THEN 'Tech & Seminar'
                ELSE 'Sports & Festival'
            END AS event_category
        FROM (SELECT DISTINCT event_code FROM clean_tickets);
    """)

    # 3. Dimension Table: dim_user
    print("-> Membangun dim_user...")
    con.execute("""
        CREATE OR REPLACE TABLE dw.dim_user AS
        SELECT
            user_id AS user_key,
            user_id,
            CASE
                WHEN user_id <= 5000 THEN 'VIP Member'
                WHEN user_id <= 25000 THEN 'Regular Member'
                ELSE 'Standard User'
            END AS user_tier
        FROM (SELECT DISTINCT user_id FROM clean_tickets);
    """)

    # 4. Dimension Table: dim_status
    print("-> Membangun dim_status...")
    con.execute("""
        CREATE OR REPLACE TABLE dw.dim_status AS
        SELECT
            DENSE_RANK() OVER (ORDER BY status)::INT AS status_key,
            status AS status_code,
            CASE WHEN status IN ('PAID', 'USED') THEN TRUE ELSE FALSE END AS is_valid_revenue
        FROM (SELECT DISTINCT status FROM clean_tickets);
    """)

    # 5. Fact Table: fact_tickets (Pusat Star Schema)
    print("-> Membangun fact_tickets (10 juta baris)...")
    con.execute("""
        CREATE OR REPLACE TABLE dw.fact_tickets AS
        SELECT
            c.ticket_id,
            strftime(c.created_at, '%Y%m%d')::INT AS date_key,
            e.event_key,
            c.user_id AS user_key,
            s.status_key,
            c.price AS ticket_price,
            c.created_at AS transaction_timestamp
        FROM clean_tickets c
        JOIN dw.dim_event e ON c.event_code = e.event_code
        JOIN dw.dim_status s ON c.status = s.status_code;
    """)

    prob_count = con.execute("SELECT COUNT(*) FROM dw.data_prob;").fetchone()[0]
    fact_count = con.execute("SELECT COUNT(*) FROM dw.fact_tickets;").fetchone()[0]
    print(f"-> Selesai Transform 2 ({time.time() - t2:.2f} detik)")
    print(f"   - Total masuk Fact Table (Star Schema) : {fact_count:,} baris")
    print(f"   - Total masuk Data Problem (Karantina)  : {prob_count:,} baris\n")

    # =========================================================================
    # TAHAP 3: VERIFIKASI QUERY ANALITIK (SIAP VISUALISASI / GRAFIK)
    # =========================================================================
    print("=== [3/3] Contoh Query Analitik dari Star Schema (dw.duckdb) ===")
    result = con.execute("""
        SELECT
            d.year,
            e.event_category,
            COUNT(f.ticket_id) AS total_tickets,
            SUM(f.ticket_price) AS total_revenue
        FROM dw.fact_tickets f
        JOIN dw.dim_date d ON f.date_key = d.date_key
        JOIN dw.dim_event e ON f.event_key = e.event_key
        JOIN dw.dim_status s ON f.status_key = s.status_key
        WHERE s.is_valid_revenue = TRUE
        GROUP BY d.year, e.event_category
        ORDER BY d.year DESC, total_revenue DESC
        LIMIT 6;
    """).fetchall()

    for row in result:
        print(f"Tahun {row[0]} | {row[1]:<18} | Tiket: {row[2]:>9,} | Revenue: Rp {row[3]:>18,.2f}")

    con.close()
    print(f"\nSeluruh pipeline selesai dalam {time.time() - total_start:.2f} detik!")


if __name__ == "__main__":
    run_etl_pipeline()