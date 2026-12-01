Untuk men-generate **10 juta baris data** di CockroachDB secara cepat tanpa membuat cluster kehabisan RAM (_Out of Memory_) atau terkena limit ukuran transaksi Raft, hindari menjalankan `generate_series(1, 10000000)` dalam satu transaksi tunggal.

Gunakan pendekatan **SQL-side `generate_series` yang dipecah per batch (100.000 baris/transaksi)** agar proses pembuatan data acak terjadi langsung di dalam engine CockroachDB tanpa membebani jaringan.

### 1. Buat Database & Tabel (Tanpa Secondary Index Dulu)

Gunakan `UUID` (`gen_random_uuid()`) sebagai Primary Key agar distribusi penulisan (_write_) menyebar merata ke semua node dan tidak menumpuk di satu _range_ (_hotspot_). **Buat secondary index setelah data selesai di-generate** agar proses insert jauh lebih cepat.

```sql
CREATE DATABASE IF NOT EXISTS app_db;
USE app_db;

CREATE TABLE IF NOT EXISTS tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id INT NOT NULL,
    event_code STRING(20) NOT NULL,
    status STRING(15) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

```

---

### 2. Script Python Batch Seeder (100 Batch × 100.000 Baris)

Pastikan library driver sudah terpasang (`pip install psycopg2-binary`). Script ini mengeksekusi 100 kali transaksi masing-masing 100.000 baris dengan sebaran waktu acak selama 5 tahun terakhir (`1825 days`).

```python
import psycopg2
import time

# Sesuaikan user, host, port, dan sslmode dengan konfigurasi cluster lokalmu
CONN_STR = "postgresql://root@localhost:26257/app_db?sslmode=disable"

TOTAL_ROWS = 10_000_000
BATCH_SIZE = 100_000
BATCHES = TOTAL_ROWS // BATCH_SIZE

INSERT_QUERY = """
INSERT INTO tickets (user_id, event_code, status, price, created_at)
SELECT
    (random() * 50000 + 1)::INT,
    'EVT-' || lpad((random() * 500 + 1)::INT::STRING, 4, '0'),
    (ARRAY['PAID', 'PENDING', 'CANCELLED', 'USED'])[floor(random() * 4 + 1)::INT],
    round((random() * 450000 + 50000)::NUMERIC, 2),
    now() - (random() * interval '1825 days')
FROM generate_series(1, %s);
"""

def seed_data():
    conn = psycopg2.connect(CONN_STR)
    conn.autocommit = True
    cur = conn.cursor()

    start_time = time.time()
    for i in range(1, BATCHES + 1):
        batch_start = time.time()
        cur.execute(INSERT_QUERY, (BATCH_SIZE,))
        elapsed_batch = time.time() - batch_start
        print(f"[{i}/{BATCHES}] Inserted {i * BATCH_SIZE:,} rows ({elapsed_batch:.2f}s)")

    total_time = time.time() - start_time
    print(f"\nSelesai! 10.000.000 data berhasil di-generate dalam {total_time:.2f} detik.")
    cur.close()
    conn.close()

if __name__ == "__main__":
    seed_data()

```

---

### 3. Alternatif Tanpa Python (Langsung via PowerShell CLI)

Jika ingin langsung mengeksekusi melalui `cockroach sql` dari terminal Windows tanpa membuat file Python:

```powershell
1..100 | ForEach-Object {
    Write-Host "Menjalankan Batch $_ / 100..."
    cockroach sql --insecure --host=localhost:26257 -d app_db -e "INSERT INTO tickets (user_id, event_code, status, price, created_at) SELECT (random()*50000+1)::INT, 'EVT-' || lpad((random()*500+1)::INT::STRING, 4, '0'), (ARRAY['PAID','PENDING','CANCELLED','USED'])[floor(random()*4+1)::INT], round((random()*450000+50000)::NUMERIC, 2), now() - (random() * interval '1825 days') FROM generate_series(1, 100000);"
}

```

---

### 4. Tambahkan Index & Update Statistik Setelah Seeding

Setelah 10 juta baris masuk, buat _secondary index_ secara _bulk_ dan jalankan `ANALYZE` agar _query optimizer_ CockroachDB mengenali distribusi data terbaru:

```sql
USE app_db;

CREATE INDEX idx_created_at ON tickets (created_at);
CREATE INDEX idx_user_status ON tickets (user_id, status);

ANALYZE tickets;

-- Verifikasi jumlah total baris
SELECT count(*) FROM tickets;

```

**Catatan Performa:**

- Jika RAM laptop terasa penuh saat eksekusi, turunkan `BATCH_SIZE` menjadi `50_000` dengan `BATCHES = 200`.
- Jika cluster menggunakan mode _secure_ (dengan sertifikat), ubah `sslmode=disable` pada `CONN_STR` menjadi `sslmode=verify-full&sslrootcert=certs/ca.crt&sslcert=certs/client.root.crt&sslkey=certs/client.root.key`.
