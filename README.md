# 🏦 Bireysel Yatırım Tercihi Karar Destek Sistemi

> **AHP ve TOPSIS yöntemleri ile akıllı yatırım kararları** - Mevduat mı, döviz mi, altın mı?

Modern karar destek sistemi ile bireysel yatırımcılar için en uygun yatırım aracını belirleyin. AHP (Analytic Hierarchy Process) ve TOPSIS (Technique for Order Preference by Similarity to Ideal Solution) yöntemlerini kullanarak risk, getiri, likidite ve vade kriterlerine göre yatırım araçlarını sıralayın.

[![FastAPI](https://img.shields.io/badge/API-FastAPI-green)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org/)
[![AHP](https://img.shields.io/badge/MCDM-AHP%2FTOPSIS-orange)](https://en.wikipedia.org/wiki/Analytic_hierarchy_process)
[![Deploy](https://img.shields.io/badge/Deploy-Ready-purple)](https://render.com/)

## 🎯 Sistem Özellikleri

### **📊 Çok Kriterli Karar Verme (MCDM)**
- **AHP (Analytic Hierarchy Process)**: Kriterlerin göreceli önemini belirleme
- **TOPSIS (Technique for Order Preference by Similarity to Ideal Solution)**: Alternatifleri sıralama
- **4 Temel Kriter**: Risk, Getiri, Likidite, Vade
- **6 Yatırım Aracı**: Mevduat, Döviz, Altın, Hisse Senedi, Tahvil, Yatırım Fonu

### **🔍 Senaryo Analizi**
- **Normal Senaryo**: Tüm kriterler dengeli
- **Risk Önemsiz**: Risk faktörü düşük öneme sahip
- **Getiri Odaklı**: Getiri maksimizasyonu öncelikli
- **Güvenli Yatırım**: Risk minimizasyonu odaklı

### **🌐 Teknoloji Stack'i**
- **Backend**: FastAPI (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Analiz**: NumPy, Pandas, PyMCDM
- **Deployment**: Docker, Render, Railway

## 🚀 Hızlı Başlangıç

### **Gereksinimler**
```bash
Python 3.10+
Git
Docker (opsiyonel)
```

### **Kurulum**
```bash
# 1. Projeyi klonlayın
git clone <repository-url>
cd investment-decision-support

# 2. Sanal ortam oluşturun ve aktifleştirin
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# 3. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 4. Veri setini oluşturun
python train-script.py

# 5. API sunucusunu başlatın
python app.py
```

### **Web Arayüzü**
1. Tarayıcınızda `index.html` dosyasını açın
2. Yatırım tercihlerinizi belirleyin
3. AHP analizi yapın
4. TOPSIS sıralamasını görün
5. Kişiselleştirilmiş önerileri alın

### **API Kullanımı**
```bash
# API sunucusu: http://localhost:8000
# API dokümantasyonu: http://localhost:8000/docs
```

## 📋 API Endpoint'leri

### **Temel Endpoint'ler**
- `POST /start-session` - Yeni oturum başlat
- `POST /submit-preferences` - Kullanıcı tercihlerini kaydet
- `POST /calculate-ahp` - AHP analizi yap
- `POST /calculate-topsis` - TOPSIS analizi yap
- `GET /get-recommendation/{session_id}` - Tam öneri al
- `GET /analyze-scenarios` - Senaryo analizi yap

### **Örnek API Kullanımı**
```python
import requests

# Oturum başlat
response = requests.post("http://localhost:8000/start-session")
session_id = response.json()["session_id"]

# Tercihleri gönder
preferences = {
    "risk_tolerance": 3,
    "investment_horizon": 5,
    "liquidity_need": 3,
    "return_expectation": 4,
    "scenario": "normal"
}
requests.post(f"http://localhost:8000/submit-preferences?session_id={session_id}", 
              json=preferences)

# AHP analizi
ahp_result = requests.post(f"http://localhost:8000/calculate-ahp?session_id={session_id}")

# TOPSIS analizi
topsis_result = requests.post(f"http://localhost:8000/calculate-topsis?session_id={session_id}&scenario=normal")
```

## 🏗️ Sistem Mimarisi

### **Veri Akışı**
```mermaid
graph TD
    A[Kullanıcı Tercihleri] --> B[AHP Analizi]
    B --> C[Kriter Ağırlıkları]
    C --> D[TOPSIS Analizi]
    D --> E[Yatırım Sıralaması]
    E --> F[Senaryo Analizi]
    F --> G[Kişiselleştirilmiş Öneriler]
```

### **Bileşenler**
1. **Karar Destek Motoru**: AHP ve TOPSIS algoritmaları
2. **Veri Katmanı**: Yatırım araçları ve kriter puanları
3. **API Katmanı**: RESTful endpoint'ler
4. **Web Arayüzü**: Kullanıcı dostu interaktif arayüz
5. **Senaryo Yöneticisi**: Farklı yatırım stratejileri

## 📊 Kriterler ve Yatırım Araçları

### **Değerlendirme Kriterleri**
| Kriter | Açıklama | Ölçek |
|--------|----------|-------|
| **Risk** | Yatırımın kaybetme olasılığı | 1-10 |
| **Getiri** | Beklenen getiri oranı | 1-10 |
| **Likidite** | Nakde çevrilebilme kolaylığı | 1-10 |
| **Vade** | Yatırım süresi esnekliği | 1-10 |

### **Yatırım Araçları**
| Yatırım Aracı | Risk | Getiri | Likidite | Vade | Kategori |
|---------------|------|--------|----------|------|----------|
| **Mevduat** | 1 | 3 | 9 | 7 | Garantili |
| **Döviz** | 5 | 6 | 8 | 5 | Döviz |
| **Altın** | 4 | 7 | 6 | 8 | Değerli Maden |
| **Hisse Senedi** | 9 | 8 | 7 | 6 | Sermaye Piyasası |
| **Tahvil** | 2 | 4 | 5 | 9 | Sabit Getirili |
| **Yatırım Fonu** | 6 | 7 | 4 | 4 | Profesyonel |

## 🔧 Geliştirme

### **Proje Yapısı**
```
investment-decision-support/
├── 📁 app.py                 # FastAPI uygulaması
├── 📁 decision_support.py   # AHP/TOPSIS modülleri
├── 📁 train-script.py       # Veri oluşturma
├── 📁 index.html            # Web arayüzü
├── 📁 requirements.txt      # Bağımlılıklar
├── 📁 model.joblib          # ML modeli (uyumluluk)
├── 📁 investment_decision_data.json  # Veri seti
└── 📁 README.md             # Dokümantasyon
```

### **Yeni Özellik Ekleme**
1. Yeni kriter eklemek için `decision_support.py` dosyasını güncelleyin
2. Yeni yatırım aracı eklemek için `_create_default_scores()` metodunu güncelleyin
3. Yeni senaryo eklemek için `_adjust_weights_for_scenario()` metodunu güncelleyin

### **Test Etme**
```bash
# API testleri
python -m pytest tests/

# Birim testleri
python -m unittest discover tests/

# Performans testi
python benchmark.py
```

## 📈 Kullanım Senaryoları

### **1. Bireysel Yatırımcı**
- **Amaç**: En uygun yatırım aracını belirleme
- **Kullanım**: Web arayüzü üzerinden interaktif analiz
- **Çıktı**: Kişiselleştirilmiş yatırım önerileri

### **2. Finans Danışmanı**
- **Amaç**: Müşterilere objektif öneriler sunma
- **Kullanım**: API entegrasyonu ile mevcut sistemlere ekleme
- **Çıktı**: Raporlar ve analiz sonuçları

### **3. Eğitim Kurumu**
- **Amaç**: Karar destek sistemleri eğitimi
- **Kullanım**: AHP ve TOPSIS algoritmalarının uygulanması
- **Çıktı**: Eğitim materyalleri ve örnekler

## 🚀 Deployment

### **Render Üzerinde Deployment**
```bash
# 1. GitHub repository oluşturun
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main

# 2. Render.com'da yeni Web Service oluşturun
# 3. Build Command: pip install -r requirements.txt
# 4. Start Command: python app.py
# 5. Environment Variables: PORT=8000
```

### **Docker ile Deployment**
```dockerfile
# Dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

```bash
# Docker image oluştur
docker build -t investment-dss .

# Container çalıştır
docker run -p 8000:8000 investment-dss
```

## 📚 Referanslar

### **Akademik Kaynaklar**
1. Saaty, T.L. (1980). The Analytic Hierarchy Process
2. Hwang, C.L., Yoon, K. (1981). Multiple Attribute Decision Making: Methods and Applications
3. Triantaphyllou, E. (2000). Multi-Criteria Decision Making Methods

### **Teknolojik Kaynaklar**
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PyMCDM Library](https://github.com/energyinpython/pymcdm)
- [AHP Tutorial](https://www.superdecisions.com/ahp-tutorial/)

## 🤝 Katkıda Bulunma

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

## ✨ Teşekkürler

- FastAPI ekibine harika framework için
- AHP ve TOPSIS metodolojilerini geliştiren akademisyenlere
- Açık kaynak topluluğuna katkıları için

---
**Not**: Bu sistem bilgilendirme amaçlıdır. Yatırım kararlarınızı vermeden önce uzman finansal danışmanlık alınız.