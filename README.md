# TalentMatch NLP

CV'leri (PDF, DOCX, TXT) okuyup bilgilerini çıkaran ve iş ilanına göre adayları sıralayan bir NLP
uygulaması. FastAPI servisi ve yönetim ekranından oluşur; Türkçe ve İngilizce CV'lerle çalışır.

![Yönetim ekranı](docs/ekran.png)

*Ekrandaki kişiler ve ilan örnek olarak uydurulmuştur.*

## Kurulum

Python 3.10 veya üstü gerekir.

```bash
python -m venv venv
venv\Scripts\activate            # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python run_api.py
```

Yönetim ekranı http://localhost:8000, API belgesi http://localhost:8000/docs adresindedir.
İlk CV eklendiğinde dil modeli indirilir (yaklaşık 470 MB), bu yüzden ilk işlem uzun sürer.

## Nasıl çalışır?

1. **Okuma:** pypdf ve python-docx ile metin çıkarılır.
2. **Bilgi çıkarma:** Düzenli ifadeler ve bölüm başlıklarıyla ad, iletişim, eğitim, deneyim ve beceriler bulunur.
   spaCy ve `en_core_web_sm` kuruluysa, ilk satırlarda bulunamayan adlar için kullanılır.
3. **Vektörleştirme:** `paraphrase-multilingual-MiniLM-L12-v2` modeli metni vektöre çevirir. Uzun CV'ler parçalara bölünür.
4. **Eşleştirme:** Puanın %60'ı metin benzerliği (FAISS, kosinüs), %40'ı ilandaki becerilerin CV'de bulunma oranıdır.
   Eşleşen ve eksik beceriler ayrı ayrı gösterilir.
5. **Özet:** CV'nin en temsilci üç cümlesi seçilir; model yeni cümle üretmez.

## API

| Yöntem | Adres | İşlev |
|---|---|---|
| POST | `/parse-cv` | CV'yi analiz eder, kaydetmez |
| GET, POST | `/resumes` | CV'leri listeler, yeni CV ekler |
| DELETE | `/resumes/{id}` | CV'yi siler |
| GET, POST | `/jobs` | İlanları listeler, yeni ilan ekler |
| DELETE | `/jobs/{id}` | İlanı siler |
| POST | `/find-matches` | `job_id` veya `job_description` için adayları sıralar |
| POST | `/resumes/{id}/notify` | Adaya e-posta gönderir |
| POST | `/summarize-text` | Metin özetler |

## Ayarlar

Hepsi isteğe bağlıdır ve ortam değişkeni olarak verilir.

| Değişken | Anlamı |
|---|---|
| `TALENTMATCH_DB` | SQLite dosyasının yeri (varsayılan `data/talentmatch.db`) |
| `MONGODB_URI` | Tanımlanırsa SQLite yerine MongoDB kullanılır; `pip install pymongo` gerekir |
| `EMAIL_USERNAME`, `EMAIL_PASSWORD` | Aday e-postaları için SMTP hesabı |
| `SMTP_HOST`, `SMTP_PORT` | Varsayılan `smtp.gmail.com` ve `587` |

## Testler

```bash
pip install -r requirements-dev.txt
pytest                      # model indirmeden çalışır
```

Gerçek dil modelini de denemek için `RUN_MODEL_TESTS=1` ortam değişkenini tanımlayın.
GitHub Actions her gönderimde testlerin tümünü Windows üzerinde çalıştırır.

## Bilinen sınırlar

- Kimlik doğrulama yoktur; servis bu yüzden yalnızca aynı bilgisayardan gelen isteklere yanıt verir.
- Beceriler sabit bir listeden aranır: [`src/cv_parser/skills.py`](src/cv_parser/skills.py).
- Taranmış (görüntü) PDF'ler okunamaz.
- Eşleştirme doğruluğu etiketli bir veri setiyle ölçülmedi. Sonuçlar işe alım kararının tek dayanağı olmamalıdır.

CV'ler kişisel veridir; `data/` klasörü bu yüzden depoya eklenmez.
