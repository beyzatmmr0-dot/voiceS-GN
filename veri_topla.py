# VoiceSign - 2. Gün: İşaret verisi toplama
# Her kelime için kameradan kısa "klipler" kaydeder. Her klip 30 karedir ve her
# karede yüz + vücut + iki elin nokta koordinatları tutulur (1662 sayı).
# Kaydedilen dosyalar:  veri/<KELIME>/<numara>.npy   (boyut: 30 x 1662)
#
# Tuşlar (kamera penceresinde):
#   BOSLUK : seçili kelime için 1 örnek kaydet
#   O      : otomatik mod - hedef sayıya ulaşana kadar arka arkaya kaydet
#   N / P  : sonraki / önceki kelime
#   Q      : çıkış

import os
import time
import cv2
import numpy as np
import mediapipe as mp

KARE_SAYISI = 30          # bir işaret kaç kare sürsün (~1-1,5 saniye)
ORNEK_HEDEF = 20          # her kelime için kaç örnek toplansın
GERI_SAYIM = 2.0          # kayıttan önce bekleme (saniye)
VERI_KLASORU = "veri"
KELIME_DOSYASI = "kelimeler.txt"

mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils
mp_styles = mp.solutions.drawing_styles

TR_HARF = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def ascii_yap(metin):
    """OpenCV Türkçe harf çizemez, klasör adları da sorun çıkarmasın diye."""
    return metin.translate(TR_HARF).upper().replace(" ", "_")


def kelimeleri_oku():
    if not os.path.exists(KELIME_DOSYASI):
        print(f"'{KELIME_DOSYASI}' bulunamadı!")
        raise SystemExit
    kelimeler = []
    with open(KELIME_DOSYASI, encoding="utf-8") as f:
        for satir in f:
            satir = satir.strip()
            if satir and not satir.startswith("#"):
                kelimeler.append(ascii_yap(satir))
    if not kelimeler:
        print("kelimeler.txt boş. İçine her satıra bir kelime yaz.")
        raise SystemExit
    return kelimeler


def ornek_sayisi(kelime):
    klasor = os.path.join(VERI_KLASORU, kelime)
    if not os.path.isdir(klasor):
        return 0
    return len([d for d in os.listdir(klasor) if d.endswith(".npy")])


def kaydet(kelime, klip):
    klasor = os.path.join(VERI_KLASORU, kelime)
    os.makedirs(klasor, exist_ok=True)
    n = 0
    while os.path.exists(os.path.join(klasor, f"{n}.npy")):
        n += 1
    np.save(os.path.join(klasor, f"{n}.npy"), np.array(klip, dtype=np.float32))


def noktalari_cikar(sonuc):
    """Bir karedeki tüm noktaları tek bir sayı dizisine çevirir (1662 sayı).
    Görünmeyen parça (ör. kadrajda olmayan el) sıfırlarla doldurulur."""
    if sonuc.pose_landmarks:
        vucut = np.array([[p.x, p.y, p.z, p.visibility]
                          for p in sonuc.pose_landmarks.landmark]).flatten()
    else:
        vucut = np.zeros(33 * 4)
    if sonuc.face_landmarks:
        yuz = np.array([[p.x, p.y, p.z]
                        for p in sonuc.face_landmarks.landmark]).flatten()[:468 * 3]
    else:
        yuz = np.zeros(468 * 3)
    if sonuc.left_hand_landmarks:
        sol = np.array([[p.x, p.y, p.z]
                        for p in sonuc.left_hand_landmarks.landmark]).flatten()
    else:
        sol = np.zeros(21 * 3)
    if sonuc.right_hand_landmarks:
        sag = np.array([[p.x, p.y, p.z]
                        for p in sonuc.right_hand_landmarks.landmark]).flatten()
    else:
        sag = np.zeros(21 * 3)
    return np.concatenate([vucut, yuz, sol, sag])


def ciz(kare, sonuc):
    if sonuc.face_landmarks:
        mp_drawing.draw_landmarks(
            kare, sonuc.face_landmarks, mp_holistic.FACEMESH_CONTOURS,
            landmark_drawing_spec=None,
            connection_drawing_spec=mp_styles.get_default_face_mesh_contours_style())
    if sonuc.pose_landmarks:
        mp_drawing.draw_landmarks(
            kare, sonuc.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
            landmark_drawing_spec=mp_styles.get_default_pose_landmarks_style())
    for el in (sonuc.left_hand_landmarks, sonuc.right_hand_landmarks):
        if el:
            mp_drawing.draw_landmarks(
                kare, el, mp_holistic.HAND_CONNECTIONS,
                mp_styles.get_default_hand_landmarks_style(),
                mp_styles.get_default_hand_connections_style())


def yaz(kare, metin, y, renk=(255, 255, 255), boyut=0.7, kalinlik=2):
    cv2.putText(kare, metin, (10, y), cv2.FONT_HERSHEY_SIMPLEX, boyut, (0, 0, 0), kalinlik + 3)
    cv2.putText(kare, metin, (10, y), cv2.FONT_HERSHEY_SIMPLEX, boyut, renk, kalinlik)


def main():
    kelimeler = kelimeleri_oku()
    secili = 0
    durum = "bekle"            # bekle / geri_sayim / kayit
    otomatik = False
    geri_sayim_basi = 0.0
    klip = []
    el_gorulen_kare = 0
    mesaj, mesaj_zamani = "", 0.0

    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("Kamera açılamadı! Başka bir program kamerayı kullanıyor olabilir.")
        raise SystemExit

    with mp_holistic.Holistic(min_detection_confidence=0.5,
                              min_tracking_confidence=0.5) as holistic:
        while True:
            basarili, kare = kamera.read()
            if not basarili:
                print("Kameradan görüntü alınamadı.")
                break
            kare = cv2.flip(kare, 1)
            sonuc = holistic.process(cv2.cvtColor(kare, cv2.COLOR_BGR2RGB))
            ciz(kare, sonuc)

            kelime = kelimeler[secili]
            sayi = ornek_sayisi(kelime)
            simdi = time.time()

            # --- Durum makinesi ---
            if durum == "geri_sayim":
                kalan = GERI_SAYIM - (simdi - geri_sayim_basi)
                if kalan <= 0:
                    durum, klip, el_gorulen_kare = "kayit", [], 0
                else:
                    cv2.putText(kare, f"{kalan:.1f}", (kare.shape[1] // 2 - 60, kare.shape[0] // 2),
                                cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 200, 255), 6)
            if durum == "kayit":
                klip.append(noktalari_cikar(sonuc))
                if sonuc.left_hand_landmarks or sonuc.right_hand_landmarks:
                    el_gorulen_kare += 1
                cv2.circle(kare, (kare.shape[1] - 30, 30), 15, (0, 0, 255), -1)
                yaz(kare, f"KAYIT {len(klip)}/{KARE_SAYISI}", 140, (0, 0, 255))
                if len(klip) >= KARE_SAYISI:
                    # BOS sınıfı hariç: karelerin en az yarısında el görünmeli
                    if kelime != "BOS" and el_gorulen_kare < KARE_SAYISI // 2:
                        mesaj = "El gorunmedi, ornek kaydedilmedi. Tekrar dene."
                    else:
                        kaydet(kelime, klip)
                        sayi += 1
                        mesaj = f"Kaydedildi: {kelime} #{sayi}"
                    mesaj_zamani = simdi
                    if otomatik and sayi < ORNEK_HEDEF:
                        durum, geri_sayim_basi = "geri_sayim", simdi
                    else:
                        if otomatik and sayi >= ORNEK_HEDEF:
                            mesaj = f"{kelime} tamam! N ile sonraki kelimeye gec."
                        otomatik = False
                        durum = "bekle"

            # --- Bilgi yazıları ---
            renk = (0, 255, 0) if sayi >= ORNEK_HEDEF else (0, 220, 255)
            yaz(kare, f"Kelime ({secili + 1}/{len(kelimeler)}): {kelime}", 30, (255, 255, 0), 0.9)
            yaz(kare, f"Ornek: {sayi}/{ORNEK_HEDEF}", 65, renk)
            yaz(kare, "BOSLUK: kaydet  O: otomatik  N/P: kelime  Q: cikis", 100, boyut=0.55, kalinlik=1)
            if otomatik:
                yaz(kare, "OTOMATIK MOD", 175, (0, 0, 255), 0.6)
            if mesaj and simdi - mesaj_zamani < 2.5:
                yaz(kare, mesaj, kare.shape[0] - 20, (0, 255, 0), 0.65)

            cv2.imshow("VoiceSign - Veri Toplama", kare)
            tus = cv2.waitKey(1) & 0xFF
            if tus in (ord('q'), ord('Q')):
                break
            if durum == "bekle":
                if tus == ord(' '):
                    durum, geri_sayim_basi = "geri_sayim", simdi
                elif tus in (ord('o'), ord('O')):
                    otomatik = True
                    durum, geri_sayim_basi = "geri_sayim", simdi
                elif tus in (ord('n'), ord('N')):
                    secili = (secili + 1) % len(kelimeler)
                elif tus in (ord('p'), ord('P')):
                    secili = (secili - 1) % len(kelimeler)
            elif tus in (ord('o'), ord('O')) and otomatik:
                otomatik = False           # otomatik modu durdur (o anki örnek bitsin)

    kamera.release()
    cv2.destroyAllWindows()

    print("\n=== Toplanan veri ===")
    for k in kelimeler:
        print(f"  {k:<15} {ornek_sayisi(k)} örnek")


if __name__ == "__main__":
    main()
