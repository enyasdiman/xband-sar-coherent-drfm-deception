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
