# 05 — X-Band SAR Imaging Radar & Coherent DRFM False-Scene Deception

**2D Synthetic Aperture Radar (SAR), Exact Time-Domain Backprojection (TDBP), Coherent Ghost Aircraft Injection & Barrage Blanket Jamming**

Bu proje, yüksek çözünürlüklü **SAR (Synthetic Aperture Radar)** görüntüleme radarlarının 2 boyutlu ham faz geçmişini sentezler, tam hiperbolik **Time-Domain Backprojection (TDBP)** algoritmasıyla 1 metre sınıfı radar görüntüsü oluşturur ve faz tutarlı **DRFM** karıştırıcısıyla düşman SAR görüntüsünün içine gerçekçi **sahte savaş uçağı (false-scene decoy)** enjekte eder.

## Görsel Çıktı
![SAR DRFM False-Scene Deception](assets/phase9_sar_drfm_deception.png)

## Hızlı Başlangıç
```powershell
pip install -r requirements.txt
python -m unittest discover -s tests -v
python demo.py
```

## Detaylı Mühendislik Raporu
2D SAR faz geçmişi matematiği, TDBP odaklama ve DRFM aldatma analizi için bkz: [docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md).

---

## Yasal ve Akademik Kullanım Beyanı (Academic & Regulatory Disclaimer)

Bu yazılım ve donanım tanımlama modelleri **yalnızca akademik araştırma, sinyal işleme algoritmalarının matematiksel doğrulaması ve kapalı devre laboratuvar (kablolu/zayıflatıcılı) testleri** amacıyla geliştirilmiştir. Açık radyo frekans (RF) spektrumunda yetkisiz yayın, karıştırma (jamming) veya aldatma yapılması ulusal ve uluslararası spektrum düzenlemelerine (BTK / 5809 sayılı Elektronik Haberleşme Kanunu, FCC, ETSI) aykırıdır; tüm yasal sorumluluk kullanıcıya aittir.

## Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır (`Copyright (c) 2026 Eda Nur Yasdıman`).
