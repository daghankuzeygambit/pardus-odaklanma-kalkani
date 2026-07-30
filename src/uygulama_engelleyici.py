# Pardus Odaklanma Kalkanı - Uygulama Engelleme
# Yasaklı process'leri tarar ve bulursa kapatır. Root gerektirmez -
# kullanıcı kendi başlattığı process'i sonlandırabilir.

import psutil

VARSAYILAN_YASAKLI_UYGULAMALAR = [
    "steam", "discord", "telegram", "whatsapp",
    "lutris", "minecraft", "csgo", "dota2",
]


def calisan_yasakli_uygulamalari_bul(yasakli_liste):
    """Şu an çalışan, yasaklı listedeki uygulamaları bulur (kapatmadan)."""
    bulunanlar = []
    yasakli_kucuk = [y.lower() for y in yasakli_liste]

    for proc in psutil.process_iter(['pid', 'name']):
        try:
            ad = (proc.info['name'] or '').lower()
            for yasakli in yasakli_kucuk:
                if yasakli in ad:
                    bulunanlar.append((proc.info['pid'], proc.info['name']))
                    break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return bulunanlar


def yasakli_uygulamalari_kapat(yasakli_liste):
    """Yasaklı listedeki çalışan uygulamaları kapatır. Kapatılanların
    isim listesini döner."""
    kapatilanlar = []
    bulunanlar = calisan_yasakli_uygulamalari_bul(yasakli_liste)

    for pid, ad in bulunanlar:
        try:
            proc = psutil.Process(pid)
            proc.terminate()
            kapatilanlar.append(ad)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return kapatilanlar
