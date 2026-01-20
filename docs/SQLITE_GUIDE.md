# SQLite Kullanım Kılavuzu

## :memory: Nedir?

`:memory:` SQLite'ın özel bir dosya yolu formatıdır. Bu format kullanıldığında:
- Veritabanı RAM'de (bellekte) oluşturulur
- Uygulama kapandığında **tüm veriler silinir**
- Hızlı testler için idealdir
- Kalıcı veri saklamak için **uygun değildir**

## Kalıcı Veritabanı Oluşturma

Kalıcı veri saklamak için gerçek dosya yolu kullanın:

### Örnek Dosya Yolları:
- `./test.db` - Proje klasöründe
- `/tmp/mydb.db` - Geçici klasörde
- `~/Documents/mydb.db` - Kullanıcı klasöründe
- `C:\Users\YourName\mydb.db` - Windows'ta

## Tablo Oluşturma

### 1. SQLite Bağlantısı Ekle
- "+ Yeni Bağlantı" butonuna tıklayın
- Tip: SQLite seçin
- Dosya yolu: `./test.db` (veya istediğiniz yol)
- Bağlantıyı kaydedin

### 2. Bağlantıyı Seçin
- Sol panelden bağlantıyı seçin
- Sağ panelde "SQL Sorgusu Çalıştır" bölümü görünecek

### 3. Tablo Oluşturun
SQL sorgusu alanına şunu yazın:

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    age INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

"Sorguyu Çalıştır" butonuna tıklayın.

### 4. Veri Ekleme
```sql
INSERT INTO users (name, email, age) VALUES 
    ('Ahmet Yılmaz', 'ahmet@example.com', 25),
    ('Ayşe Demir', 'ayse@example.com', 30);
```

### 5. Veri Sorgulama
```sql
SELECT * FROM users;
```

```sql
SELECT name, email FROM users WHERE age > 25;
```

## Örnek Tablolar

### Ürün Tablosu
```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL,
    stock INTEGER DEFAULT 0,
    category TEXT
);
```

### Sipariş Tablosu
```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    total_price REAL,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
```

## Yaygın SQL Komutları

### Tablo Listeleme
```sql
SELECT name FROM sqlite_master WHERE type='table';
```

### Tablo Yapısını Görme
```sql
PRAGMA table_info(users);
```

### Veri Güncelleme
```sql
UPDATE users SET age = 26 WHERE name = 'Ahmet Yılmaz';
```

### Veri Silme
```sql
DELETE FROM users WHERE id = 1;
```

### Tablo Silme
```sql
DROP TABLE users;
```

## İpuçları

1. **Kalıcı Veri İçin:** `:memory:` yerine dosya yolu kullanın
2. **Yedekleme:** SQLite dosyasını kopyalayarak yedek alabilirsiniz
3. **Güvenlik:** SQLite dosyaları taşınabilir, dikkatli saklayın
4. **Performans:** Küçük-orta ölçekli uygulamalar için idealdir

## Sorun Giderme

### "Database is locked" Hatası
- Başka bir program veritabanını kullanıyor olabilir
- Tüm bağlantıları kapatıp tekrar deneyin

### Dosya Bulunamadı
- Dosya yolunun doğru olduğundan emin olun
- Klasörün yazma izni olduğundan emin olun

### Tablo Görünmüyor
- Sorgu çalıştırdıktan sonra sayfayı yenileyin
- Veritabanını tekrar seçin
