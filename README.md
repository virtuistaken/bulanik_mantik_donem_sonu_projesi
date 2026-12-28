# Bulanık Mantık ile Bitki Sulama Süresinin Belirlenmesi

CENG462 dönem projesi. Toprak nemi (%) ve hava sıcaklığından (°C) sulama süresini (dk) hesaplayan Mamdani tipi bulanık sistem.

| Dosya | İçerik |
|---|---|
| `bulanik_sulama.py` | Üyelik fonksiyonları, kural tabanı, çıkarım, klasik eşik yöntemi |
| `sulama.ipynb` | Adım adım anlatım ve sonuçlar |
| `analiz.py` | Test senaryoları; `grafikler/` ve `sonuclar/` klasörlerini üretir |
| `arayuz.py` | Tkinter arayüzü |
| `test_bulanik_sulama.py` | Birim testleri |

## Çalıştırma

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

jupyter notebook sulama.ipynb
python arayuz.py
python analiz.py
python -m unittest -v
```

Python 3.12 ile denendi.
