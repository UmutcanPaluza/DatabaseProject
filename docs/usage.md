# Kullanım Kılavuzu

## Web Arayüzü

### Başlatma

```bash
python src/main.py
```

Tarayıcıda `http://localhost:5000` adresini açın.

### Yeni Bağlantı Ekleme

1. Sol panelde "+ Yeni Bağlantı" butonuna tıklayın
2. Bağlantı adı ve veritabanı tipini seçin
3. Bağlantı bilgilerini girin
4. "Bağlantıyı Test Et ve Kaydet" butonuna tıklayın

### Veritabanı İşlemleri

- Bağlantı seçildiğinde veritabanları listelenir
- Veritabanına tıklayarak tabloları görüntüleyebilirsiniz

### Docker Kurulumu

1. "Docker Kurulumu" bölümünden istediğiniz veritabanını seçin
2. Kurulum otomatik olarak başlar
3. Container durumu görüntülenir

## Komut Satırı (CLI)

### Self-Check

```bash
python src/main.py --self-check
```

### Servis Listesi

```bash
python src/main.py --list-services
```

### Port Değiştirme

```bash
python src/main.py --port 8080
```

## Desteklenen Veritabanları

- **PostgreSQL:** Port 5432 (varsayılan)
- **MySQL:** Port 3306 (varsayılan)
- **SQLite:** Dosya tabanlı
- **Redis:** Port 6379 (varsayılan)
