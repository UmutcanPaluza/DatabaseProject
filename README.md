# Multi-Database Management Tool

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-green.svg)
![License](https://img.shields.io/badge/License-MIT-orange.svg)

Çoklu veritabanı yönetim ve kurulum aracı. MySQL, SQLite ve Redis desteği ile tek tıkla kurulum, bağlantı testi, veritabanı listeleme ve kullanıcı yönetimi.

## 🎯 Özellikler

- ✅ **Servis Kurulumu:** Tek tıkla veritabanı sunucusu kurulumu (Docker veya native)
- ✅ **Bağlantı Yönetimi:** Bağlantı testi ve veritabanı listeleme
- ✅ **Kullanıcı Yönetimi:** Kullanıcı ve yetki yönetimi
- ✅ **Modern UI:** Dark mode, responsive tasarım
- ✅ **Cross-platform:** Linux, Windows ve macOS desteği
- ✅ **CLI Desteği:** Komut satırı arayüzü
- ✅ **Auto-Test:** Self-check mekanizması

## 📸 Screenshots

Dashboard ekran görüntüsü

## 🚀 Kurulum

### Gereksinimler

- Python 3.10+
- pip
- Docker (opsiyonel, container kurulumu için)

### Adımlar

```bash
# Repository'yi klonla
git clone https://github.com/kullanici/multi-database-manager.git

# Virtual environment oluştur (opsiyonel)
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Bağımlılıkları yükle
pip install -r requirements.txt

# Uygulamayı başlat
python src/main.py
```

Tarayıcıda `http://localhost:5000` adresini açın.

## 📁 Proje Yapısı

```
multi-database-manager/
├── researchs/          # Araştırma çıktıları
├── specs/              # Gereksinimler ve analiz
├── src/
│   ├── core/           # Ana modüller
│   │   ├── database_manager.py
│   │   └── docker_manager.py
│   ├── adapters/       # Platform adapters
│   ├── web/            # Flask web uygulaması
│   │   ├── app.py
│   │   ├── templates/
│   │   └── static/
│   └── tests/          # Unit testler
├── docs/               # Dokümantasyon
├── project_info.json   # Proje metadata
└── README.md
```

## 🧪 Test

```bash
# Tüm testleri çalıştır
python -m pytest src/tests/ -v

# Self-check
python src/main.py --self-check
```

## 📖 Kullanım

### Web Dashboard

1. `python src/main.py` ile başlatın
2. `http://localhost:5000` adresini açın
3. Sol panelden servisleri izleyin
4. Sağ panelden logları filtreleyin

### CLI Kullanımı

```bash
# Servis listesi
python src/main.py --list-services

# Self-check testleri
python src/main.py --self-check

# Web sunucusunu başlat (farklı port)
python src/main.py --port 8080
```

## 📚 Dokümantasyon

- [Kurulum Kılavuzu](docs/installation.md)
- [Kullanım Kılavuzu](docs/usage.md)
- [API Dokümantasyonu](docs/api.md)

## 🛠️ Teknolojiler

- **Backend:** Python, Flask, Flask-SocketIO
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js
- **System:** psycopg2, pymysql, redis, docker

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## 👤 Yazar

Umutcan Palüza

---

⭐ Bu projeyi beğendiyseniz yıldız vermeyi unutmayın!
