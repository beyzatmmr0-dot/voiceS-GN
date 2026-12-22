# VoiceSign - Turkce sinirsel ses ile video seslendirmesi (Microsoft Edge TTS, internet gerekir)
import asyncio, os, edge_tts
SES = "tr-TR-EmelNeural"
satirlar = [
 "VoiceSign, görsel işaret dilini sesli konuşmaya çeviren bir sistem.",
 "İşitme engelli bireyler, işaret dilini bilmeyen kişilerle çoğu zaman tercümansız anlaşamıyor.",
 "VoiceSign, sıradan bir web kamerasıyla yüzü, gövdeyi ve iki eli birlikte takip eder.",
 "Her işaret, otuz karelik bir klip olarak işlenir ve yapay zekâ modeli kelimeyi tanır.",
 "Tanınan kelimeler ekrana yazılır, sesli okunur ve cümleye dönüşür.",
 "Sistem şu an yirmi kelimeyi tanıyor. Hedefimiz, mobil uygulama ve geniş bir Türk İşaret Dili sözlüğü.",
 "VoiceSign. Hazırlayan: Beyza Tamer, Niksar Meslek Yüksekokulu.",
]
async def main():
    klasor = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video_ses")
    os.makedirs(klasor, exist_ok=True)
    for i, metin in enumerate(satirlar, 1):
        yol = os.path.join(klasor, f"tr_bolum{i}.mp3")
        await edge_tts.Communicate(metin, SES).save(yol)
        print("Hazir:", yol)
    print("Turkce seslendirme tamam.")
asyncio.run(main())
