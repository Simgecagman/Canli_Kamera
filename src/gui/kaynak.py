"""ARAYÜZ: kareleri veren üreteç, pencere ve tuşlar.

OpenCV renkleri BGR verir. Çeviri YALNIZ bu dosyada yapılır; projenin geri kalanı RGB görür.
"""
import time
from collections import deque

import cv2


def kareler(kaynak=0, tekrar=True):
    """Kameradan (0, 1...) ya da videodan (dosya yolu) RGB kareleri tek tek ver.

    Video gerçek hızında oynar, bitince başa sarar (tekrar=True). finally sayesinde
    döngüden nasıl çıkılırsa çıkılsın kamera bırakılır."""
    kamera = cv2.VideoCapture(kaynak)
    try:
        if not kamera.isOpened():
            raise RuntimeError(f"Kaynak açılamadı: {kaynak!r}. Kamerayı kullanan programları kapat "
                               'ya da "ornek/oda.mp4" ile dene.')
        video = isinstance(kaynak, str)
        sure = 1 / (kamera.get(cv2.CAP_PROP_FPS) or 30) if video else 0
        sonraki = time.perf_counter()
        okunan = 0
        while True:
            tamam, bgr = kamera.read()
            if not tamam:
                if video and tekrar and okunan:
                    kamera.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    okunan = 0
                    continue
                break
            okunan += 1
            if video:
                simdi = time.perf_counter()
                if sonraki > simdi:
                    time.sleep(sonraki - simdi)
                sonraki = max(sonraki, simdi) + sure
            yield cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    finally:
        kamera.release()


def goster(pencere: str, kare) -> str:
    """Kareyi göster, basılan tuşu harf olarak döndür ("" = tuş yok).
    Pencere çarpıdan kapatılırsa "q" döner."""
    cv2.imshow(pencere, cv2.cvtColor(kare, cv2.COLOR_RGB2BGR))
    kod = cv2.waitKey(1)
    if cv2.getWindowProperty(pencere, cv2.WND_PROP_VISIBLE) < 1:
        return "q"
    return "" if kod == -1 else chr(kod & 0xFF).lower()


class FpsSayaci:
    """Son karelerin zamanlarından saniyedeki kare sayısı."""

    def __init__(self, pencere: int = 30):
        self.zamanlar = deque(maxlen=pencere)

    def tik(self, an: float) -> float:
        self.zamanlar.append(an)
        gecen = self.zamanlar[-1] - self.zamanlar[0]
        return (len(self.zamanlar) - 1) / gecen if gecen > 0 else 0.0
