# VoiceSign - 3. Gün: Modeli eğitme
# "veri" klasöründeki kayıtlarını okur, her işaretten özellikler çıkarır ve
# bir yapay zekâ modeli (lojistik regresyon) eğitir. Sonuç "model.pkl" dosyasına kaydedilir.
# Canlı tanıma programı (tani.py) bu dosyayı kullanır.

import os
import sys
import numpy as np

VERI_KLASORU = "veri"
KELIME_DOSYASI = "kelimeler.txt"
MODEL_DOSYASI = "model.pkl"
EN_AZ_ORNEK = 5           # bir kelimenin modele girmesi için gereken en az örnek
ZAMAN_PARCA = 10          # 30 kare -> 10 parçaya ortalanır (hıza karşı daha dayanıklı)

TR_HARF = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")

# Kayıt dosyasındaki sayıların yerleşimi (veri_topla.py ile aynı):
#   vücut 33x4 | yüz 468x3 | sol el 21x3 | sağ el 21x3   = 1662
VUCUT_SON = 33 * 4
YUZ_SON = VUCUT_SON + 468 * 3
SOL_SON = YUZ_SON + 21 * 3
UST_GOVDE = 25            # vücudun ilk 25 noktası (bel üstü); bacaklar işaret için gereksiz


def ascii_yap(metin):
    return metin.translate(TR_HARF).upper().replace(" ", "_")


def kelimeleri_oku():
    """kelimeler.txt -> [(KLASOR_ADI, 'Türkçe yazılış'), ...]"""
    kelimeler = []
    with open(KELIME_DOSYASI, encoding="utf-8") as f:
        for satir in f:
            satir = satir.strip()
            if satir and not satir.startswith("#"):
                kelimeler.append((ascii_yap(satir), satir))
    return kelimeler


def _el(el, merkez, olcek):
    """Bir elin hem vücuda göre konumunu hem de kendi şeklini verir."""
    if not el.any():                       # el görünmüyorsa hepsi sıfır
        return np.zeros(21 * 3 * 2)
    konum = (el - merkez) / olcek
    sekil = (el - el[0]) / olcek           # bileğe göre parmak şekli
    return np.concatenate([konum.flatten(), sekil.flatten()])


def kare_ozelligi(kare):
    """Tek bir karenin 1662 sayısını, kişinin kameraya uzaklığından ve
    kadrajdaki yerinden bağımsız hâle getirir."""
    vucut = kare[:VUCUT_SON].reshape(33, 4)[:UST_GOVDE, :3]
    sol = kare[YUZ_SON:SOL_SON].reshape(21, 3)
    sag = kare[SOL_SON:].reshape(21, 3)

    if vucut.any():
        omuz_sol, omuz_sag = vucut[11], vucut[12]
        merkez = (omuz_sol + omuz_sag) / 2
        olcek = max(np.linalg.norm(omuz_sol[:2] - omuz_sag[:2]), 1e-3)
        govde = ((vucut - merkez) / olcek).flatten()
    else:
        merkez, olcek = np.array([0.5, 0.5, 0.0]), 0.25
        govde = np.zeros(UST_GOVDE * 3)

    return np.concatenate([
        govde,
        _el(sol, merkez, olcek),
        _el(sag, merkez, olcek),
        [float(sol.any()), float(sag.any())],
    ])


def ozellik(klip):
    """30 karelik bir klibi tek bir özellik dizisine çevirir."""
    kareler = np.array([kare_ozelligi(k) for k in klip])
    parcalar = np.array_split(kareler, ZAMAN_PARCA)
    return np.concatenate([p.mean(axis=0) for p in parcalar])


def veriyi_yukle(kelimeler):
    X, y, kullanilan = [], [], []
    for klasor, yazilis in kelimeler:
        yol = os.path.join(VERI_KLASORU, klasor)
        dosyalar = sorted(d for d in os.listdir(yol) if d.endswith(".npy")) if os.path.isdir(yol) else []
        if len(dosyalar) < EN_AZ_ORNEK:
            print(f"  ATLANDI  {yazilis:<14} {len(dosyalar)} örnek (en az {EN_AZ_ORNEK} gerekli)")
            continue
        for d in dosyalar:
            X.append(ozellik(np.load(os.path.join(yol, d))))
            y.append(klasor)
        kullanilan.append((klasor, yazilis))
        print(f"  OK       {yazilis:<14} {len(dosyalar)} örnek")
    return np.array(X), np.array(y), kullanilan


def main():
    try:
        import joblib
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import cross_val_score, StratifiedKFold
    except ImportError:
        print("scikit-learn yüklü değil. '4_EGIT.bat' dosyasıyla çalıştır, o otomatik yükler.")
        sys.exit(1)

    print("=== Veriler okunuyor ===")
    X, y, kullanilan = veriyi_yukle(kelimeleri_oku())
    if len(kullanilan) < 2:
        print("\nEn az 2 kelimenin kaydı olmalı. Önce 3_VERI_TOPLA.bat ile kayıt yap.")
        sys.exit(1)

    model = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=3000))

    # Doğruluk testi: verinin bir kısmıyla eğit, kalanıyla sına (5 kez)
    en_az = min(int((y == k).sum()) for k, _ in kullanilan)
    kat = max(2, min(5, en_az))
    skor = cross_val_score(model, X, y, cv=StratifiedKFold(kat, shuffle=True, random_state=0))
    print(f"\nTahmini doğruluk: %{skor.mean() * 100:.0f}  (görmediği örneklerde)")

    model.fit(X, y)
    joblib.dump({"model": model, "kelimeler": kullanilan}, MODEL_DOSYASI)
    print(f"Model kaydedildi: {MODEL_DOSYASI}")
    print("Şimdi '5_TANI.bat' ile canlı tanımayı başlatabilirsin.")


if __name__ == "__main__":
    main()
