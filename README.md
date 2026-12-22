# VoiceSign: Görsel İşaret Dilini Sesli Konuşmaya Çeviren Sistem

VoiceSign, sıradan bir web kamerasıyla işaret yapan kişinin **yüzünü, gövdesini ve iki elini** takip eder, işareti yapay zekâ ile tanır ve kelimeyi **Türkçe sesle** okur. Art arda tanınan kelimeler ekranda cümleye dönüşür.

> Tokat Gaziosmanpaşa Üniversitesi · Niksar MYO · Bilgisayar Programcılığı
> Mesleki Çözümleme I (BP207) · Danışman: Öğr. Gör. Muhammet Esat Özdağ
> Hazırlayan: **Beyza Tamer** (254309055)

🎬 **Tanıtım videosu:** [VoiceSign_tanitim.mp4](VoiceSign_tanitim.mp4)
🖼️ **Afiş:** [VoiceSign_Afis.pdf](VoiceSign_Afis.pdf)

## Nasıl çalışır?

1. **Kamera**: Görüntü kare kare okunur (OpenCV).
2. **Nokta çıkarma**: MediaPipe Holistic ile yüz, gövde ve iki el noktalanır (her karede 1662 değer).
3. **Normalleştirme**: 30 karelik klip, omuz genişliğine göre ölçeklenir.
4. **Tanıma**: Lojistik regresyon modeli kelimeyi ve güven oranını bulur.
5. **Seslendirme**: Kelime ekrana yazılır ve Türkçe sesle okunur (Edge TTS, internet yoksa Windows sesi).

## Tanınan kelimeler (20)

Merhaba, Günaydın, Teşekkür ederim, Rica ederim, Lütfen, Özür dilerim, Evet, Hayır, Tamam, Anlamadım, Yardım, Görüşürüz, Ben, Sen, O, Biz, Siz, Onlar, Doktor, Hasta

Liste `kelimeler.txt` dosyasından okunur; yeni kelime eklemek için kayıt alıp modeli yeniden eğitmek yeterlidir.

## Kurulum ve kullanım (Windows)

| Dosya | Görevi |
|---|---|
| `1_KURULUM.bat` | Python 3.11 ve gerekli kütüphaneleri kurar |
| `2_CALISTIR.bat` | Kamera ve nokta takibi testi |
| `3_VERI_TOPLA.bat` | Her kelime için 20 kayıt toplar (O: otomatik kayıt, N/P: kelime değiştir) |
| `4_EGIT.bat` | Kayıtlarla modeli eğitir (`model.pkl`) |
| `5_TANI.bat` | Canlı tanıma ve seslendirme |

**Canlı tanıma tuşları:** `S` ses aç/kapat · `C` cümleyi temizle · `Enter` cümleyi sesli oku · `+`/`-` hassasiyet · `Q` çıkış

## Kullanılan teknolojiler

Python 3.11 · MediaPipe · OpenCV · NumPy · scikit-learn · Edge TTS (tr-TR) · Windows Speech

## Gelecek hedefleri

- Mobil uygulama
- Tek kelime yerine akıcı cümle çevirisi
- Sesten işarete çeviri
- Türk İşaret Dili'nden yüzlerce kelimelik sözlük
