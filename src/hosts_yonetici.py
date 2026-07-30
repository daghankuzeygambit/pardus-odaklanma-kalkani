# Pardus Odaklanma Kalkanı - Hosts Dosyası Yönetimi (Python tarafı)
#
# Gerçek dosya değişikliğini kendisi yapmaz; kurulum sırasında sınırlı
# yetki verilmiş yardımcı script'i (`focusshield-hosts-guncelle.sh`)
# `sudo -n` (parolasız, non-interactive) ile çağırır. Bu sayede ana
# uygulama hiçbir zaman root olarak çalışmaz.

import subprocess

YARDIMCI_SCRIPT = "/usr/local/bin/focusshield-hosts-guncelle.sh"

VARSAYILAN_ENGEL_LISTESI = [
    "youtube.com", "instagram.com", "tiktok.com", "facebook.com",
    "twitter.com", "x.com", "reddit.com", "twitch.tv",
    "roblox.com", "discord.com", "netflix.com",
]


def kurulum_tamam_mi() -> bool:
    """Yardımcı script'in kurulu ve parolasız çalıştırılabilir olup
    olmadığını kontrol eder (gerçekten çalıştırmadan)."""
    try:
        sonuc = subprocess.run(
            ["sudo", "-n", YARDIMCI_SCRIPT, "ac"],
            capture_output=True, text=True, timeout=5
        )
        return sonuc.returncode == 0
    except Exception:
        return False


def sitelerini_engelle(site_listesi):
    """Verilen siteleri /etc/hosts üzerinden engeller."""
    komut = ["sudo", "-n", YARDIMCI_SCRIPT, "kilitle"] + list(site_listesi)
    sonuc = subprocess.run(komut, capture_output=True, text=True, timeout=10)
    if sonuc.returncode != 0:
        raise RuntimeError(
            f"Hosts güncellenemedi (kurulum.sh çalıştırılmış mı?): {sonuc.stderr.strip()}"
        )


def engelleri_kaldir():
    """Tüm site engellerini kaldırır."""
    komut = ["sudo", "-n", YARDIMCI_SCRIPT, "ac"]
    sonuc = subprocess.run(komut, capture_output=True, text=True, timeout=10)
    if sonuc.returncode != 0:
        raise RuntimeError(
            f"Hosts güncellenemedi (kurulum.sh çalıştırılmış mı?): {sonuc.stderr.strip()}"
        )
