"""Efektler. Tek kural: kare girer, AYNI BOYDA ve uint8 yeni bir kare çıkar.

t: program başlayalı geçen saniye (efekt zamanla değişsin diye).
Gelen kare değiştirilmez; hep yeni dizi üretilir.
"""
import cv2
import numpy as np

from src.core import islemler as F


def efektim(kare: np.ndarray, t: float) -> np.ndarray:
    """Neon: koyu zemin üstünde kenarlar parlar, renkleri zamanla döner.
    Foto Filtre'deki Sobel + pelerindeki ton çemberi."""
    guc = F.sobel(kare)[:, :, 0]
    parlak = np.clip(guc.astype(np.int16) * 3, 0, 255).astype(np.uint8)
    x = np.arange(kare.shape[1])
    ton = ((x / 4 + 40 * t) % 180).astype(np.uint8)            # soldan sağa gökkuşağı
    neon = np.empty_like(kare)
    neon[:, :, 0] = ton                                        # H
    neon[:, :, 1] = 255                                        # S
    neon[:, :, 2] = parlak                                     # V = kenar gücü
    neon = cv2.cvtColor(neon, cv2.COLOR_HSV2RGB)
    return np.maximum(neon, kare // 5)                         # oda hafifçe seçilsin


def popart(kare: np.ndarray, t: float) -> np.ndarray:
    """Yarıya küçült, dört kopyayı farklı renk sırasıyla diz."""
    k = kare[::2, ::2]
    ust = np.hstack([k, 255 - k])
    alt = np.hstack([k[:, :, [1, 2, 0]], k[:, :, [2, 0, 1]]])
    return np.vstack([ust, alt])


def ayna(kare: np.ndarray, t: float) -> np.ndarray:
    """Sol yarıyı ters çevirip sağ yarının üstüne koy."""
    sonuc = kare.copy()
    yari = kare.shape[1] // 2
    sonuc[:, -yari:] = kare[:, :yari][:, ::-1]
    return sonuc


def hayalet(kare: np.ndarray, t: float) -> np.ndarray:
    """Kırmızıyı sola, maviyi sağa kaydır."""
    r, g, b = kare[:, :, 0], kare[:, :, 1], kare[:, :, 2]
    return np.stack([np.roll(r, -10, axis=1), g, np.roll(b, 10, axis=1)], axis=2)


def piksel(kare: np.ndarray, t: float, boy: int = 16) -> np.ndarray:
    """Her 16 noktadan birini al, 16 kat büyüt."""
    yuk, gen = kare.shape[:2]
    return kare[::boy, ::boy].repeat(boy, axis=0).repeat(boy, axis=1)[:yuk, :gen]


def termal(kare: np.ndarray, t: float) -> np.ndarray:
    """Parlaklığa göre renk: koyu yerler mavi, açık yerler sarı."""
    g = F.gri(kare)[:, :, 0]
    r = np.interp(g, [0, 128, 255], [20, 220, 255])
    y = np.interp(g, [0, 128, 255], [10, 40, 235])
    m = np.interp(g, [0, 128, 255], [120, 90, 40])
    return np.stack([r, y, m], axis=2).astype(np.uint8)


def dalga(kare: np.ndarray, t: float) -> np.ndarray:
    """Her satırı sinüs kadar yana kaydır; t yüzünden dalga akar."""
    yuk, gen = kare.shape[:2]
    y = np.arange(yuk)
    kayma = (12 * np.sin(y / 25 + 4 * t)).astype(int)
    x = (np.arange(gen)[None, :] + kayma[:, None]) % gen
    return kare[y[:, None], x]


EFEKTLER = {
    "Neon": efektim,
    "Pop-art": popart,
    "Ayna yüz": ayna,
    "Hayalet": hayalet,
    "Piksel": piksel,
    "Termal": termal,
    "Dalga": dalga,
}
