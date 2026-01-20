# Teknik Gereksinimler (Specs)

## Proje Özeti
Çoklu veritabanı yönetim ve kurulum aracı. MySQL, PostgreSQL, SQLite ve Redis desteği ile tek tıkla kurulum, bağlantı testi, veritabanı listeleme ve kullanıcı yönetimi.

## Otomasyon Yetenekleri

### Auto Control Ability
Proje, sistem durumunu otomatik olarak kontrol edebilmeli ve hatalı durumları tespit edebilmelidir.

**Gereksinimler:**
- Veritabanı bağlantı durumunu periyodik kontrol
- Container durumunu izleme (Docker)
- Hata durumlarında otomatik bildirim
- Sistem kaynak kullanımını izleme (CPU, Memory)

### Auto Test Ability
Betikler veya uygulama, kendi fonksiyonlarını test edebilen bir test mekanizmasına sahip olmalıdır (Self-Check).

**Gereksinimler:**
- `--self-check` parametresi ile test çalıştırma
- Tüm veritabanı bağlantılarını test etme
- API endpoint'lerini test etme
- Docker container durumunu test etme
- Test sonuçlarını raporlama

## Tasarım Standartları

### UI Standard
Eğer bir arayüz geliştiriliyorsa, modern ve kullanıcı dostu bir tasarım dili (vibrant colors, responsiveness) kullanılmalıdır.

**Gereksinimler:**
- Modern, temiz tasarım
- Vibrant renkler (mavi, mor, yeşil tonları)
- Responsive tasarım (mobil uyumlu)
- Dark mode desteği
- Kullanıcı dostu arayüz
- Real-time güncellemeler (WebSocket)

## Fonksiyonel Gereksinimler

### 1. Veritabanı Kurulumu
- Docker ile tek tıkla kurulum
- Native kurulum desteği (opsiyonel)
- MySQL, PostgreSQL, SQLite, Redis desteği

### 2. Bağlantı Yönetimi
- Bağlantı testi
- Bağlantı bilgilerini kaydetme
- Çoklu bağlantı desteği

### 3. Veritabanı İşlemleri
- Veritabanı listeleme
- Tablo listeleme
- Sorgu çalıştırma (güvenli)

### 4. Kullanıcı Yönetimi
- Kullanıcı oluşturma
- Yetki yönetimi
- Kullanıcı listeleme

### 5. Web Arayüzü
- Dashboard
- Bağlantı yönetimi sayfası
- Veritabanı görüntüleme
- Kullanıcı yönetimi sayfası

### 6. CLI Desteği
- Komut satırı arayüzü
- Tüm işlemler CLI'dan yapılabilmeli

## Teknik Gereksinimler

### Backend
- Python 3.10+
- Flask web framework
- Flask-SocketIO (real-time updates)
- Veritabanı bağlantı kütüphaneleri (psycopg2, pymysql, redis)
- Docker Python SDK

### Frontend
- HTML5
- CSS3 (modern, vibrant colors)
- JavaScript (ES6+)
- Chart.js (görselleştirme için)

### Sistem
- Docker (container yönetimi için)
- psutil (sistem kaynak izleme)

## Güvenlik Gereksinimleri
- Bağlantı bilgilerini güvenli saklama
- SQL injection koruması
- Input validation
- Error handling

## Performans Gereksinimleri
- Hızlı bağlantı testi (< 2 saniye)
- Responsive UI (< 100ms yanıt süresi)
- Efficient database queries
