# VoiceSign - 1. Gün: Kamerada yüz, vücut ve el noktalarını görme
# Çalıştırma:  python kamera_test.py      Çıkış: Q tuşu

import time
import cv2
import mediapipe as mp

mp_holistic = mp.solutions.holistic      # yüz + vücut + iki el birlikte
mp_drawing = mp.solutions.drawing_utils
mp_styles = mp.solutions.drawing_styles

kamera = cv2.VideoCapture(0)             # 0 = bilgisayarın kendi kamerası
if not kamera.isOpened():
    print("Kamera açılamadı! Başka bir program kamerayı kullanıyor olabilir.")
    raise SystemExit

onceki_zaman = time.time()

with mp_holistic.Holistic(min_detection_confidence=0.5,
                          min_tracking_confidence=0.5) as holistic:
    while True:
        basarili, kare = kamera.read()
        if not basarili:
            print("Kameradan görüntü alınamadı.")
            break

        kare = cv2.flip(kare, 1)                        # ayna görüntüsü
        rgb = cv2.cvtColor(kare, cv2.COLOR_BGR2RGB)     # MediaPipe RGB ister
        sonuc = holistic.process(rgb)

        # Yüz çizgileri
        if sonuc.face_landmarks:
            mp_drawing.draw_landmarks(
                kare, sonuc.face_landmarks, mp_holistic.FACEMESH_CONTOURS,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp_styles.get_default_face_mesh_contours_style())

        # Vücut (omuz, dirsek, bilek...)
        if sonuc.pose_landmarks:
            mp_drawing.draw_landmarks(
                kare, sonuc.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
                landmark_drawing_spec=mp_styles.get_default_pose_landmarks_style())

        # Eller (her elde 21 nokta)
        el_sayisi = 0
        for el in (sonuc.left_hand_landmarks, sonuc.right_hand_landmarks):
            if el:
                el_sayisi += 1
                mp_drawing.draw_landmarks(
                    kare, el, mp_holistic.HAND_CONNECTIONS,
                    mp_styles.get_default_hand_landmarks_style(),
                    mp_styles.get_default_hand_connections_style())

        # Ekrana bilgi yaz
        simdi = time.time()
        fps = 1 / max(simdi - onceki_zaman, 1e-6)
        onceki_zaman = simdi
        cv2.putText(kare, f"FPS: {fps:.0f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(kare, f"Gorulen el: {el_sayisi}", (10, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 200, 0), 2)
        cv2.putText(kare, "Cikis: Q", (10, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        cv2.imshow("VoiceSign - Kamera Testi", kare)
        if cv2.waitKey(1) & 0xFF in (ord('q'), ord('Q')):
            break

kamera.release()
cv2.destroyAllWindows()
