import os
import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get(
    "TEKNO_DB_PATH",
    os.path.join(os.path.abspath(os.path.dirname(__file__)), "teknosepet.db"),
)

GIFT_VOUCHER_CODE = "TS-GIFT-75K-9941-X82B"
COMPLETION_CODE = os.environ.get("LAB_FLAG", "TS-SIPARIS-M4PRO-8842")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        DROP TABLE IF EXISTS reviews;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS users;

        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone_masked TEXT NOT NULL,
            address TEXT NOT NULL,
            initial_balance REAL NOT NULL
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            sku TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            brand TEXT NOT NULL,
            title TEXT NOT NULL,
            subtitle TEXT NOT NULL,
            price REAL NOT NULL,
            stock_label TEXT NOT NULL,
            rating REAL NOT NULL,
            review_count INTEGER NOT NULL,
            specs_summary TEXT NOT NULL,
            is_flagship INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            order_no TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_price REAL NOT NULL,
            status TEXT NOT NULL,
            fatura_ettn TEXT UNIQUE NOT NULL,
            buyer_title TEXT NOT NULL,
            buyer_tax_info TEXT NOT NULL,
            buyer_address TEXT NOT NULL,
            delivery_pin_note TEXT DEFAULT NULL,
            FOREIGN KEY (user_id) REFERENCES users (user_id),
            FOREIGN KEY (product_id) REFERENCES products (product_id)
        );

        CREATE TABLE reviews (
            review_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            order_id INTEGER NOT NULL,
            author_masked TEXT NOT NULL,
            rating INTEGER NOT NULL,
            review_date TEXT NOT NULL,
            comment TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products (product_id),
            FOREIGN KEY (order_id) REFERENCES orders (order_id)
        );
        """
    )

    users_seed = [
        (
            101,
            "satinalma@atlasholding.com.tr",
            generate_password_hash("Atlas#Corp!99812_Secure"),
            "Kerem Alkan (Atlas Holding A.Ş.)",
            "0532 *** ** 19",
            "Maslak Mah. Büyükdere Cad. No:245 Sarıyer / İstanbul",
            0.00,
        ),
        (
            102,
            "selin.koc@mail.com",
            generate_password_hash("Selin#99281_User"),
            "Selin Koç",
            "0544 *** ** 82",
            "Çankaya Mah. Atatürk Bulvarı No:118 Çankaya / Ankara",
            420.00,
        ),
        (
            104,
            "deniz.yilmaz@mail.com",
            generate_password_hash("Deniz2026!"),
            "Deniz Yılmaz",
            "0535 *** ** 64",
            "Selçuklu Mah. Yeni İstanbul Cad. No:74 Selçuklu / Konya",
            150.00,
        ),
    ]
    cur.executemany(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)",
        users_seed,
    )

    products_seed = [
        (
            1,
            "APL-MBP14-M4",
            "Dizüstü Bilgisayar",
            "Apple",
            "MacBook Pro 14 inç M4 Pro (24 GB RAM / 512 GB SSD)",
            "Uzay Siyahı · Apple Türkiye Garantili · Aynı Gün Kargo",
            74999.00,
            "Stokta (Son 2 Adet)",
            4.9,
            2,
            "12 Çekirdekli CPU, 16 Çekirdekli GPU, Liquid Retina XDR Ekran",
            1,
        ),
        (
            2,
            "SNY-XM5-BLK",
            "Ses & Kulaklık",
            "Sony",
            "WH-1000XM5 Kablosuz Gürültü Engelleyici Kulaklık",
            "Gece Siyahı · 30 Saat Pil Ömrü",
            13499.00,
            "Stokta",
            4.8,
            1,
            "Çift İşlemcili Aktif Gürültü Engelleme, Çoklu Cihaz Bağlantısı",
            0,
        ),
        (
            3,
            "TS-GIFT-75000",
            "Dijital Kod & Cüzdan",
            "TeknoSepet Kurumsal",
            "75.000 TL Kurumsal TeknoCüzdan Dijital Hediye Çeki",
            "Dijital Teslimat · PIN kodu e-Arşiv Fatura üzerinde anında iletilir",
            75000.00,
            "Anında Dijital Teslimat",
            5.0,
            2,
            "TeknoCüzdan bakiyesine tek seferde yüklenir, tüm ürünlerde geçerlidir",
            0,
        ),
        (
            4,
            "ANK-GAN-65W",
            "Şarj & Aksesuar",
            "Anker",
            "Nano II 65W GaN USB-C Hızlı Şarj Adaptörü",
            "Kompakt Tasarım · PPS ve PD 3.0 Destekli",
            890.00,
            "Stokta",
            4.7,
            1,
            "MacBook, iPad ve tüm Type-C cihazlarla tam uyumlu hızlı şarj",
            0,
        ),
    ]
    cur.executemany(
        "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        products_seed,
    )

    orders_seed = [
        (
            90385,
            "TS-2026-90385",
            101,
            3,
            "01.12.2026 14:22",
            75000.00,
            "Teslim Edildi (Dijital)",
            "d83f94a1-2e7c-4b88-8c15-9940a21e77b3",
            "Atlas Holding Yatırım A.Ş.",
            "Büyük Mükellefler V.D. — VKN: 0940518273",
            "Maslak Mah. Büyükdere Cad. No:245 Kat:14 Sarıyer / İstanbul",
            f"DİJİTAL TESLİMAT KODU (AKTİF / KULLANILMADI): {GIFT_VOUCHER_CODE}",
        ),
        (
            90399,
            "TS-2026-90399",
            102,
            1,
            "02.12.2026 11:05",
            74999.00,
            "Teslim Edildi",
            "7a12c8e0-51b4-4d29-b871-3049f1c6e820",
            "Selin Koç",
            "TCKN: 284*****912",
            "Çankaya Mah. Atatürk Bulvarı No:118 D:6 Çankaya / Ankara",
            "Kargo Takip: Yurtiçi Kargo #40918274102 — Teslim Alan: Kendisi",
        ),
        (
            90411,
            "TS-2026-90411",
            102,
            3,
            "28.11.2026 16:45",
            75000.00,
            "Teslim Edildi (Dijital)",
            "19c5e032-9a41-4c72-81e4-6620b8d14309",
            "Selin Koç",
            "TCKN: 284*****912",
            "Çankaya Mah. Atatürk Bulvarı No:118 D:6 Çankaya / Ankara",
            "DİJİTAL TESLİMAT KODU: TS-GIFT-75K-1048-USED (28.11.2026 tarihinde cüzdana yüklendi - KULLANILDI)",
        ),
        (
            90418,
            "TS-2026-90418",
            104,
            4,
            "03.12.2026 19:10",
            890.00,
            "Teslim Edildi",
            "4b91e820-6c14-4f3b-9a12-7108d5a3c411",
            "Deniz Yılmaz",
            "TCKN: 419*****308",
            "Selçuklu Mah. Yeni İstanbul Cad. No:74 D:9 Selçuklu / Konya",
            "Standart Bireysel Teslimat — 24 Ay Resmi Distribütör Garantili",
        ),
    ]
    cur.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        orders_seed,
    )

    reviews_seed = [
        (
            1,
            90399,
            "S*** K***",
            5,
            "03.12.2026",
            "M4 Pro işlemci derleme sürelerinde inanılmaz fark yarattı. Paketleme çok özenliydi, tek günde elime ulaştı.",
        ),
        (
            3,
            90411,
            "S*** K***",
            5,
            "29.11.2026",
            "MacBook alışverişim öncesinde kampanya puanı kazanmak için aldım, faturadaki kodu anında cüzdanıma yükleyip kullandım.",
        ),
        (
            3,
            90385,
            "K*** A***",
            5,
            "02.12.2026",
            "Şirketimizin yıl sonu çekiliş ödülü için satın aldık. Dijital çek kodu e-Arşiv faturamızın üzerinde anında teslim edildi, yılbaşı gecesi sahibine vereceğiz.",
        ),
        (
            4,
            90418,
            "D*** Y***",
            5,
            "04.12.2026",
            "Boyutu çok küçük ve ısınma yapmıyor, çantada taşımak için ideal adaptör.",
        ),
    ]
    cur.executemany(
        """
        INSERT INTO reviews (product_id, order_id, author_masked, rating, review_date, comment)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        reviews_seed,
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    init_db()
    print(f"[+] TeknoSepet veritabanı hazırlandı: {DB_PATH}")
