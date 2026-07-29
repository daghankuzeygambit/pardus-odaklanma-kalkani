#!/bin/bash
# Pardus Odaklanma Kalkanı - Kurulum Betiği
#
# Bu betiği BİR KEZ, root yetkisiyle çalıştırın:
#   sudo bash kurulum.sh
#
# Ne yapar:
#   1. Hosts güncelleme script'ini /usr/local/bin altına kurar
#      (sadece root yazabilir/değiştirebilir - normal kullanıcı dokunamaz)
#   2. sudoers.d altına, SADECE bu script için parolasız çalışma izni
#      veren bir kural ekler (tüm sistem root yetkisi değil, sadece
#      tek bir komut için - "en az yetki" prensibi)
#
# Bu betikten sonra `python3 main.py` normal kullanıcı olarak çalışır,
# hosts güncellemesi gerektiğinde parola sormadan bu tek işlemi yapar.

set -e

if [ "$EUID" -ne 0 ]; then
    echo "HATA: Bu betik root yetkisiyle çalıştırılmalı: sudo bash kurulum.sh"
    exit 1
fi

SCRIPT_KAYNAK="$(dirname "$(readlink -f "$0")")/focusshield-hosts-guncelle.sh"
SCRIPT_HEDEF="/usr/local/bin/focusshield-hosts-guncelle.sh"
SUDOERS_DOSYA="/etc/sudoers.d/focusshield"

echo "1) Yardımcı script kuruluyor -> $SCRIPT_HEDEF"
cp "$SCRIPT_KAYNAK" "$SCRIPT_HEDEF"
chown root:root "$SCRIPT_HEDEF"
chmod 700 "$SCRIPT_HEDEF"   # sadece root çalıştırabilir/okuyabilir/yazabilir

echo "2) Sınırlı sudo izni ekleniyor -> $SUDOERS_DOSYA"
KULLANICI="${SUDO_USER:-$(logname)}"
echo "${KULLANICI} ALL=(root) NOPASSWD: ${SCRIPT_HEDEF}" > "$SUDOERS_DOSYA"
chmod 440 "$SUDOERS_DOSYA"

# sudoers dosyasının söz dizimi doğru mu diye kontrol et (bozuksa sistemi
# tehlikeye atmamak için hemen sil)
if ! visudo -c -f "$SUDOERS_DOSYA" > /dev/null 2>&1; then
    echo "HATA: sudoers kuralı geçersiz, geri alınıyor."
    rm -f "$SUDOERS_DOSYA"
    exit 1
fi

echo ""
echo "✅ Kurulum tamamlandı."
echo "   Kullanıcı '${KULLANICI}' artık sadece hosts güncelleme script'ini"
echo "   parolasız çalıştırabilir. Başka hiçbir root yetkisi verilmedi."
echo ""
echo "Şimdi normal kullanıcı olarak çalıştırabilirsiniz:"
echo "   python3 main.py"
