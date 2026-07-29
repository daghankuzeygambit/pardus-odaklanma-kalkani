# Pardus Odaklanma Kalkanı - Öğretmen Şifresi Yönetimi
# Şifre asla düz metin olarak saklanmaz, PBKDF2 ile hash'lenir.

import os
import json
import base64
import hashlib
from pathlib import Path

from src.ders_programi import VERI_KLASORU

SIFRE_DOSYASI = VERI_KLASORU / 'ogretmen_sifre.json'
ITERASYON = 480_000


def sifre_belirlenmis_mi():
    return SIFRE_DOSYASI.exists()


def sifre_belirle(sifre: str):
    VERI_KLASORU.mkdir(exist_ok=True)
    salt = os.urandom(16)
    hash_deger = hashlib.pbkdf2_hmac('sha256', sifre.encode('utf-8'), salt, ITERASYON)

    with open(SIFRE_DOSYASI, 'w') as f:
        json.dump({
            'salt': base64.b64encode(salt).decode(),
            'hash': base64.b64encode(hash_deger).decode(),
        }, f)


def sifre_dogrula(sifre: str) -> bool:
    if not sifre_belirlenmis_mi():
        return False

    with open(SIFRE_DOSYASI, 'r') as f:
        veri = json.load(f)

    salt = base64.b64decode(veri['salt'])
    beklenen_hash = base64.b64decode(veri['hash'])
    girilen_hash = hashlib.pbkdf2_hmac('sha256', sifre.encode('utf-8'), salt, ITERASYON)

    return girilen_hash == beklenen_hash
