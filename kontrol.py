"""Çekirdek fonksiyonları denetler: python kontrol.py"""
import sys

import numpy as np

from src.core import efektler as E
from src.core.benim_efektim import EFEKTLER

ONCE = np.full((5, 6), 50, np.uint8)
SIMDI = np.array([[50, 50, 50, 50, 50, 50],
                  [50, 90, 95, 52, 50, 50],
                  [50, 88, 92, 91, 50, 47],
                  [50, 50, 89, 90, 50, 50],
                  [50, 50, 50, 50, 50, 50]], np.uint8)
MASKE = SIMDI > 80


def maske():
    assert np.array_equal(E.hareket_maskesi(ONCE, SIMDI), MASKE), "7 nokta True olmalı"
    a, b = np.array([[105]], np.uint8), np.array([[100]], np.uint8)
    assert not E.hareket_maskesi(a, b)[0, 0], "100-105 taştı: int16'ya çevir"


def oran():
    assert abs(E.hareket_orani(MASKE) - 700 / 30) < 1e-6, "7/30 = %23,3 olmalı"


def kutu():
    assert E.hareket_kutusu(MASKE, 1) == (1, 1, 3, 3), "(sol, üst, sağ, alt) = (1, 1, 3, 3)"
    yatay = np.zeros((5, 9), bool)
    yatay[2, 1:8] = True
    assert E.hareket_kutusu(yatay, 1) == (1, 2, 7, 2), "satır (y) ile sütun (x) karışmış"
    assert E.hareket_kutusu(np.zeros((5, 6), bool)) is None, "hareket yoksa None"


def alarm():
    al = E.Alarm()
    olaylar = [(0.0, .2), (.5, 3.1), (1.0, 4.0), (2.0, 2.5), (2.6, 3.3), (3.0, .4), (5.0, 1.8)]
    sonuc = [al.guncelle(o, an) for an, o in olaylar]
    assert sonuc == [False, True, False, False, True, False, True], f"beklenmeyen: {sonuc}"


def renk():
    kare = np.array([[[21, 189, 62], [18, 116, 40], [255, 255, 255], [128, 128, 128],
                      [40, 90, 200]]], np.uint8)
    assert E.renk_maskesi(kare, 67).tolist() == [[True, True, False, False, False]], "yalnız yeşiller"
    kirmizi = np.array([[[200, 0, 13]]], np.uint8)       # tonu 178
    assert E.renk_maskesi(kirmizi, 2)[0, 0], "178 ile 2 komşu: 180 - fark"


def pelerin():
    kare = np.array([[[200, 0, 0], [20, 180, 60]]], np.uint8)
    oda = np.full((1, 2, 3), 230, np.uint8)
    s = E.pelerin(kare, oda, np.array([[False, True]]))
    assert s.tolist() == [[[200, 0, 0], [230, 230, 230]]], "True yere boş oda gelmeli"
    assert s.dtype == np.uint8


def efekt():
    for boy in ((480, 640, 3), (120, 160, 3)):
        kare = np.random.default_rng(1).integers(0, 256, boy, dtype=np.uint8)
        yedek = kare.copy()
        for ad, f in EFEKTLER.items():
            s = f(kare, 1.5)
            assert s.shape == boy, f"{ad}: boyut değişti {s.shape}"
            assert s.dtype == np.uint8, f"{ad}: .astype(np.uint8) unutulmuş"
            assert np.array_equal(kare, yedek), f"{ad}: gelen kareyi değiştirdi"


DENETIMLER = [("hareket_maskesi", maske), ("hareket_orani", oran), ("hareket_kutusu", kutu),
              ("Alarm.guncelle", alarm), ("renk_maskesi", renk), ("pelerin", pelerin),
              ("kendi efektin", efekt)]

if __name__ == "__main__":
    tamam = 0
    for ad, denetim in DENETIMLER:
        try:
            denetim()
        except Exception as hata:
            print(f"  HATA   {ad}: {hata}")
        else:
            tamam += 1
            print(f"  TAMAM  {ad}")
    print(f"{tamam} / {len(DENETIMLER)} tamam")
    sys.exit(tamam != len(DENETIMLER))
