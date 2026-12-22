# VoiceSign - 4. Gün: Canlı tanıma
# Kameradan işaretini izler, eğitilmiş modelle (model.pkl) hangi kelime olduğunu
# bulur, ekrana yazar ve sesli okur.
#
# Tuşlar (kamera penceresinde):
#   S : sesi aç / kapat
#   C : alttaki cümleyi temizle
#   ENTER : alttaki cümlenin tamamını sesli oku
#   + / - : hassasiyeti azalt / artır (eşik değeri)
#   Q : çıkış

import os
import subprocess
import sys
import time
from collections import deque

import cv2
import numpy as np

from egit import ozellik, MODEL_DOSYASI
from veri_topla import mp_holistic, ciz, noktalari_cikar, yaz, ascii_yap, KARE_SAYISI

ESIK = 0.70               # model en az bu kadar eminse kabul et (+ / - ile canlı ayarlanır)
ART_ARDA = 4              # aynı kelime art arda kaç kez bulunursa kabul edilsin
KONTROL_ARALIGI = 3       # kaç karede bir tahmin yapılsın
BEKLEME = 2.0             # bir kelime söylendikten sonra bekleme (saniye)
EL_ORANI = 1 / 2          # son 30 karenin en az bu kadarında el görünmeli
SUSKUN_SINIF = "DIGER"    # bu sınıf tanınınca program sessiz kalır

SOL_EL = slice(1536, 1599)
SAG_EL = slice(1599, 1662)


def tr_kucuk(metin):
    return metin.replace("I", "ı").replace("İ", "i").lower()


TR_SES = "tr-TR-EmelNeural"                 # Microsoft'un dogal Turkce sesi (internet gerekir)
SES_KLASORU = "sesler"


def _ses_dosyasi(metin):
    import hashlib
    return os.path.join(SES_KLASORU, hashlib.md5(f"{TR_SES}|{metin}".encode("utf-8")).hexdigest() + ".mp3")


def _turkce_mp3(metin):
    """Metnin Turkce ses dosyasini (gerekirse) olusturur; olmazsa None doner."""
    yol = _ses_dosyasi(metin)
    if os.path.exists(yol) and os.path.getsize(yol) > 0:
        return yol
    try:
        import asyncio, edge_tts
        os.makedirs(SES_KLASORU, exist_ok=True)
        asyncio.run(edge_tts.Communicate(metin, TR_SES).save(yol))
        return yol
    except Exception as hata:
        print("Turkce ses olusturulamadi (internet?):", hata)
        if os.path.exists(yol):
            os.remove(yol)
        return None


def _windows_sesi(metin):
    """Yedek: Windows'un kendi ses motoru."""
    metin = metin.replace("'", "''")
    komut = (
        "Add-Type -AssemblyName System.Speech;"
        "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        "$v=$s.GetInstalledVoices()|?{$_.VoiceInfo.Culture.Name -eq 'tr-TR'};"
        "if($v){$s.SelectVoice($v[0].VoiceInfo.Name)};"
        f"$s.Speak('{metin}')"
    )
    subprocess.Popen(["powershell", "-NoProfile", "-Command", komut],
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def _mp3_cal(yol):
    yol = os.path.abspath(yol).replace("'", "''")
    komut = (
        "Add-Type -AssemblyName PresentationCore;"
        "$p=New-Object System.Windows.Media.MediaPlayer;"
        f"$p.Open([uri]'{yol}');"
        "$i=0;while(-not $p.NaturalDuration.HasTimeSpan -and $i -lt 60){Start-Sleep -Milliseconds 50;$i++};"
        "$p.Play();"
        "$ms=3000;if($p.NaturalDuration.HasTimeSpan){$ms=[int]$p.NaturalDuration.TimeSpan.TotalMilliseconds+300};"
        "Start-Sleep -Milliseconds $ms;$p.Close()"
    )
    subprocess.Popen(["powershell", "-NoProfile", "-Command", komut],
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def seslendir(metin):
    """Metni Turkce sesle okur. Kamera donmasin diye arka planda calisir."""
    if os.name != "nt":
        return
    import threading

    def is_():
        yol = _turkce_mp3(metin)
        if yol:
            _mp3_cal(yol)
        else:
            _windows_sesi(metin)
    threading.Thread(target=is_, daemon=True).start()


def sesleri_hazirla(kelimeler):
    """Tum kelimelerin sesini onceden indirir; boylece tanininca aninda okunur."""
    import threading
    threading.Thread(target=lambda: [_turkce_mp3(k) for k in kelimeler], daemon=True).start()


def main():
    global ESIK
    if not os.path.exists(MODEL_DOSYASI):
        print("model.pkl bulunamadı. Önce '4_EGIT.bat' ile modeli eğit.")
        sys.exit(1)
    import joblib
    paket = joblib.load(MODEL_DOSYASI)
    model = paket["model"]
    yazilis = dict(paket["kelimeler"])          # TESEKKURLER -> TEŞEKKÜRLER
    print("Tanınan kelimeler:", ", ".join(yazilis.values()))
    sesleri_hazirla(list(yazilis.values()))

    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("Kamera açılamadı! Başka bir program kamerayı kullanıyor olabilir.")
        sys.exit(1)

    tampon = deque(maxlen=KARE_SAYISI)          # son 30 karenin noktaları
    son_tahminler = deque(maxlen=ART_ARDA)
    cumle = []
    cumle_tr = []                               # sesli okuma için Türkçe hâlleri
    okuma_zamani = 0.0
    ses_acik = True
    son_kabul = 0.0
    sayac = 0
    anlik, anlik_guven = "", 0.0
    buyuk_yazi, buyuk_zaman = "", 0.0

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
            tampon.append(noktalari_cikar(sonuc))
            simdi = time.time()
            sayac += 1

            klip = np.array(tampon)
            el_kare = int((klip[:, SOL_EL].any(axis=1) | klip[:, SAG_EL].any(axis=1)).sum())
            hazir = len(tampon) == KARE_SAYISI and simdi - son_kabul > BEKLEME

            if hazir and sayac % KONTROL_ARALIGI == 0:
                if el_kare >= KARE_SAYISI * EL_ORANI:
                    olasilik = model.predict_proba([ozellik(klip)])[0]
                    i = int(np.argmax(olasilik))
                    anlik, anlik_guven = model.classes_[i], float(olasilik[i])
                    son_tahminler.append(anlik if anlik_guven >= ESIK else None)
                    if anlik == SUSKUN_SINIF:
                        son_tahminler.clear()      # anlamsız hareket: hiçbir şey söyleme
                    elif (len(son_tahminler) == ART_ARDA and son_tahminler[0] is not None
                            and len(set(son_tahminler)) == 1):
                        kelime = yazilis.get(anlik, anlik)
                        cumle = (cumle + [ascii_yap(kelime).replace('_', ' ')])[-5:]
                        cumle_tr = (cumle_tr + [kelime])[-5:]
                        buyuk_yazi, buyuk_zaman = ascii_yap(kelime).replace('_', ' '), simdi
                        print("Tanındı:", kelime, f"(%{anlik_guven * 100:.0f})")
                        if ses_acik:
                            seslendir(kelime)
                        son_kabul = simdi
                        son_tahminler.clear()
                        tampon.clear()
                else:
                    anlik, anlik_guven = "", 0.0
                    son_tahminler.clear()

            # --- Ekran ---
            g, y = kare.shape[1], kare.shape[0]
            yaz(kare, "VoiceSign - Canli Tanima", 30, (255, 255, 0), 0.8)
            yaz(kare, f"Ses: {'ACIK' if ses_acik else 'KAPALI'}  Esik: %{ESIK * 100:.0f}   S: ses  C: temizle  ENTER: cumleyi oku  +/-: esik  Q: cikis",
                60, boyut=0.5, kalinlik=1)
            if el_kare < KARE_SAYISI * EL_ORANI:
                yaz(kare, "Isaret bekleniyor (elini goster)", 90, (180, 180, 180), 0.6)
            elif anlik:
                renk = (0, 255, 0) if anlik_guven >= ESIK else (0, 200, 255)
                if anlik == SUSKUN_SINIF:
                    renk = (160, 160, 160)
                yaz(kare, f"Tahmin: {anlik.replace('_', ' ')} %{anlik_guven * 100:.0f}", 90, renk, 0.6)
                cv2.rectangle(kare, (10, 100), (10 + int(200 * anlik_guven), 112), renk, -1)

            if buyuk_yazi and simdi - buyuk_zaman < 2.0:
                boyut = cv2.getTextSize(buyuk_yazi, cv2.FONT_HERSHEY_SIMPLEX, 2, 5)[0]
                x = (g - boyut[0]) // 2
                cv2.putText(kare, buyuk_yazi, (x, y // 2), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 10)
                cv2.putText(kare, buyuk_yazi, (x, y // 2), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 5)

            cv2.rectangle(kare, (0, y - 45), (g, y), (40, 40, 40), -1)
            if simdi - okuma_zamani < 2.5:
                yaz(kare, "Cumle sesli okunuyor...", y - 60, (0, 255, 255), 0.6)
            cv2.putText(kare, " ".join(cumle), (10, y - 15), cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (255, 255, 255), 2)

            cv2.imshow("VoiceSign - Canli Tanima", kare)
            tus = cv2.waitKey(1) & 0xFF
            if tus in (ord('q'), ord('Q')):
                break
            if tus in (ord('s'), ord('S')):
                ses_acik = not ses_acik
            if tus in (ord('c'), ord('C')):
                cumle, cumle_tr = [], []
            if tus in (13, 10) and cumle_tr:
                metin = " ".join(tr_kucuk(k) for k in cumle_tr)
                metin = metin[0].upper() + metin[1:] + "."
                print("Cümle:", metin)
                seslendir(metin)
                okuma_zamani = simdi
            if tus in (ord('+'), ord('=')):
                ESIK = min(0.99, ESIK + 0.05)
            if tus in (ord('-'), ord('_')):
                ESIK = max(0.50, ESIK - 0.05)

    kamera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
