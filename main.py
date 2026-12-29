"""Canlı Kamera: bütün adımlar tek pencerede.

    python main.py                            # kamera
    python main.py --kaynak ornek/oda.mp4     # kamerasız deneme

Tuşlar: 0-6 filtre | h hareket | b boş oda | r renk seç | p pelerin
        e sıradaki efekt | s fotoğraf kaydet | q çıkış
"""
import argparse
import time
from pathlib import Path

from adim2_filtreler import FILTRELER
from src.core import efektler as E
from src.core import islemler as F
from src.core.benim_efektim import EFEKTLER
from src.gui.kaynak import FpsSayaci, goster, kareler

KLASOR = Path("cekilenler")


class CanliKamera:
    """Hangi modda olduğumuzu ve modların hatırladıklarını tutar."""

    def __init__(self):
        self.mod = "filtre"
        self.filtre = "0"
        self.efekt = -1
        self.ton = 60
        self.arka_plan = None
        self.once = None
        self.alarm = E.Alarm()
        self.sayi = 0

    def tusla(self, tus: str, kare) -> None:
        if tus in FILTRELER:
            self.mod, self.filtre = "filtre", tus
        elif tus == "h":
            self.mod, self.once = "hareket", None
        elif tus == "p":
            self.mod = "pelerin"
        elif tus == "b":
            self.arka_plan = kare.copy()
        elif tus == "r":
            self.ton = E.orta_ton(kare)
        elif tus == "e":
            self.mod, self.efekt = "efekt", (self.efekt + 1) % len(EFEKTLER)

    def isle(self, kare, an: float):
        """Kareyi seçili moda göre işle: (yeni kare, yazı)."""
        return getattr(self, f"_{self.mod}")(kare, an)

    def _filtre(self, kare, an):
        ad, filtre = FILTRELER[self.filtre]
        return filtre(kare), ad

    def _efekt(self, kare, an):
        ad = list(EFEKTLER)[self.efekt]
        return EFEKTLER[ad](kare, an), ad

    def _hareket(self, kare, an):
        simdi = E.hazirla(kare)
        once, self.once = self.once, simdi
        if once is None:
            return kare, "Hareket"
        maske = E.hareket_maskesi(once, simdi)
        oran = E.hareket_orani(maske)
        if self.alarm.guncelle(oran, an):
            self.sayi += 1
            fotograf_kaydet(kare, "alarm")
        return E.cerceve_ciz(kare, E.hareket_kutusu(maske)), f"Hareket %{oran:.1f}  alarm: {self.sayi}"

    def _pelerin(self, kare, an):
        if self.arka_plan is None:
            return E.cerceve_ciz(kare, E.orta_kutu(kare)), f"ton {self.ton}  r: renk  b: boş oda"
        maske = E.temizle(E.renk_maskesi(kare, self.ton))
        return E.pelerin(kare, self.arka_plan, maske), f"Pelerin  ton {self.ton}"


def fotograf_kaydet(kare, ad: str) -> Path:
    KLASOR.mkdir(exist_ok=True)
    yol = KLASOR / f"{ad}_{time.strftime('%Y%m%d_%H%M%S')}.png"
    F.kaydet(kare, str(yol))
    return yol


def main():
    ap = argparse.ArgumentParser(description="Canlı kamera: filtre, hareket, pelerin, efekt")
    ap.add_argument("--kaynak", default="0", help="kamera numarası ya da video dosyası")
    a = ap.parse_args()
    kaynak = int(a.kaynak) if a.kaynak.isdigit() else a.kaynak

    uygulama = CanliKamera()
    fps = FpsSayaci()
    print(__doc__)
    try:
        for kare in kareler(kaynak):
            an = time.perf_counter()
            ekran, yazi = uygulama.isle(kare, an)
            tus = goster("Canli Kamera", E.yaz(ekran, f"{yazi}  {fps.tik(an):.0f} FPS"))
            if tus == "q":
                break
            if tus == "s":
                print("Kaydedildi:", fotograf_kaydet(ekran, "foto"))
            elif tus:
                uygulama.tusla(tus, kare)
    except RuntimeError as hata:
        raise SystemExit(str(hata)) from None


if __name__ == "__main__":
    main()
