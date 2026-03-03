# Brave Bonus Kod Otomasyonu (Python)

Bu script, Telegram'dan kopyaladığınız bonus kodunu Brave'de açık sekmelere otomatik olarak yazar ve **"Bonusu Al"** butonuna basar.

## 1) Kurulum

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install selenium pyperclip
```

> Not: ChromeDriver sürümünüz Brave/Chromium sürümünüzle uyumlu olmalı.

## 2) Brave'i remote debugging ile başlat

Linux:

```bash
brave-browser --remote-debugging-port=9222
```

Windows (örnek):

```powershell
"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" --remote-debugging-port=9222
```

## 3) Script'i çalıştır

```bash
python3 bonus_otomasyon.py
```

Telegram'dan kodu kopyaladığınız anda script uygun sekmelerde:

1. Bonus kod alanını bulur,
2. Kodu yazar,
3. "Bonusu Al" metni geçen butona tıklar.

## Gelişmiş kullanım

Eğer site yapınız farklıysa selector verebilirsiniz:

```bash
python3 bonus_otomasyon.py \
  --input-selector "input[name='bonusCode']" \
  --button-selector "button.btn.btn-primary"
```

## Uyarı

- Script, panodaki (clipboard) değişiklikleri sürekli izler.
- Kısa veya alfanümerik olmayan metinleri kod saymaz.
- Otomasyon kullanımı, ilgili sitenin kullanım koşullarına uygun olmalıdır.
