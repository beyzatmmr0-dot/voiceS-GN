$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$klasor = Join-Path $PSScriptRoot "video_ses"
New-Item -ItemType Directory -Force -Path $klasor | Out-Null
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$tr = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq "tr-TR" }
if ($tr) { $s.SelectVoice($tr[0].VoiceInfo.Name); Write-Host ("Turkce ses: " + $tr[0].VoiceInfo.Name) } else { Write-Host "UYARI: Turkce ses bulunamadi, varsayilan ses kullaniliyor." }
$s.Rate = 0
$satirlar = @(
  "VoiceSign, görsel işaret dilini sesli konuşmaya çeviren bir sistem.",
  "İşitme engelli bireyler, işaret dilini bilmeyen kişilerle çoğu zaman tercümansız anlaşamıyor.",
  "VoiceSign, sıradan bir web kamerasıyla yüzü, gövdeyi ve iki eli birlikte takip eder.",
  "Her işaret, otuz karelik bir klip olarak işlenir ve yapay zekâ modeli kelimeyi tanır.",
  "Tanınan kelimeler ekrana yazılır, sesli okunur ve cümleye dönüşür.",
  "Sistem şu an yirmi kelimeyi tanıyor. Hedefimiz, mobil uygulama ve geniş bir Türk İşaret Dili sözlüğü.",
  "VoiceSign. Hazırlayan: Beyza Tamer, Niksar Meslek Yüksekokulu."
)
for ($i = 0; $i -lt $satirlar.Count; $i++) {
  $dosya = Join-Path $klasor ("bolum{0}.wav" -f ($i + 1))
  $s.SetOutputToWaveFile($dosya)
  $s.Speak($satirlar[$i])
  Write-Host ("Hazir: " + $dosya)
}
$s.SetOutputToNull()
$s.Dispose()
Write-Host "Seslendirme tamam."
