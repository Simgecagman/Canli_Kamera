"""ornek/oda.mp4'ü çizer (20 sn, 640x480, 30 FPS). Kamerası olmayanlar için.

0-3 boş oda | 3-6 yürüyor | 6-8 duruyor | 8-10 el sallıyor | 10-17 kumaş | 17-20 çıkıyor
"""
from pathlib import Path

import cv2
import numpy as np

G, Y, FPS = 640, 480, 30


def oda():
    k = np.full((Y, G, 3), (195, 215, 230), np.uint8)                    # BGR
    cv2.rectangle(k, (0, 380), (G, Y), (70, 105, 150), -1)               # zemin
    cv2.rectangle(k, (50, 70), (180, 200), (250, 250, 250), -1)          # pencere
    cv2.rectangle(k, (60, 80), (170, 190), (225, 185, 130), -1)
    cv2.line(k, (115, 80), (115, 190), (250, 250, 250), 6)
    cv2.rectangle(k, (450, 190), (610, 200), (60, 85, 120), -1)          # raf
    for i, renk in enumerate([(60, 60, 180), (150, 90, 40), (60, 150, 200), (120, 60, 120)]):
        cv2.rectangle(k, (465 + i * 28, 135 + i * 5), (487 + i * 28, 190), renk, -1)
    cv2.rectangle(k, (550, 350), (600, 400), (60, 95, 190), -1)          # saksı
    cv2.ellipse(k, (575, 310), (16, 45), 0, 0, 360, (70, 160, 45), -1)   # kaktüs: yeşil!
    return k


def kisi(k, x, el=0.0, kumas=0.0):
    x = int(x)
    for dx in (-18, 18):
        cv2.line(k, (x + dx, 340), (x + dx, 440), (75, 55, 45), 24)
    cv2.ellipse(k, (x, 270), (50, 88), 0, 0, 360, (154, 79, 103), -1)
    cv2.line(k, (x - 40, 225), (x - 72, 300), (154, 79, 103), 20)
    ex, ey = (x + 80 + int(14 * np.sin(el)), 150) if el else (x + 72, 300)
    cv2.line(k, (x + 40, 225), (ex, ey), (154, 79, 103), 20)
    cv2.circle(k, (ex, ey), 12, (150, 185, 235), -1)
    cv2.circle(k, (x, 145), 40, (150, 185, 235), -1)
    cv2.ellipse(k, (x, 128), (42, 28), 0, 180, 360, (35, 45, 60), -1)
    for dx in (-14, 14):
        cv2.circle(k, (x + dx, 145), 4, (30, 30, 30), -1)
    cv2.ellipse(k, (x, 158), (14, 8), 0, 0, 180, (60, 60, 160), 2)
    if kumas > 0:                                                        # aşağıdan kalkar
        ust = int(400 - 230 * kumas)
        for sx in range(x - 90, x + 90):                                 # açık ve koyu katlar
            p = 0.8 + 0.2 * np.sin((sx - x) / 6)
            cv2.line(k, (sx, ust), (sx, 400), (int(62 * p), int(189 * p), int(21 * p)), 1)


def kare(t, bos):
    k = bos.copy()
    if 3 <= t < 6:
        kisi(k, np.interp(t, [3, 6], [-110, 310]))
    elif 6 <= t < 8:
        kisi(k, 310)
    elif 8 <= t < 10:
        kisi(k, 310, el=0.01 + 9 * (t - 8))
    elif 10 <= t < 17:
        kisi(k, 310, kumas=float(np.interp(t, [10, 12, 15.5, 17], [0, 1, 1, 0])))
    elif 17 <= t < 19.5:
        kisi(k, np.interp(t, [17, 19.5], [310, 760]))
    return k


if __name__ == "__main__":
    hedef = Path(__file__).with_name("oda.mp4")
    v = cv2.VideoWriter(str(hedef), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (G, Y))
    bos = oda()
    for i in range(20 * FPS):
        v.write(kare(i / FPS, bos))
    v.release()
    print(hedef.name, hedef.stat().st_size // 1024, "KB")
