# TalentMatch NLP - Windows Kurulum ve Çalıştırma Kılavuzu

## Sistem Gereksinimleri

### Yazılım Gereksinimleri
- **Windows 11 Pro** (veya Windows 10)
- **Python 3.8+** (Önerilen: Python 3.11)
- **MongoDB Community Server** (Opsiyonel - veritabanı için)
- **Git** (Kod indirmek için)

### Donanım Gereksinimleri
- **RAM**: Minimum 8GB (Önerilen: 16GB)
- **Depolama**: Minimum 5GB boş alan
- **İşlemci**: Intel i5 veya AMD Ryzen 5 ve üzeri

## Kurulum Adımları

### 1. Python Kurulumu
1. [Python.org](https://www.python.org/downloads/) adresinden Python 3.11 indirin
2. Kurulum sırasında "Add Python to PATH" seçeneğini işaretleyin
3. Kurulumu tamamlayın

### 2. Git Kurulumu
1. [Git-scm.com](https://git-scm.com/download/win) adresinden Git indirin
2. Varsayılan ayarlarla kurun

### 3. MongoDB Kurulumu (Opsiyonel)
1. [MongoDB Community Server](https://www.mongodb.com/try/download/community) indirin
2. Kurulum sırasında "Install MongoDB as a Service" seçeneğini işaretleyin
3. MongoDB Compass'ı da kurmayı seçebilirsiniz (GUI için)

### 4. Proje Dosyalarını İndirme
```cmd
# Komut istemini (CMD) veya PowerShell'i açın
# Proje klasörünü oluşturun
mkdir C:\TalentMatch
cd C:\TalentMatch

# Proje dosyalarını buraya kopyalayın (zip dosyasından çıkarın)
```

### 5. Python Sanal Ortamı Oluşturma
```cmd
# Proje dizininde
cd C:\TalentMatch\talentmatch_nlp

# Sanal ortam oluşturun
python -m venv venv

# Sanal ortamı aktifleştirin
venv\Scripts\activate

# Gerekli paketleri yükleyin
pip install -r requirements.txt

# spaCy modelini indirin
python -m spacy download en_core_web_sm
```

## Çalıştırma Talimatları

### 1. MongoDB Başlatma (Eğer kurduysanız)
```cmd
# Windows Servisleri'nden MongoDB servisini başlatın
# veya komut satırından:
net start MongoDB
```

### 2. API Sunucusunu Başlatma
```cmd
# Proje dizininde sanal ortamı aktifleştirin
cd C:\TalentMatch\talentmatch_nlp
venv\Scripts\activate

# API sunucusunu başlatın
python run_api.py
```

API sunucusu `http://localhost:8000` adresinde çalışacaktır.

### 3. Admin Panel'i Açma
1. Web tarayıcınızı açın
2. `C:\TalentMatch\talentmatch_nlp\src\admin_interface\admin_panel.html` dosyasını açın
3. Veya dosyayı tarayıcıya sürükleyip bırakın

### 4. Jupyter Notebook ile Çalıştırma
```cmd
# Jupyter Notebook'u yükleyin (eğer yoksa)
pip install jupyter

# Jupyter'ı başlatın
jupyter notebook

# notebooks/ klasöründeki test dosyalarını açın
```

### 5. Cursor IDE ile Çalıştırma
1. [Cursor](https://cursor.sh/) IDE'yi indirin ve kurun
2. Proje klasörünü Cursor'da açın: `File > Open Folder > C:\TalentMatch\talentmatch_nlp`
3. Terminal'i açın: `Terminal > New Terminal`
4. Sanal ortamı aktifleştirin: `venv\Scripts\activate`
5. Dosyaları çalıştırın

## Test Etme

### Entegrasyon Testleri
```cmd
# Sanal ortamı aktifleştirin
venv\Scripts\activate

# Testleri çalıştırın
python test_integration.py
```

### Bireysel Modül Testleri
```cmd
# CV Parser testi
python notebooks\test_cv_parser.py

# NLP işlemci testi
python notebooks\test_nlp_processor.py

# Eşleştirme motoru testi
python notebooks\test_matching_engine.py

# MongoDB testi (MongoDB kuruluysa)
python notebooks\test_mongodb.py
```

## Kullanım Örnekleri

### 1. CV Yükleme ve Analiz
```python
from src.cv_parser.parser import CVParser

cv_parser = CVParser()
parsed_data = cv_parser.parse_cv("path/to/resume.pdf")
print(parsed_data)
```

### 2. İş İlanı Eşleştirme
```python
from src.matching_engine.matcher import TalentMatcher

matcher = TalentMatcher()
# Önce CV'leri indekse ekleyin
matcher.add_resumes_to_index(resume_list)

# Eşleşmeleri bulun
job_description = "Python developer with ML experience"
matches = matcher.find_matching_candidates(job_description, k=5)
```

### 3. API Kullanımı
```python
import requests

# CV yükleme
files = {'file': open('resume.pdf', 'rb')}
response = requests.post('http://localhost:8000/parse-cv', files=files)

# Eşleşme bulma
data = {'job_description': 'Python developer', 'k': 5}
response = requests.post('http://localhost:8000/find-matches', json=data)
```

## Sorun Giderme

### Yaygın Hatalar ve Çözümleri

#### 1. "ModuleNotFoundError"
```cmd
# Sanal ortamın aktif olduğundan emin olun
venv\Scripts\activate

# Paketleri tekrar yükleyin
pip install -r requirements.txt
```

#### 2. "spaCy model not found"
```cmd
# spaCy modelini indirin
python -m spacy download en_core_web_sm
```

#### 3. "MongoDB connection failed"
```cmd
# MongoDB servisini başlatın
net start MongoDB

# Veya MongoDB olmadan çalıştırın (sadece dosya tabanlı)
```

#### 4. "Port 8000 already in use"
```cmd
# Farklı port kullanın
python run_api.py --port 8001

# Veya çalışan işlemi sonlandırın
taskkill /f /im python.exe
```

### Performans Optimizasyonu

#### 1. GPU Desteği (Opsiyonel)
```cmd
# CUDA destekli PyTorch için
pip uninstall torch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### 2. Bellek Optimizasyonu
- Büyük veri setleri için batch processing kullanın
- Gereksiz modelleri bellekten temizleyin
- Windows Task Manager ile bellek kullanımını izleyin

## Güvenlik Notları

1. **API Güvenliği**: Üretim ortamında API anahtarları kullanın
2. **Veri Gizliliği**: CV verilerini güvenli şekilde saklayın
3. **GDPR Uyumluluğu**: Kişisel verileri uygun şekilde işleyin
4. **Firewall**: Gerekli portları açın (8000, 27017)

## Destek ve İletişim

Herhangi bir sorun yaşarsanız:
1. Hata mesajlarını kaydedin
2. `test_integration.py` çalıştırın
3. Log dosyalarını kontrol edin
4. Sistem gereksinimlerini doğrulayın

## Lisans ve Kullanım

Bu proje eğitim amaçlı geliştirilmiştir. Ticari kullanım için gerekli lisansları kontrol edin.

---

**Not**: Bu kılavuz Windows 11 Pro için optimize edilmiştir. Diğer Windows sürümlerinde küçük farklılıklar olabilir.

