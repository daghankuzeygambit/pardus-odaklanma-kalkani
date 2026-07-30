# Pardus Odaklanma Kalkanı - Ders Programı Modeli

import json
from pathlib import Path
from datetime import datetime, time as dt_time

VERI_KLASORU = Path.home() / '.pardus-odaklanma-kalkani'
PROGRAM_DOSYASI = VERI_KLASORU / 'ders_programi.json'


class DersProgrami:
    def __init__(self):
        VERI_KLASORU.mkdir(exist_ok=True)
        self.dersler = self._yukle()

    def _yukle(self):
        if PROGRAM_DOSYASI.exists():
            try:
                with open(PROGRAM_DOSYASI, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return []
        return []

    def kaydet(self):
        with open(PROGRAM_DOSYASI, 'w', encoding='utf-8') as f:
            json.dump(self.dersler, f, ensure_ascii=False, indent=2)

    def ders_ekle(self, ad, baslangic, bitis):
        """baslangic ve bitis: 'HH:MM' formatında string"""
        self.dersler.append({'ad': ad, 'baslangic': baslangic, 'bitis': bitis})
        self.dersler.sort(key=lambda d: d['baslangic'])
        self.kaydet()

    def ders_sil(self, index):
        if 0 <= index < len(self.dersler):
            del self.dersler[index]
            self.kaydet()

    def hepsini_temizle(self):
        self.dersler = []
        self.kaydet()

    def su_an_hangi_ders(self, simdi=None):
        """Şu an bir ders saatindeysek ders bilgisini, değilsek None döner"""
        simdi = simdi or datetime.now()
        simdi_saat = simdi.time()

        for ders in self.dersler:
            b = self._str_to_time(ders['baslangic'])
            s = self._str_to_time(ders['bitis'])
            if b <= simdi_saat < s:
                return ders
        return None

    @staticmethod
    def _str_to_time(saat_str):
        h, m = map(int, saat_str.split(':'))
        return dt_time(h, m)
