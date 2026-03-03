#!/usr/bin/env python3
"""Telegram'dan kopyalanan bonus kodunu açık Brave sekmelerine otomatik yazar.

Kurulum özeti:
1) Brave'i uzaktan hata ayıklama ile başlatın.
2) Script'i çalıştırın.
3) Telegram'dan kodu kopyaladığınız anda script tüm uygun sekmelerde
   bonus kodu alanını doldurur ve "Bonusu Al" butonuna tıklar.
"""

from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from typing import Iterable

import pyperclip
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from selenium.webdriver.common.by import By


DEFAULT_INPUT_SELECTOR = "input[placeholder*='Bonus kodunuzu']"
DEFAULT_BUTTON_SELECTOR = "button"


@dataclass
class Config:
    debug_address: str
    min_code_length: int
    poll_seconds: float
    input_selector: str
    button_selector: str


def connect_driver(debug_address: str) -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    options.debugger_address = debug_address
    return webdriver.Chrome(options=options)


def iter_handles(driver: webdriver.Chrome) -> Iterable[str]:
    for handle in driver.window_handles:
        yield handle


def write_bonus_code(
    driver: webdriver.Chrome,
    code: str,
    input_selector: str,
    button_selector: str,
) -> tuple[int, int]:
    success = 0
    skipped = 0

    for handle in iter_handles(driver):
        driver.switch_to.window(handle)

        try:
            input_el = driver.find_element(By.CSS_SELECTOR, input_selector)
        except NoSuchElementException:
            skipped += 1
            continue

        input_el.clear()
        input_el.send_keys(code)

        clicked = False
        for btn in driver.find_elements(By.CSS_SELECTOR, button_selector):
            if "bonus" in btn.text.lower() and "al" in btn.text.lower():
                btn.click()
                clicked = True
                break

        if clicked:
            success += 1
        else:
            skipped += 1

    return success, skipped


def valid_code(value: str, min_len: int) -> bool:
    value = value.strip()
    if len(value) < min_len:
        return False
    return value.replace("-", "").isalnum()


def run(config: Config) -> None:
    last = ""

    driver = connect_driver(config.debug_address)
    print(f"[+] Brave bağlantısı kuruldu: {config.debug_address}")
    print("[i] Kod panoya düştüğünde otomatik işlenecek. Çıkmak için Ctrl+C.")

    try:
        while True:
            current = pyperclip.paste().strip()
            if current != last and valid_code(current, config.min_code_length):
                print(f"[>] Yeni kod algılandı: {current}")
                try:
                    success, skipped = write_bonus_code(
                        driver,
                        current,
                        config.input_selector,
                        config.button_selector,
                    )
                    print(
                        f"[✓] Tamamlandı | Başarılı sekme: {success} | Atlanan sekme: {skipped}"
                    )
                    last = current
                except WebDriverException as exc:
                    print(f"[!] İşlem sırasında webdriver hatası: {exc}")
            time.sleep(config.poll_seconds)
    except KeyboardInterrupt:
        print("\n[i] Durduruldu.")


def parse_args() -> Config:
    parser = argparse.ArgumentParser(
        description="Kopyalanan bonus kodunu açık Brave sekmelerine otomatik yaz."
    )
    parser.add_argument(
        "--debug-address",
        default="127.0.0.1:9222",
        help="Brave remote debugging adresi (varsayılan: 127.0.0.1:9222)",
    )
    parser.add_argument(
        "--min-code-length",
        type=int,
        default=5,
        help="Panodaki minimum kod uzunluğu",
    )
    parser.add_argument(
        "--poll-seconds",
        type=float,
        default=0.5,
        help="Pano kontrol aralığı (saniye)",
    )
    parser.add_argument(
        "--input-selector",
        default=DEFAULT_INPUT_SELECTOR,
        help="Bonus kod alanı için CSS selector",
    )
    parser.add_argument(
        "--button-selector",
        default=DEFAULT_BUTTON_SELECTOR,
        help='"Bonusu Al" butonu için CSS selector',
    )

    args = parser.parse_args()
    return Config(
        debug_address=args.debug_address,
        min_code_length=args.min_code_length,
        poll_seconds=args.poll_seconds,
        input_selector=args.input_selector,
        button_selector=args.button_selector,
    )


if __name__ == "__main__":
    run(parse_args())
