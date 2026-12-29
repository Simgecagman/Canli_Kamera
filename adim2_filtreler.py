"""Adım 2: Foto Filtre'deki filtreleri tuşlara bağla. Tuşlar: 0-6 filtre, q çıkış"""
import time

from src.core import islemler as F
from src.core.efektler import yaz
from src.gui.kaynak import FpsSayaci, goster, kareler

KAYNAK = 0          # kamera yoksa: "ornek/oda.mp4"

# tuş -> (ad, fonksiyon). Fonksiyonlar PARANTEZSİZ: burada çalışmaz, döngüde çalışır.
FILTRELER = {
    "0": ("Normal", lambda k: k),
    "1": ("Gri", F.gri),
    "2": ("Negatif", F.negatif),
    "3": ("Sepya", F.sepya),
    "4": ("Kenar", F.kenar),
    "5": ("Eşik", F.esik),
    "6": ("Bulanık", F.bulanik),
}


def calistir():
    secili = "0"
    fps = FpsSayaci()
    for kare in kareler(KAYNAK):
        ad, filtre = FILTRELER[secili]
        hiz = fps.tik(time.perf_counter())
        tus = goster("Filtreler", yaz(filtre(kare), f"{ad}  {hiz:.0f} FPS"))
        if tus == "q":
            break
        if tus in FILTRELER:
            secili = tus


if __name__ == "__main__":
    calistir()
