# Kurulum Kılavuzu

## Sistem Gereksinimleri

- Python 3.10 veya üzeri
- pip (Python paket yöneticisi)
- Docker (opsiyonel, container kurulumu için)

## Adım Adım Kurulum

### 1. Python Kurulumu

**Linux:**
```bash
sudo apt update
sudo apt install python3.10 python3-pip
```

**Windows:**
[Python.org](https://www.python.org/downloads/) adresinden indirin ve kurun.

**macOS:**
```bash
brew install python3
```

### 2. Proje Kurulumu

```bash
# Projeyi klonlayın veya zip dosyasını açın
cd multi-database-manager

# Virtual environment oluşturun (önerilir)
python3 -m venv venv

# Virtual environment'ı aktifleştirin
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate      # Windows

# Bağımlılıkları yükleyin
pip install -r requirements.txt
```

### 3. Docker Kurulumu (Opsiyonel)

**Linux:**
```bash
sudo apt install docker.io
sudo systemctl start docker
sudo systemctl enable docker
```

**Windows/macOS:**
[Docker Desktop](https://www.docker.com/products/docker-desktop) indirin ve kurun.

## Doğrulama

Kurulumun başarılı olduğunu kontrol edin:

```bash
python src/main.py --self-check
```

Tüm testler geçerse kurulum başarılıdır.
