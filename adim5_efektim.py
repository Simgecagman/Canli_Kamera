"""Adım 5: Kendi efektin. Tuşlar: boşluk sıradaki efekt, q çıkış"""
import time

from src.core.benim_efektim import EFEKTLER
from src.core.efektler import yaz
from src.gui.kaynak import goster, kareler

KAYNAK = 0          # kamera yoksa: "ornek/oda.mp4"


def calistir():
    adlar = list(EFEKTLER)
    sira = 0
    bas = time.perf_counter()
    for kare in kareler(KAYNAK):
        ad = adlar[sira]
        ekran = EFEKTLER[ad](kare, time.perf_counter() - bas)
        tus = goster("Efektim", yaz(ekran, ad))
        if tus == "q":
            break
        if tus == " ":
            sira = (sira + 1) % len(adlar)      # sondan sonra başa dön


if __name__ == "__main__":
    calistir()
