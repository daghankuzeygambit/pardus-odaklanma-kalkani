# 🛡️ Pardus Odaklanma Kalkanı (FocusShield)

Ders saatlerinde dikkat dağıtıcı web sitelerini ve uygulamaları sistem
düzeyinde engelleyen, ders/teneffüs programına göre otomatik
kilitlenen/açılan masaüstü uygulaması.

TEKNOFEST Pardus Hata Yakalama ve Öneri Yarışması (Geliştirme Kategorisi)
kapsamında geliştirilmiştir.

## 🎯 Neden?

Türkiye'de MEB'e bağlı okullarda akıllı tahta/öğrenci cihazlarında Pardus
kullanılmaktadır. Ders saatlerinde öğrencilerin sosyal medya, oyun ve
dikkat dağıtıcı sitelere erişimini otomatik olarak sınırlayan yerli bir
araç, eğitim ortamlarında doğrudan kullanılabilir bir ihtiyacı karşılar.

## 📋 Özellikler

- 📅 Detaylı ders programı: her ders için ayrı saat aralığı, aralardaki
  boşluklar otomatik teneffüs/serbest sayılır
- 🌐 Web sitesi engelleme (`/etc/hosts` üzerinden, YouTube/Instagram/TikTok
  gibi varsayılan bir listeyle, özelleştirilebilir)
- 🖥️ Uygulama engelleme (Discord, Steam vb. — çalışırken tespit edilip kapatılır)
- 🔑 Öğretmen/yönetici şifresiyle acil durumda geçici kilit açma
- 🔒 Ders bitince otomatik olarak tekrar kilitlenir

## 🔐 Güvenlik Tasarımı: "En Az Yetki" Prensibi

Web sitesi engelleme `/etc/hosts` dosyasını değiştirmeyi gerektirir, bu da
normalde root yetkisi ister. Bu uygulama **tüm programı root yapmak yerine**
şu yaklaşımı kullanır:

1. `kurulum.sh` (bir kez, `sudo` ile çalıştırılır) sadece **tek bir işi olan**
   küçük bir script'i (`focusshield-hosts-guncelle.sh`) `/usr/local/bin`
   altına kurar ve `sudoers.d` üzerinden **sadece bu script için** parolasız
   çalışma izni verir.
2. Ana uygulama (`main.py`) hep **normal kullanıcı** olarak çalışır. Hosts
   güncellemesi gerektiğinde sadece o tek yetkilendirilmiş script'i çağırır.
3. Böylece öğrenci hesabına hiçbir zaman genel root yetkisi verilmez —
   sadece hosts dosyasını güncelleme yetkisi verilir.

## 🚀 Kurulum

```bash
git clone https://github.com/KULLANICI_ADIN/pardus-odaklanma-kalkani.git
cd pardus-odaklanma-kalkani

pip3 install -r requirements.txt --break-system-packages

# BİR KEZ, root ile (BT sorumlusu/öğretmen tarafından):
sudo bash kurulum.sh

# Sonrasında normal kullanıcı olarak her gün:
python3 main.py
```

İlk açılışta bir öğretmen şifresi belirlemeniz istenecek (acil durumda
kilidi açmak için kullanılır).

## 🧩 Proje Yapısı

```
pardus-odaklanma-kalkani/
├── main.py                          # Giriş noktası
├── kurulum.sh                       # Bir kerelik root kurulumu
├── focusshield-hosts-guncelle.sh    # Sınırlı yetkili yardımcı script
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── ders_programi.py             # Ders programı modeli
│   ├── ogretmen_kilit.py            # Şifre yönetimi (PBKDF2 hash)
│   ├── hosts_yonetici.py            # Hosts güncelleme (Python tarafı)
│   ├── uygulama_engelleyici.py      # Process tarama/kapatma
│   └── gui.py                       # PyQt6 arayüzü
└── README.md
```

## 📜 Lisans

MIT License
