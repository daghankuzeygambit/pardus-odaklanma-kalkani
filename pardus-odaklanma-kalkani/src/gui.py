import sys
import time

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QTabWidget, QMessageBox, QInputDialog, QTableWidget, QTableWidgetItem,
    QHeaderView, QSystemTrayIcon, QMenu
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QAction, QIcon, QPixmap, QPainter, QColor

from src.ders_programi import DersProgrami
from src.ogretmen_kilit import sifre_belirlenmis_mi, sifre_belirle, sifre_dogrula
from src.hosts_yonetici import (
    kurulum_tamam_mi, sitelerini_engelle, engelleri_kaldir,
    VARSAYILAN_ENGEL_LISTESI
)
from src.uygulama_engelleyici import yasakli_uygulamalari_kapat, VARSAYILAN_YASAKLI_UYGULAMALAR


def basit_ikon(emoji="🛡️", boyut=64):
    pixmap = QPixmap(boyut, boyut)
    pixmap.fill(Qt.GlobalColor.transparent)
    ressam = QPainter(pixmap)
    ressam.setRenderHint(QPainter.RenderHint.Antialiasing)
    ressam.setBrush(QColor("#d84315"))
    ressam.setPen(Qt.PenStyle.NoPen)
    ressam.drawEllipse(2, 2, boyut - 4, boyut - 4)
    font = QFont()
    font.setPointSize(int(boyut * 0.5))
    ressam.setFont(font)
    ressam.setPen(QColor("white"))
    ressam.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, emoji)
    ressam.end()
    return QIcon(pixmap)


class OdaklanmaPenceresi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛡️ Pardus Odaklanma Kalkanı")
        self.setGeometry(200, 200, 620, 620)
        self.setStyleSheet(self.stil())

        self.ders_programi = DersProgrami()
        self.gecici_acik = False  # öğretmen şifresiyle geçici açıldı mı
        self.engel_listesi = list(VARSAYILAN_ENGEL_LISTESI)
        self.uygulama_listesi = list(VARSAYILAN_YASAKLI_UYGULAMALAR)
        self._su_anki_kilit_durumu = None  # son bilinen durum (gereksiz hosts güncellemesi yapmamak için)

        ana_widget = QWidget()
        self.setCentralWidget(ana_widget)
        layout = QVBoxLayout()

        baslik = QLabel("🛡️ ODAKLANMA KALKANI")
        baslik_font = QFont()
        baslik_font.setPointSize(16)
        baslik_font.setBold(True)
        baslik.setFont(baslik_font)
        baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(baslik)

        if not kurulum_tamam_mi():
            uyari = QLabel(
                "⚠️ Kurulum tamamlanmamış! Web sitesi engelleme çalışmayacak.\n"
                "Terminalde şunu çalıştırın: sudo bash kurulum.sh"
            )
            uyari.setStyleSheet("color: #ff9800; font-weight: bold; padding: 8px;")
            uyari.setWordWrap(True)
            layout.addWidget(uyari)

        self.durum_etiketi = QLabel("Kontrol ediliyor...")
        self.durum_etiketi.setAlignment(Qt.AlignmentFlag.AlignCenter)
        durum_font = QFont()
        durum_font.setPointSize(13)
        durum_font.setBold(True)
        self.durum_etiketi.setFont(durum_font)
        self.durum_etiketi.setStyleSheet("padding: 12px;")
        layout.addWidget(self.durum_etiketi)

        ogretmen_buton = QPushButton("🔑 Öğretmen Şifresiyle Geçici Aç")
        ogretmen_buton.clicked.connect(self._ogretmen_ile_ac)
        layout.addWidget(ogretmen_buton)

        sekmeler = QTabWidget()
        sekmeler.addTab(self._ders_programi_sekmesi(), "📅 Ders Programı")
        sekmeler.addTab(self._engel_listesi_sekmesi(), "🚫 Engel Listesi")
        layout.addWidget(sekmeler)

        ana_widget.setLayout(layout)

        if not sifre_belirlenmis_mi():
            QTimer.singleShot(300, self._ilk_sifre_belirleme)

        self._tepsi_ikonu_kur()

        self.kontrol_timer = QTimer()
        self.kontrol_timer.timeout.connect(self._durumu_kontrol_et)
        self.kontrol_timer.start(5000)
        self._durumu_kontrol_et()

    def stil(self):
        return """
        QMainWindow { background-color: #1e1e1e; }
        QLabel { color: #ffffff; }
        QLineEdit {
            background-color: #2d2d2d; color: white; border: 1px solid #444;
            border-radius: 4px; padding: 6px;
        }
        QPushButton {
            background-color: #d84315; color: white; border: none;
            border-radius: 5px; font-size: 13px; font-weight: bold; padding: 10px;
        }
        QPushButton:hover { background-color: #e64a19; }
        QListWidget, QTableWidget {
            background-color: #2d2d2d; color: white; border: 1px solid #444;
        }
        QHeaderView::section { background-color: #d84315; color: white; padding: 6px; }
        QTabWidget::pane { border: 1px solid #444; }
        QTabBar::tab { background-color: #2d2d2d; color: white; padding: 8px 14px; }
        QTabBar::tab:selected { background-color: #d84315; }
        """

    # ---------------- DERS PROGRAMI SEKMESİ ----------------
    def _ders_programi_sekmesi(self):
        widget = QWidget()
        layout = QVBoxLayout()

        bilgi = QLabel("Sadece ders saatlerini gir. Aralardaki boşluklar otomatik teneffüs sayılır.")
        bilgi.setStyleSheet("color: #999; font-size: 10px;")
        bilgi.setWordWrap(True)
        layout.addWidget(bilgi)

        ekle_layout = QHBoxLayout()
        self.ders_adi_kutusu = QLineEdit()
        self.ders_adi_kutusu.setPlaceholderText("Ders adı (örn: Matematik)")
        ekle_layout.addWidget(self.ders_adi_kutusu)

        self.baslangic_kutusu = QLineEdit()
        self.baslangic_kutusu.setPlaceholderText("08:00")
        self.baslangic_kutusu.setMaximumWidth(70)
        ekle_layout.addWidget(self.baslangic_kutusu)

        self.bitis_kutusu = QLineEdit()
        self.bitis_kutusu.setPlaceholderText("08:40")
        self.bitis_kutusu.setMaximumWidth(70)
        ekle_layout.addWidget(self.bitis_kutusu)

        ekle_buton = QPushButton("➕ Ekle")
        ekle_buton.clicked.connect(self._ders_ekle)
        ekle_layout.addWidget(ekle_buton)
        layout.addLayout(ekle_layout)

        self.ders_tablosu = QTableWidget()
        self.ders_tablosu.setColumnCount(3)
        self.ders_tablosu.setHorizontalHeaderLabels(["Ders", "Başlangıç", "Bitiş"])
        self.ders_tablosu.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.ders_tablosu)

        sil_buton = QPushButton("🗑️ Seçileni Sil")
        sil_buton.clicked.connect(self._ders_sil)
        layout.addWidget(sil_buton)

        widget.setLayout(layout)
        self._ders_tablosunu_yenile()
        return widget

    def _ders_ekle(self):
        ad = self.ders_adi_kutusu.text().strip()
        b = self.baslangic_kutusu.text().strip()
        s = self.bitis_kutusu.text().strip()

        if not ad or not b or not s:
            QMessageBox.warning(self, "Eksik", "Tüm alanları doldur.")
            return

        try:
            for saat in (b, s):
                h, m = saat.split(':')
                assert 0 <= int(h) <= 23 and 0 <= int(m) <= 59
        except (ValueError, AssertionError):
            QMessageBox.warning(self, "Hatalı format", "Saat 'HH:MM' formatında olmalı (örn: 08:00)")
            return

        self.ders_programi.ders_ekle(ad, b, s)
        self.ders_adi_kutusu.clear()
        self.baslangic_kutusu.clear()
        self.bitis_kutusu.clear()
        self._ders_tablosunu_yenile()

    def _ders_sil(self):
        satir = self.ders_tablosu.currentRow()
        if satir >= 0:
            self.ders_programi.ders_sil(satir)
            self._ders_tablosunu_yenile()

    def _ders_tablosunu_yenile(self):
        dersler = self.ders_programi.dersler
        self.ders_tablosu.setRowCount(len(dersler))
        for i, ders in enumerate(dersler):
            self.ders_tablosu.setItem(i, 0, QTableWidgetItem(ders['ad']))
            self.ders_tablosu.setItem(i, 1, QTableWidgetItem(ders['baslangic']))
            self.ders_tablosu.setItem(i, 2, QTableWidgetItem(ders['bitis']))

    # ---------------- ENGEL LİSTESİ SEKMESİ ----------------
    def _engel_listesi_sekmesi(self):
        widget = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(QLabel("🌐 Engellenecek Web Siteleri:"))
        self.site_listesi_widget = QListWidget()
        for site in self.engel_listesi:
            self.site_listesi_widget.addItem(site)
        layout.addWidget(self.site_listesi_widget)

        site_ekle_layout = QHBoxLayout()
        self.yeni_site_kutusu = QLineEdit()
        self.yeni_site_kutusu.setPlaceholderText("örn: netflix.com")
        site_ekle_layout.addWidget(self.yeni_site_kutusu)
        site_ekle_buton = QPushButton("➕")
        site_ekle_buton.clicked.connect(self._site_ekle)
        site_ekle_layout.addWidget(site_ekle_buton)
        layout.addLayout(site_ekle_layout)

        layout.addWidget(QLabel("🖥️ Engellenecek Uygulamalar (process adı):"))
        self.uygulama_listesi_widget = QListWidget()
        for uyg in self.uygulama_listesi:
            self.uygulama_listesi_widget.addItem(uyg)
        layout.addWidget(self.uygulama_listesi_widget)

        widget.setLayout(layout)
        return widget

    def _site_ekle(self):
        site = self.yeni_site_kutusu.text().strip()
        if site:
            self.engel_listesi.append(site)
            self.site_listesi_widget.addItem(site)
            self.yeni_site_kutusu.clear()

    # ---------------- ÖĞRETMEN ŞİFRESİ ----------------
    def _ilk_sifre_belirleme(self):
        sifre, ok = QInputDialog.getText(
            self, "Öğretmen Şifresi Belirle",
            "İlk kurulum: Kilidi acil durumda açabilmek için bir şifre belirle:",
            QLineEdit.EchoMode.Password
        )
        if ok and sifre:
            sifre_belirle(sifre)
            QMessageBox.information(self, "Tamam", "Öğretmen şifresi belirlendi.")

    def _ogretmen_ile_ac(self):
        if not sifre_belirlenmis_mi():
            QMessageBox.warning(self, "Şifre yok", "Henüz bir öğretmen şifresi belirlenmemiş.")
            return

        sifre, ok = QInputDialog.getText(
            self, "Öğretmen Şifresi", "Şifreyi gir:", QLineEdit.EchoMode.Password
        )
        if not ok:
            return

        if sifre_dogrula(sifre):
            self.gecici_acik = True
            try:
                engelleri_kaldir()
            except Exception as e:
                QMessageBox.warning(self, "Uyarı", f"Hosts güncellenemedi: {e}")
            self._durumu_kontrol_et(zorla=True)
            QMessageBox.information(self, "Açıldı", "Kilit bu ders bitene kadar geçici olarak açıldı.")
        else:
            QMessageBox.critical(self, "Yanlış Şifre", "Girilen şifre yanlış.")

    # ---------------- DURUM KONTROLÜ (ana döngü) ----------------
    def _durumu_kontrol_et(self, zorla=False):
        aktif_ders = self.ders_programi.su_an_hangi_ders()

        if aktif_ders and not self.gecici_acik:
            self._kilidi_uygula(aktif_ders)
        else:
            self._kilidi_kaldir(aktif_ders)

    def _kilidi_uygula(self, ders):
        if self._su_anki_kilit_durumu != 'kilitli' or True:
            try:
                sitelerini_engelle(self.engel_listesi)
                self._su_anki_kilit_durumu = 'kilitli'
            except Exception:
                pass  # kurulum yapılmamışsa sessizce geç, uyarı zaten üstte gösteriliyor

        kapatilan = yasakli_uygulamalari_kapat(self.uygulama_listesi)
        if kapatilan:
            self.tepsi.showMessage("Odaklanma Kalkanı", f"Kapatıldı: {', '.join(kapatilan)}",
                                    QSystemTrayIcon.MessageIcon.Warning, 3000)

        self.durum_etiketi.setText(f"🔒 KİLİTLİ — Şu an ders: {ders['ad']} ({ders['baslangic']}-{ders['bitis']})")
        self.durum_etiketi.setStyleSheet("padding: 12px; background-color: #b71c1c; border-radius: 6px;")

    def _kilidi_kaldir(self, ders_varsa_gecici_acik_bilgisi):
        # Ders saati bitince "geçici açık" durumu da sıfırlansın (bir sonraki
        # ders geldiğinde tekrar otomatik kilitlensin)
        aktif_ders = self.ders_programi.su_an_hangi_ders()
        if not aktif_ders:
            self.gecici_acik = False

        if self._su_anki_kilit_durumu != 'acik':
            try:
                engelleri_kaldir()
                self._su_anki_kilit_durumu = 'acik'
            except Exception:
                pass

        if self.gecici_acik:
            self.durum_etiketi.setText("🔓 GEÇİCİ AÇIK (öğretmen şifresiyle)")
            self.durum_etiketi.setStyleSheet("padding: 12px; background-color: #e65100; border-radius: 6px;")
        else:
            self.durum_etiketi.setText("🔓 SERBEST — Teneffüs / ders programı dışı")
            self.durum_etiketi.setStyleSheet("padding: 12px; background-color: #2e7d32; border-radius: 6px;")

    # ---------------- SİSTEM TEPSİSİ ----------------
    def _tepsi_ikonu_kur(self):
        self.tepsi = QSystemTrayIcon(basit_ikon(), self)
        self.tepsi.setToolTip("Pardus Odaklanma Kalkanı")

        menu = QMenu()
        goster_eylem = QAction("Göster / Gizle", self)
        goster_eylem.triggered.connect(self.pencereyi_ac_kapa)
        menu.addAction(goster_eylem)

        self.tepsi.setContextMenu(menu)
        self.tepsi.activated.connect(lambda sebep: self.pencereyi_ac_kapa()
                                      if sebep == QSystemTrayIcon.ActivationReason.Trigger else None)
        self.tepsi.show()

    def pencereyi_ac_kapa(self):
        self.hide() if self.isVisible() else (self.show(), self.raise_(), self.activateWindow())

    def closeEvent(self, event):
        event.ignore()
        self.hide()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    pencere = OdaklanmaPenceresi()
    pencere.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
