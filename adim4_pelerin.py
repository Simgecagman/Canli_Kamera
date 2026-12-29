"""Adım 4: Görünmezlik pelerini. Tuşlar: r kumaşın rengini öğren, b boş odayı çek, q çıkış"""
from src.core import efektler as E
from src.gui.kaynak import goster, kareler

KAYNAK = 0          # kamera yoksa: "ornek/oda.mp4" (ilk 3 saniyede b'ye bas)


def calistir():
    ton = 60                                    # yeşil; r tuşu gerçek kumaştan ölçer
    arka_plan = None
    for kare in kareler(KAYNAK):
        if arka_plan is None:
            ekran = E.cerceve_ciz(kare, E.orta_kutu(kare))
            ekran = E.yaz(ekran, f"ton {ton}   r: renk   b: boş oda")
        else:
            maske = E.temizle(E.renk_maskesi(kare, ton))
            ekran = E.yaz(E.pelerin(kare, arka_plan, maske), f"Pelerin   ton {ton}")
        tus = goster("Pelerin", ekran)
        if tus == "q":
            break
        if tus == "r":
            ton = E.orta_ton(kare)
        if tus == "b":                          # ilk b çeker, ikinci b baştan başlatır
            arka_plan = kare.copy() if arka_plan is None else None


if __name__ == "__main__":
    calistir()
