# TalentMatch NLP

CV'leri (PDF, DOCX, TXT) okuyup yapılandırılmış bilgi çıkaran ve iş ilanı metnine göre adayları
benzerliğe göre sıralayan bir NLP uygulaması. FastAPI servisi ve basit bir yönetim ekranı içerir.

![Mimari](project_architecture_diagram.png)

![Yönetim ekranı](screenshots/admin_panel_1.webp)

## Nasıl çalışır?

1. **CV okuma:** PyPDF2 ve python-docx ile metin çıkarılır.
2. **Bilgi çıkarma:** spaCy ve düzenli ifadelerle ad, iletişim, eğitim, deneyim ve beceriler bulunur.
3. **Vektörleştirme:** `all-MiniLM-L6-v2` modeliyle metin vektöre çevrilir.
4. **Eşleştirme:** FAISS en yakın adayları bulur; kosinüs benzerliği yüzde olarak gösterilir.
5. **Açıklama:** İlandaki becerilerden kaçının eşleştiği ve hangilerinin eksik olduğu yazılır.
6. **Özet:** DistilBART ile kısa CV özeti üretilir.

## Kurulum

Python 3.11 önerilir.

```bash
python -m venv venv
venv\Scripts\activate            # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python run_api.py
```

API belgesi: http://localhost:8000/docs. Yönetim ekranı için `src/admin_interface/admin_panel.html`
dosyasını tarayıcıda açın. İlk çalıştırmada modeller indirilir. Ayrıntılı anlatım: [Windows kurulum kılavuzu](WINDOWS_SETUP_GUIDE.md).

## API

| Yöntem | Adres | İşlev |
|---|---|---|
| POST | `/parse-cv` | CV'yi analiz eder ve özetler |
| POST | `/add-resume` | CV'yi eşleştirme dizinine ekler |
| POST | `/find-matches` | İlana en uygun adayları döndürür |
| POST | `/summarize-text` | Metin özetler |
| GET | `/health` | Servis durumu |

```python
import requests

with open("cv.pdf", "rb") as f:
    requests.post("http://localhost:8000/add-resume", files={"file": f})

r = requests.post("http://localhost:8000/find-matches",
                  json={"job_description": "Python developer with ML experience", "k": 5})
print(r.json())
```

## Testler

```bash
pytest tests                 # hızlı birim testleri, model indirmez
python test_integration.py   # uçtan uca; modeller ve çalışan API gerekir
```

## Bilinen sınırlar

- Eşleştirme dizini bellektedir; servis yeniden başlayınca sıfırlanır. MongoDB modülü yazıldı ama API'ye henüz bağlı değil.
- Kimlik doğrulama yok. Servis bu yüzden yalnızca yerel makinede (`127.0.0.1`) dinler.
- Beceriler sabit bir listeden aranır; modeller İngilizce CV'lere göredir.
- Yönetim ekranının bazı bölümleri örnek veri gösterir. SMS bildirimi taslaktır.
- Eşleştirme doğruluğu etiketli bir veri setiyle ölçülmedi. Sonuçlar işe alım kararının tek dayanağı olmamalıdır.

CV'ler kişisel veridir; `data/` klasörü bu yüzden depoya eklenmez.
