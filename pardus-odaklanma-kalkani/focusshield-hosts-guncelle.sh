#!/bin/bash
# Pardus Odaklanma Kalkanı - Hosts Dosyası Güncelleme Yardımcısı
#
# Bu script SADECE /etc/hosts dosyasına belirli işaretli bir blok
# ekleyip çıkarmak için vardır. Başka hiçbir yetkisi yoktur.
# Kurulum sırasında sudoers'a NOPASSWD olarak eklenir, böylece ana
# uygulama root olmadan çalışırken sadece bu tek işlem için (parolasız)
# yetki kullanabilir.
#
# Kullanım:
#   focusshield-hosts-guncelle.sh kilitle site1.com site2.com ...
#   focusshield-hosts-guncelle.sh ac

set -e

HOSTS="/etc/hosts"
BASLA="# FOCUSSHIELD-BASLANGIC (bu satirlar arasi otomatik yonetilir, elle duzenlemeyin)"
BITIS="# FOCUSSHIELD-BITIS"

# Önce varsa eski FocusShield bloğunu temizle
sed -i "/^${BASLA}$/,/^${BITIS}$/d" "$HOSTS"

if [ "$1" == "kilitle" ]; then
    shift
    {
        echo "$BASLA"
        for site in "$@"; do
            echo "127.0.0.1 $site"
            echo "127.0.0.1 www.$site"
        done
        echo "$BITIS"
    } >> "$HOSTS"
    echo "OK: ${#@} site engellendi"
elif [ "$1" == "ac" ]; then
    echo "OK: engeller kaldirildi"
else
    echo "HATA: gecersiz komut. Kullanim: kilitle <site...> | ac" >&2
    exit 1
fi
