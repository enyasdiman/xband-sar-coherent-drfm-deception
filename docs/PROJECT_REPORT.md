# Proje Raporu 05: SAR Görüntüleme Radarı ve DRFM Sahte Sahne Enjeksiyonu

## 1. Geliştirme Amacı ve Problem Tanımı
SAR uyduları ve keşif uçakları sentetik açıklık (azimuth) ve geniş bantlı LFM (range) kazançlarını birleştirerek ~40–50 dB toplam işleme kazancı elde eder. Bu yüzden klasik gürültü karıştırması çok yüksek güç gerektirir. Buna karşılık bir **DRFM sahte sahne enjektörü**, sahte bir hedefin 2B hiperbolik menzil göçü (range cell migration) ve yavaş-zaman Doppler faz geçmişini hesaplayıp düşük J/S (+3 dB) ile yeniden yayınlayarak SAR işlemcisinin kendi kazancını düşmana karşı kullanır.

## 2. Repo İçeriği
- `src/aegis_sar/sar_engine.py`:
  - `SARConfig`: 10 GHz X-Band, 150 MHz LFM ($1.0	ext{ m}$ menzil çözünürlüğü), 110–120 m sentetik açıklık.
  - `make_aircraft_target()`: Gövde, ok açılı kanatlar ve yatay kuyruk saçıcılarından oluşan savaş uçağı hedef modeli.
  - `simulate_sar_raw()`: Gerçek sahne + 8-bit DRFM kuantalama + sahte uçak faz geçmişi + baraj karıştırma.
  - `sar_backprojection_image()`: Tam hiperbolik Time-Domain Backprojection (TDBP) 2B odaklama.

## 3. Doğrulama Sonuçları
- Gerçek hedef `(-10 m, -6 m)` ve DRFM sahte hedef `(+12 m, +8 m)` koordinatlarında 1.5 m hata toleransının altında net olarak odaklanmıştır.
- Görsel demoda (`demo.py`) temiz SAR görüntüsü, +3 dB J/S ile enjekte edilen hayalet savaş uçağı ve +22 dB J/S baraj karıştırma yan yana karşılaştırılmıştır.
