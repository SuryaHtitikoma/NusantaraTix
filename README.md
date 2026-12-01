<p align="center"><a href="https://laravel.com" target="_blank"><img src="https://raw.githubusercontent.com/laravel/art/master/logo-lockup/5%20SVG/2%20CMYK/1%20Full%20Color/laravel-logolockup-cmyk-red.svg" width="400" alt="Laravel Logo"></a></p>

<p align="center">
<a href="https://github.com/laravel/framework/actions"><img src="https://github.com/laravel/framework/workflows/tests/badge.svg" alt="Build Status"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/dt/laravel/framework" alt="Total Downloads"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/v/laravel/framework" alt="Latest Stable Version"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/l/laravel/framework" alt="License"></a>
</p>

## About Laravel

Laravel is a web application framework with expressive, elegant syntax. We believe development must be an enjoyable and creative experience to be truly fulfilling. Laravel takes the pain out of development by easing common tasks used in many web projects, such as:

- [Simple, fast routing engine](https://laravel.com/docs/routing).
- [Powerful dependency injection container](https://laravel.com/docs/container).
- Multiple back-ends for [session](https://laravel.com/docs/session) and [cache](https://laravel.com/docs/cache) storage.
- Expressive, intuitive [database ORM](https://laravel.com/docs/eloquent).
- Database agnostic [schema migrations](https://laravel.com/docs/migrations).
- [Robust background job processing](https://laravel.com/docs/queues).
- [Real-time event broadcasting](https://laravel.com/docs/broadcasting).

Laravel is accessible, powerful, and provides tools required for large, robust applications.

## Learning Laravel

Laravel has the most extensive and thorough [documentation](https://laravel.com/docs) and video tutorial library of all modern web application frameworks, making it a breeze to get started with the framework. You can also check out [Laravel Learn](https://laravel.com/learn), where you will be guided through building a modern Laravel application.

If you don't feel like reading, [Laracasts](https://laracasts.com) can help. Laracasts contains thousands of video tutorials on a range of topics including Laravel, modern PHP, unit testing, and JavaScript. Boost your skills by digging into our comprehensive video library.

## Laravel Sponsors

We would like to extend our thanks to the following sponsors for funding Laravel development. If you are interested in becoming a sponsor, please visit the [Laravel Partners program](https://partners.laravel.com).

### Premium Partners

- **[Vehikl](https://vehikl.com)**
- **[Tighten Co.](https://tighten.co)**
- **[Kirschbaum Development Group](https://kirschbaumdevelopment.com)**
- **[64 Robots](https://64robots.com)**
- **[Curotec](https://www.curotec.com/services/technologies/laravel)**
- **[DevSquad](https://devsquad.com/hire-laravel-developers)**
- **[Redberry](https://redberry.international/laravel-development)**
- **[Active Logic](https://activelogic.com)**

## Contributing

Thank you for considering contributing to the Laravel framework! The contribution guide can be found in the [Laravel documentation](https://laravel.com/docs/contributions).

## Code of Conduct

In order to ensure that the Laravel community is welcoming to all, please review and abide by the [Code of Conduct](https://laravel.com/docs/contributions#code-of-conduct).

## Security Vulnerabilities

If you discover a security vulnerability within Laravel, please send an e-mail to Taylor Otwell via [taylor@laravel.com](mailto:taylor@laravel.com). All security vulnerabilities will be promptly addressed.

## License

The Laravel framework is open-sourced software licensed under the [MIT license](https://opensource.org/licenses/MIT).

## Cara run CockroachDB

## untuk run tanpa --insecure

Untuk menjalankan perintah PowerShell pada gambar tanpa `--insecure`, flag tersebut diganti dengan `--certs-dir=certs` menggunakan sertifikat TLS yang ditandatangani oleh satu **Certificate Authority (CA)** yang sama untuk seluruh laptop anggota klaster.

### 1. Buat Root CA & Client Cert (Cukup di 1 Laptop Koordinator, misal `10.10.3.164`)

Buka PowerShell di folder `cockroach.exe` pada satu laptop koordinator, lalu buat sertifikat induk (`ca.crt` & `ca.key`) beserta sertifikat klien untuk `root`:

```powershell
# 1. Buat folder penyimpanan sertifikat publik dan kunci privat CA
mkdir certs, my-safe-directory

# 2. Generate Root CA (hanya dilakukan sekali di 1 laptop!)
.\cockroach.exe cert create-ca `
--certs-dir=certs `
--ca-key=my-safe-directory\ca.key

# 3. Generate sertifikat client untuk user root (dipakai saat init & masuk SQL shell)
.\cockroach.exe cert create-client root `
--certs-dir=certs `
--ca-key=my-safe-directory\ca.key

```

---

### 2. Buat Sertifikat Node (`node.crt` & `node.key`) untuk Tiap IP Laptop

Setiap node pada klaster (`10.10.3.164`, `10.10.3.7`, `10.10.2.197`, `10.10.2.239`, `10.10.3.134`, `10.10.3.161`) wajib memiliki `node.crt` yang mencantumkan IP masing-masing dan ditandatangani oleh `ca.key` yang sama dari Tahap 1.

**A. Untuk Laptop Koordinator (`10.10.3.164`):**

```powershell
del certs\node.crt, certs\node.key       --(klo sebelumnya udah ada)

.\cockroach.exe cert create-node `
<IP_LAPTOP_KAMU> `
localhost `
127.0.0.1 `
--certs-dir=certs `
--ca-key=my-safe-directory\ca.key

```

**B. Untuk Laptop Anggota Lain (Contoh Laptop ke-2 dengan IP `10.10.3.7`):**
Buat folder sementara di laptop koordinator untuk men-generate sertifikat milik anggota, lalu kirim isinya ke laptop yang bersangkutan:

```powershell
mkdir certs_node2
copy certs\ca.crt certs_node2\

.\cockroach.exe cert create-node `
10.10.3.7 `
localhost `
127.0.0.1 `
--certs-dir=certs_node2 `
--ca-key=my-safe-directory\ca.key

```

- **Distribusi file ke anggota:** Kirim 3 file dari `certs_node2` (`ca.crt`, `node.crt`, dan `node.key`) ke dalam folder `certs` di laptop `10.10.3.7`. **Jangan** membagikan `ca.key`.
- Ulangi langkah **B** untuk keempat IP anggota lainnya (`10.10.2.197`, `10.10.2.239`, `10.10.3.134`, `10.10.3.161`).

---

### 3. Jalankan Node Tanpa `--insecure` (Pengganti Perintah di Gambar)

Pastikan folder `--store` lama yang pernah dipakai mode `--insecure` (`nodeKevin_NEW`) **dihapus terlebih dahulu atau diganti nama foldernya**, karena CockroachDB menolak menyalakan _store_ bekas _insecure_ ke mode _secure_.

Jalankan perintah berikut di `10.10.3.164` (dan sesuaikan `--listen-addr`, `--http-addr`, serta `--store` di laptop anggota lainnya):

```powershell
.\cockroach.exe start `
--certs-dir=certs `
--store=nodeSurya `
--listen-addr=10.10.3.164:26257 `
--http-addr=10.10.3.164:8080 `
--join="10.10.3.164:26257,10.10.3.7:26257,10.10.2.197:26257,10.10.2.239:26257,10.10.3.134:26257,10.10.3.161:26257" `
--max-offset=2s

```

---

### 4. Inisialisasi Klaster & Buat Akun Login Web Console

Setelah semua node berjalan dan saling menunggu koneksi _join_:

1. **Inisialisasi klaster** (jalankan 1 kali saja dari laptop `10.10.3.164`):

```powershell
.\cockroach.exe init `
--certs-dir=certs `
--host=10.10.3.164:26257

```

2. **Buka SQL Shell dalam mode secure:**

```powershell
.\cockroach.exe sql `
--certs-dir=certs `
--host=10.10.3.164:26257

```

3. **Buat user ber-password untuk login DB Console & RBAC:**
   Dalam mode tanpa `--insecure`, CockroachDB DB Console wajib diakses memakai **HTTPS** (`[https://10.10.3.164:8080](https://10.10.3.164:8080)`) dan meminta login user yang memiliki password:

```sql
CREATE USER admin_tiket WITH PASSWORD 'PasswordKuat123!';
GRANT admin TO admin_tiket;

```

### Connect the Laravel application to CockroachDB

The cluster commands above start CockroachDB; Laravel must also be configured to use its PostgreSQL-compatible SQL endpoint. Copy `.env.example` to `.env`, then set:

```dotenv
DB_CONNECTION=pgsql
DB_HOST=10.10.3.164
DB_PORT=26257
DB_DATABASE=db_ticketing_lama_coba
DB_USERNAME=<application-user>
DB_PASSWORD=<application-user-password>
DB_SSLMODE=verify-full
DB_SSLROOTCERT=C:/path/to/certs/ca.crt
```

Use the address that appears in the CockroachDB node certificate. If your cluster requires client-certificate authentication, also set `DB_SSLCERT` and `DB_SSLKEY` to the application user's client certificate and private key. Keep passwords and private keys out of source control. Do not use the example `admin_tiket` account for the application; create an application-specific SQL user with only the permissions it needs.

The PostgreSQL config accepts the SSL settings above, while the existing MySQL connection remains available by setting `DB_CONNECTION=koneksi`. The app's `insertGetId` calls specify their actual key columns so inserts can work with PostgreSQL-style `RETURNING`.

**The database schema still needs preparation:** `database_baru.sql` is a MySQL dump and cannot be imported directly into CockroachDB. No CockroachDB-compatible schema/data export is currently included in this repository, so generate and validate one before starting the application. Do not run the default Laravel migrations against that imported schema; they create a different `users` table.
