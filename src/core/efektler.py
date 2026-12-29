"""ÇEKİRDEK: hareket dedektörü ve pelerin hesapları.

Kare = RGB numpy dizisi (yükseklik, genişlik, 3), uint8. Maske = (yükseklik, genişlik) bool.
Bu dosya pencereyi, kamerayı ve saati bilmez; zaman dışarıdan verilir.
"""
from dataclasses import dataclass
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from src.core import islemler as F


# ====================================================================
# HAREKET
# ====================================================================
def hazirla(kare: np.ndarray) -> np.ndarray:
    """Gri yap, bulanıklaştır: kameranın rastgele titreşimi komşularla ortalanıp söner."""
    return F.bulanik(F.gri(kare)[:, :, 0], 3)


def hareket_maskesi(once: np.ndarray, simdi: np.ndarray, esik: int = 15) -> np.ndarray:
    """İki gri kare arasında esik'ten çok değişen noktalar True.
    int16 şart: uint8'de 100 - 105 = 251 çıkar."""
    fark = np.abs(simdi.astype(np.int16) - once.astype(np.int16))
    return fark > esik


def hareket_orani(maske: np.ndarray) -> float:
    """Değişen noktaların yüzdesi (True = 1 sayıldığı için ortalama = oran)."""
    return float(maske.mean() * 100)


def hareket_kutusu(maske: np.ndarray, en_az: int = 3):
    """Hareketi saran (sol, üst, sağ, alt) ya da None.
    en_az: tek bir gürültü noktası çerçeveyi büyütmesin."""
    satirlar = np.flatnonzero(maske.sum(axis=1) >= en_az)      # satır no = y
    sutunlar = np.flatnonzero(maske.sum(axis=0) >= en_az)      # sütun no = x
    if len(satirlar) == 0 or len(sutunlar) == 0:
        return None
    return int(sutunlar[0]), int(satirlar[0]), int(sutunlar[-1]), int(satirlar[-1])


@dataclass
class Alarm:
    """Oran eşiği geçince çalar, sonra 'bekleme' saniye susar."""
    esik_orani: float = 1.0
    bekleme: float = 2.0
    son: float | None = None        # en son ne zaman çaldı?

    def guncelle(self, oran: float, an: float) -> bool:
        if oran < self.esik_orani:
            return False
        if self.son is not None and an - self.son < self.bekleme:
            return False
        self.son = an
        return True


# ====================================================================
# PELERİN
# ====================================================================
def hsv(kare: np.ndarray) -> np.ndarray:
    """RGB -> HSV. OpenCV'de H 0-179, S ve V 0-255."""
    return cv2.cvtColor(kare, cv2.COLOR_RGB2HSV)


def renk_maskesi(kare: np.ndarray, ton: int, tolerans: int = 10,
                 en_az_s: int = 90, en_az_v: int = 40) -> np.ndarray:
    """Tonu aranan renge yakın, yeterince canlı ve aydınlık noktalar True."""
    h, s, v = cv2.split(hsv(kare))
    fark = np.abs(h.astype(np.int16) - ton)
    fark = np.minimum(fark, 180 - fark)         # ton bir ÇEMBERDİR: 178 ile 2 komşu
    return (fark <= tolerans) & (s >= en_az_s) & (v >= en_az_v)


def temizle(maske: np.ndarray, boy: int = 5) -> np.ndarray:
    """Açma: tek tük yanlış noktaları siler. Genişletme: kenardaki ince izi de içine alır."""
    m = maske.astype(np.uint8)
    firca = np.ones((boy, boy), np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, firca)
    return cv2.dilate(m, firca).astype(bool)


def pelerin(kare: np.ndarray, arka_plan: np.ndarray, maske: np.ndarray) -> np.ndarray:
    """Maske True olan yere boş odayı koy. None, maskeyi 3 renk kanalına yayar."""
    return np.where(maske[:, :, None], arka_plan, kare)


def orta_kutu(kare: np.ndarray, yari: int = 20):
    """Karenin ortasındaki küçük karenin (sol, üst, sağ, alt) köşeleri."""
    y, x = kare.shape[0] // 2, kare.shape[1] // 2
    return x - yari, y - yari, x + yari, y + yari


def orta_ton(kare: np.ndarray) -> int:
    """Ortadaki karede en çok görülen ton. Ortalama alınmaz: 178 ile 2'nin ortalaması
    90 (camgöbeği) çıkardı."""
    sol, ust, sag, alt = orta_kutu(kare)
    tonlar = hsv(kare[ust:alt, sol:sag])[:, :, 0]
    return int(np.bincount(tonlar.ravel(), minlength=180).argmax())


# ====================================================================
# ÇİZİM
# ====================================================================
def cerceve_ciz(kare: np.ndarray, kutu, renk=(231, 76, 60)) -> np.ndarray:
    """Karenin KOPYASINA çerçeve çiz; kutu None ise kareyi olduğu gibi döndür."""
    if kutu is None:
        return kare
    sol, ust, sag, alt = kutu
    return cv2.rectangle(kare.copy(), (sol, ust), (sag, alt), renk, 2)


@lru_cache(maxsize=8)
def _yazi_tipi(boyut: int):
    return F._yazi_tipi(boyut)                  # her karede diskten okumamak için sakla


def yaz(kare: np.ndarray, metin: str) -> np.ndarray:
    """Sol üste yazı bas. cv2.putText ş, ğ, ı basamadığı için Pillow kullanılır.
    Hız için karenin tamamı değil, yalnız üst şerit Pillow'a çevrilir."""
    sonuc = kare.copy()
    serit = Image.fromarray(sonuc[:34])
    ciz = ImageDraw.Draw(serit)
    font = _yazi_tipi(18)
    ciz.rectangle([0, 0, ciz.textlength(metin, font=font) + 20, 34], fill=(20, 26, 38))
    ciz.text((10, 5), metin, font=font, fill=(255, 255, 255))
    sonuc[:34] = np.array(serit)
    return sonuc
