"""Adım 1: Kamerayı aç. Kare oku, göster, tuşa bak, başa dön. Çıkış: q"""
import cv2

KAYNAK = 0          # kamera yoksa: "ornek/oda.mp4"

kamera = cv2.VideoCapture(KAYNAK)
while True:
    tamam, kare = kamera.read()
    if not tamam:                               # kare gelmedi: kamera koptu / video bitti
        break
    cv2.imshow("Kamera", kare)
    if cv2.waitKey(1) & 0xFF == ord("q"):       # pencereye 1 ms ver, tuşu oku
        break
kamera.release()
cv2.destroyAllWindows()
