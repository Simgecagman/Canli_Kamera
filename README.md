# Canlı Kamera

Kameradan gelen görüntüye canlı filtre uygulayan, hareketi yakalayıp fotoğraflayan ve renkli bir kumaşı "görünmezlik pelerinine" çeviren Python programı. Python ile Programlama dersinin "Canlı Kamera" atölyesi projesidir.

![Program](docs/ekran.png)

## Kurulum ve çalıştırma

```bash
python -m pip install -r gereksinimler.txt
python kontrol.py                          # 7 / 7 tamam yazmalı
python main.py                             # kamera
python main.py --kaynak ornek/oda.mp4      # kamera yoksa örnek video
```

| Tuş | İş |
|---|---|
| `0`–`6` | Normal, gri, negatif, sepya, kenar, eşik, bulanık |
| `h` | Hareket dedektörü |
| `r` / `b` / `p` | Kumaşın rengini öğren / boş odayı çek / pelerini aç |
| `e` | Sıradaki efekt |
| `s` | Fotoğraf kaydet |
| `q` | Çıkış |

Her adım tek başına da çalışır: `adim1_kamera.py`, `adim2_filtreler.py`, `adim3_hareket.py`, `adim4_pelerin.py`, `adim5_efektim.py`.

## Proje yapısı

```
canli_kamera/
├── main.py                    # bütün adımlar tek pencerede
├── adim1_ ... adim5_*.py      # atölyenin beş adımı
├── kontrol.py                 # çekirdek fonksiyonları denetler
├── src/core/islemler.py       # Foto Filtre projesindeki filtreler (aynen)
├── src/core/efektler.py       # hareket, alarm, renk maskesi, pelerin
├── src/core/benim_efektim.py  # efektler
├── src/gui/kaynak.py          # kare üreteci, pencere, tuşlar, FPS
└── ornek/                     # örnek video ve onu çizen program
```

## Nasıl çalışıyor?

- **Hareket:** Art arda iki kare gri yapılıp bulanıklaştırılır ve birbirinden çıkarılır. Farkı 15'ten büyük noktalar karenin %1'ini geçerse alarm çalar, fotoğraf kaydedilir ve alarm 2 saniye susar.
- **Pelerin:** Kare HSV'ye çevrilir, kumaşın tonundaki noktalar bulunur ve yerlerine önceden çekilen boş odanın aynı noktaları konur.

![Pelerin](docs/pelerin.png)

- **Efektler:** Hepsi aynı kurala uyar: kare girer, aynı boyda `uint8` kare çıkar. "Neon" efekti Sobel kenarlarını zamanla dönen renklerle boyar.

![Efektler](docs/efektler.png)

## Gizlilik

Alarm fotoğrafları yalnız bilgisayardaki `cekilenler/` klasörüne yazılır ve `.gitignore` sayesinde depoya girmez. Kadrajda başkası varsa önce izin alınmalıdır.

## Kullanılanlar

Python 3.10+ · OpenCV · NumPy · Pillow
