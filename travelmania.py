"""
Travelmania Hotel Booking System
A PySide6 desktop application for hotel booking with price comparison,
ID verification, QR code generation, and payment processing.

Requirements:
    pip install PySide6 qrcode[pil] Pillow
"""

import sys
import random
import string
from datetime import date, timedelta
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QStackedWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QSpinBox,
    QDateEdit, QFrame, QScrollArea, QMessageBox, QDialog,
    QTextEdit, QProgressBar, QTabWidget, QGroupBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy
)
from PySide6.QtCore import (
    Qt, QDate, QTimer, QThread, Signal, QPropertyAnimation,
    QEasingCurve, QRect, QSize
)
from PySide6.QtGui import (
    QFont, QColor, QPalette, QPixmap, QPainter, QBrush,
    QLinearGradient, QIcon, QPen, QFontMetrics
)

# ─────────────────────────────────────────────
#  STYLE CONSTANTS
# ─────────────────────────────────────────────
PRIMARY    = "#1B4F72"
SECONDARY  = "#2E86C1"
ACCENT     = "#F39C12"
SUCCESS    = "#1E8449"
ERROR      = "#C0392B"
BG_DARK    = "#0D1B2A"
BG_CARD    = "#152535"
BG_INPUT   = "#1C3148"
TEXT_MAIN  = "#ECF0F1"
TEXT_MUTED = "#85929E"
BORDER     = "#2E4057"

GLOBAL_STYLE = f"""
QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
}}
QLabel {{
    background: transparent;
}}
QLineEdit, QComboBox, QSpinBox, QDateEdit, QTextEdit {{
    background-color: {BG_INPUT};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 8px 12px;
    color: {TEXT_MAIN};
    font-size: 13px;
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus {{
    border: 2px solid {SECONDARY};
}}
QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}
QComboBox QAbstractItemView {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    selection-background-color: {SECONDARY};
    color: {TEXT_MAIN};
}}
QPushButton {{
    background-color: {SECONDARY};
    color: white;
    border: none;
    border-radius: 6px;
    padding: 10px 22px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: {PRIMARY};
}}
QPushButton:pressed {{
    background-color: #1A5276;
}}
QPushButton#accent {{
    background-color: {ACCENT};
    color: #1a1a1a;
}}
QPushButton#accent:hover {{
    background-color: #D68910;
}}
QPushButton#success {{
    background-color: {SUCCESS};
}}
QPushButton#danger {{
    background-color: {ERROR};
}}
QPushButton#ghost {{
    background-color: transparent;
    border: 1px solid {BORDER};
    color: {TEXT_MUTED};
}}
QPushButton#ghost:hover {{
    border-color: {SECONDARY};
    color: {TEXT_MAIN};
}}
QScrollArea {{
    border: none;
}}
QScrollBar:vertical {{
    background: {BG_CARD};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {SECONDARY};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QTableWidget {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 6px;
    gridline-color: {BORDER};
}}
QTableWidget::item {{
    padding: 8px;
}}
QTableWidget::item:selected {{
    background-color: {SECONDARY};
}}
QHeaderView::section {{
    background-color: {BG_INPUT};
    color: {TEXT_MUTED};
    padding: 8px;
    border: none;
    border-bottom: 1px solid {BORDER};
    font-weight: bold;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 6px;
    background: {BG_CARD};
}}
QTabBar::tab {{
    background: transparent;
    color: {TEXT_MUTED};
    padding: 10px 20px;
    border-bottom: 2px solid transparent;
}}
QTabBar::tab:selected {{
    color: {ACCENT};
    border-bottom: 2px solid {ACCENT};
}}
QGroupBox {{
    border: 1px solid {BORDER};
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 8px;
    font-weight: bold;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
    color: {ACCENT};
}}
QProgressBar {{
    background: {BG_INPUT};
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: {SECONDARY};
    border-radius: 4px;
}}
"""

# ─────────────────────────────────────────────
#  MOCK DATA
# ─────────────────────────────────────────────
MOCK_HOTELS = [
    {
        "id": 1, "name": "Grand Hyatt Kuching",
        "location": "Kuching, Sarawak",
        "stars": 5, "price_per_night": 380,
        "rating": 4.8, "reviews": 1243,
        "amenities": ["Pool", "Spa", "Gym", "WiFi", "Restaurant", "Bar"],
        "alert": None,
        "image_color": "#1A4F72",
    },
    {
        "id": 2, "name": "Pullman Kuching",
        "location": "Kuching, Sarawak",
        "stars": 5, "price_per_night": 310,
        "rating": 4.6, "reviews": 987,
        "amenities": ["Pool", "Gym", "WiFi", "Restaurant", "Conference"],
        "alert": "⚠️ Pool under maintenance until June 10",
        "image_color": "#1B3A5C",
    },
    {
        "id": 3, "name": "The Waterfront Hotel",
        "location": "Kuching, Sarawak",
        "stars": 4, "price_per_night": 210,
        "rating": 4.4, "reviews": 654,
        "amenities": ["WiFi", "Restaurant", "Bar", "River View"],
        "alert": None,
        "image_color": "#0F2D3D",
    },
    {
        "id": 4, "name": "Merdeka Palace Hotel",
        "location": "Kuching, Sarawak",
        "stars": 4, "price_per_night": 175,
        "rating": 4.2, "reviews": 432,
        "amenities": ["WiFi", "Restaurant", "Parking", "Gym"],
        "alert": None,
        "image_color": "#1D3461",
    },
    {
        "id": 5, "name": "Cititel Express Kuching",
        "location": "Kuching, Sarawak",
        "stars": 3, "price_per_night": 120,
        "rating": 4.0, "reviews": 288,
        "amenities": ["WiFi", "Breakfast", "Parking"],
        "alert": "⚠️ Recent reviews mention slow WiFi",
        "image_color": "#243B55",
    },
]

PRICE_COMPARISONS = {
    "travelmania": 1.0,   # our price multiplier
    "booking.com": 1.08,
    "agoda":       1.05,
    "trivago":     1.12,
    "trip.com":    1.03,
}

# ─────────────────────────────────────────────
#  HELPER WIDGETS
# ─────────────────────────────────────────────

class CardFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER};
                border-radius: 10px;
            }}
        """)


class SectionTitle(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self.setStyleSheet(f"color: {TEXT_MAIN}; background: transparent;")


class SubTitle(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px; background: transparent;")


class Badge(QLabel):
    def __init__(self, text, color=SECONDARY, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            background-color: {color}22;
            color: {color};
            border: 1px solid {color}55;
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 11px;
            font-weight: bold;
        """)


class Divider(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setStyleSheet(f"color: {BORDER}; background: {BORDER}; max-height: 1px;")


class HotelImagePlaceholder(QWidget):
    """Draws a coloured gradient block as a hotel image stand-in."""
    def __init__(self, color="#1B4F72", width=120, height=90, parent=None):
        super().__init__(parent)
        self._color = color
        self.setFixedSize(width, height)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        grad = QLinearGradient(0, 0, rect.width(), rect.height())
        base = QColor(self._color)
        lighter = base.lighter(130)
        darker  = base.darker(120)
        grad.setColorAt(0, lighter)
        grad.setColorAt(1, darker)
        painter.fillRect(rect, QBrush(grad))
        painter.setPen(QPen(QColor(255, 255, 255, 30)))
        for i in range(0, rect.width(), 20):
            painter.drawLine(i, 0, i + 20, rect.height())
        # hotel icon
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(255, 255, 255, 60)))
        painter.drawRoundedRect(rect.width()//2 - 20, rect.height()//2 - 18, 40, 30, 3, 3)
        painter.drawRect(rect.width()//2 - 8, rect.height()//2 + 2, 16, 10)


def generate_booking_ref():
    return "TM-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))


def generate_qr_pixmap(data: str, size=200) -> QPixmap:
    """Generates a real QR code using the qrcode library if available,
    otherwise draws a placeholder grid."""
    try:
        import qrcode
        from PIL.ImageQt import ImageQt
        qr = qrcode.QRCode(box_size=4, border=2)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="white", back_color="#0D1B2A")
        qimg = ImageQt(img.convert("RGBA"))
        return QPixmap.fromImage(qimg).scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio)
    except ImportError:
        # fallback: draw a simple grid pattern
        pm = QPixmap(size, size)
        pm.fill(QColor(BG_DARK))
        p = QPainter(pm)
        p.setPen(Qt.PenStyle.NoPen)
        block = size // 20
        random.seed(hash(data) % (2**31))
        for row in range(20):
            for col in range(20):
                if random.random() > 0.5:
                    p.setBrush(QBrush(QColor("white")))
                    p.drawRect(col * block, row * block, block - 1, block - 1)
        p.end()
        return pm


# ─────────────────────────────────────────────
#  PAGES
# ─────────────────────────────────────────────

class SearchPage(QWidget):
    search_requested = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        # ── hero banner ──────────────────────────────
        hero = QWidget()
        hero.setFixedHeight(220)
        hero.setStyleSheet(f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {PRIMARY}, stop:0.6 #0D2840, stop:1 {BG_DARK}
            );
        """)
        hero_lay = QVBoxLayout(hero)
        hero_lay.setContentsMargins(50, 30, 50, 20)
        logo = QLabel("✈  Travelmania")
        logo.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        logo.setStyleSheet(f"color: white; background: transparent; letter-spacing: 2px;")
        tagline = QLabel("Hotels · Flights · Experiences — All in One Place")
        tagline.setStyleSheet(f"color: {ACCENT}; font-size: 13px; background: transparent; letter-spacing: 1px;")
        hero_lay.addWidget(logo)
        hero_lay.addWidget(tagline)
        hero_lay.addStretch()
        root.addWidget(hero)

        # ── search card ──────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(40, 30, 40, 40)
        lay.setSpacing(20)
        scroll.setWidget(inner)
        root.addWidget(scroll)

        card = CardFrame()
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(30, 24, 30, 24)
        card_lay.setSpacing(18)

        card_lay.addWidget(SectionTitle("Find Your Perfect Stay"))
        card_lay.addWidget(SubTitle("Search, compare, and book hotels at the best prices"))
        card_lay.addWidget(Divider())

        form = QGridLayout()
        form.setSpacing(14)
        form.setColumnStretch(1, 1)
        form.setColumnStretch(3, 1)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px; font-weight: bold; background: transparent; letter-spacing: 0.5px;")
            return l

        # Location
        form.addWidget(lbl("DESTINATION"), 0, 0)
        self.dest = QLineEdit()
        self.dest.setPlaceholderText("City, hotel name, or landmark…")
        form.addWidget(self.dest, 1, 0, 1, 2)

        # Check-in / Check-out
        form.addWidget(lbl("CHECK-IN"), 0, 2)
        self.checkin = QDateEdit()
        self.checkin.setCalendarPopup(True)
        self.checkin.setDate(QDate.currentDate().addDays(7))
        self.checkin.setMinimumDate(QDate.currentDate())
        form.addWidget(self.checkin, 1, 2)

        form.addWidget(lbl("CHECK-OUT"), 0, 3)
        self.checkout = QDateEdit()
        self.checkout.setCalendarPopup(True)
        self.checkout.setDate(QDate.currentDate().addDays(10))
        self.checkout.setMinimumDate(QDate.currentDate().addDays(1))
        form.addWidget(self.checkout, 1, 3)

        # Guests / Rooms
        form.addWidget(lbl("GUESTS"), 2, 0)
        self.guests = QSpinBox()
        self.guests.setRange(1, 20)
        self.guests.setValue(2)
        form.addWidget(self.guests, 3, 0)

        form.addWidget(lbl("ROOMS"), 2, 1)
        self.rooms = QSpinBox()
        self.rooms.setRange(1, 10)
        self.rooms.setValue(1)
        form.addWidget(self.rooms, 3, 1)

        form.addWidget(lbl("STAR RATING"), 2, 2)
        self.stars = QComboBox()
        self.stars.addItems(["Any", "⭐ 3 Stars", "⭐⭐ 4 Stars", "⭐⭐⭐ 5 Stars"])
        form.addWidget(self.stars, 3, 2)

        form.addWidget(lbl("SORT BY"), 2, 3)
        self.sort_by = QComboBox()
        self.sort_by.addItems(["Price (Low to High)", "Price (High to Low)", "Rating", "Reviews"])
        form.addWidget(self.sort_by, 3, 3)

        card_lay.addLayout(form)

        # search button
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        search_btn = QPushButton("🔍   Search Hotels")
        search_btn.setObjectName("accent")
        search_btn.setFixedHeight(46)
        search_btn.setMinimumWidth(200)
        search_btn.clicked.connect(self._do_search)
        btn_row.addWidget(search_btn)
        card_lay.addLayout(btn_row)

        lay.addWidget(card)

        # quick links
        quick_row = QHBoxLayout()
        quick_row.setSpacing(12)
        for dest in ["🗼 Kuala Lumpur", "🏖 Bali", "🌆 Singapore", "🌸 Tokyo", "🗽 New York"]:
            b = QPushButton(dest)
            b.setObjectName("ghost")
            b.clicked.connect(lambda _, d=dest.split(" ", 1)[1]: self._quick_dest(d))
            quick_row.addWidget(b)
        quick_row.addStretch()
        lay.addLayout(quick_row)
        lay.addStretch()

    def _quick_dest(self, d):
        self.dest.setText(d)

    def _do_search(self):
        ci = self.checkin.date()
        co = self.checkout.date()
        if co <= ci:
            QMessageBox.warning(self, "Date Error", "Check-out must be after check-in.")
            return
        if not self.dest.text().strip():
            self.dest.setFocus()
            self.dest.setStyleSheet(f"border: 2px solid {ERROR}; border-radius: 6px; padding: 8px 12px; background: {BG_INPUT};")
            return
        self.search_requested.emit({
            "destination": self.dest.text().strip(),
            "checkin":  ci.toPython(),
            "checkout": co.toPython(),
            "guests":   self.guests.value(),
            "rooms":    self.rooms.value(),
            "stars":    self.stars.currentIndex(),    # 0=any,1=3,2=4,3=5
            "sort_by":  self.sort_by.currentIndex(),
        })


class ResultsPage(QWidget):
    hotel_selected = Signal(dict, dict)   # hotel, search_params
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._params = {}
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 20, 30, 20)
        root.setSpacing(12)

        # header row
        hdr = QHBoxLayout()
        back = QPushButton("← Back")
        back.setObjectName("ghost")
        back.clicked.connect(self.back_requested)
        hdr.addWidget(back)
        self.title_lbl = SectionTitle("Available Hotels")
        hdr.addWidget(self.title_lbl)
        hdr.addStretch()
        self.count_lbl = SubTitle("")
        hdr.addWidget(self.count_lbl)
        root.addLayout(hdr)
        root.addWidget(Divider())

        # scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.container = QWidget()
        self.list_lay = QVBoxLayout(self.container)
        self.list_lay.setSpacing(12)
        self.list_lay.addStretch()
        self.scroll.setWidget(self.container)
        root.addWidget(self.scroll)

    def show_results(self, params: dict):
        self._params = params
        nights = (params["checkout"] - params["checkin"]).days
        self.title_lbl.setText(f"Hotels in {params['destination']}")
        self.count_lbl.setText(f"{nights} night{'s' if nights > 1 else ''} · {params['guests']} guest{'s' if params['guests']>1 else ''}")

        # clear old cards
        while self.list_lay.count() > 1:
            item = self.list_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # filter
        hotels = list(MOCK_HOTELS)
        if params["stars"] > 0:
            needed = params["stars"] + 2   # index 1→3 stars
            hotels = [h for h in hotels if h["stars"] == needed]

        # sort
        si = params["sort_by"]
        if si == 0:   hotels.sort(key=lambda h: h["price_per_night"])
        elif si == 1: hotels.sort(key=lambda h: -h["price_per_night"])
        elif si == 2: hotels.sort(key=lambda h: -h["rating"])
        elif si == 3: hotels.sort(key=lambda h: -h["reviews"])

        if not hotels:
            msg = QLabel("No hotels found for your filters. Try adjusting star rating.")
            msg.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 14px;")
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.list_lay.insertWidget(0, msg)
            return

        for h in hotels:
            card = self._make_hotel_card(h, nights, params)
            self.list_lay.insertWidget(self.list_lay.count() - 1, card)

    def _make_hotel_card(self, hotel: dict, nights: int, params: dict) -> QWidget:
        card = CardFrame()
        lay = QHBoxLayout(card)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(16)

        # image
        img = HotelImagePlaceholder(hotel["image_color"], 130, 95)
        lay.addWidget(img)

        # info col
        info = QVBoxLayout()
        info.setSpacing(4)

        name_row = QHBoxLayout()
        name_lbl = QLabel(hotel["name"])
        name_lbl.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        name_lbl.setStyleSheet("background: transparent;")
        name_row.addWidget(name_lbl)
        stars_lbl = QLabel("⭐" * hotel["stars"])
        stars_lbl.setStyleSheet("background: transparent; font-size: 11px;")
        name_row.addWidget(stars_lbl)
        name_row.addStretch()
        info.addLayout(name_row)

        loc = QLabel(f"📍 {hotel['location']}")
        loc.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px; background: transparent;")
        info.addWidget(loc)

        # rating
        rating_row = QHBoxLayout()
        rating_row.setSpacing(6)
        rating_badge = Badge(f"★ {hotel['rating']}", ACCENT)
        rating_row.addWidget(rating_badge)
        rev = QLabel(f"{hotel['reviews']:,} reviews")
        rev.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px; background: transparent;")
        rating_row.addWidget(rev)
        rating_row.addStretch()
        info.addLayout(rating_row)

        # amenities
        am_row = QHBoxLayout()
        am_row.setSpacing(6)
        for a in hotel["amenities"][:4]:
            b = Badge(a, SECONDARY)
            am_row.addWidget(b)
        if len(hotel["amenities"]) > 4:
            am_row.addWidget(Badge(f"+{len(hotel['amenities'])-4}", TEXT_MUTED))
        am_row.addStretch()
        info.addLayout(am_row)

        # alert
        if hotel["alert"]:
            al = QLabel(hotel["alert"])
            al.setStyleSheet(f"color: {ACCENT}; font-size: 11px; background: transparent;")
            al.setWordWrap(True)
            info.addWidget(al)

        lay.addLayout(info, stretch=3)

        # price col
        price_col = QVBoxLayout()
        price_col.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)
        total = hotel["price_per_night"] * nights
        per_night = QLabel(f"MYR {hotel['price_per_night']}/night")
        per_night.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        per_night.setStyleSheet(f"color: {ACCENT}; background: transparent;")
        per_night.setAlignment(Qt.AlignmentFlag.AlignRight)
        total_lbl = QLabel(f"MYR {total:,} total")
        total_lbl.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px; background: transparent;")
        total_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)

        select_btn = QPushButton("Select Room")
        select_btn.setObjectName("accent")
        select_btn.setFixedWidth(130)
        select_btn.clicked.connect(lambda _, h=hotel, p=params: self.hotel_selected.emit(h, p))

        compare_lbl = QLabel("✓ Best price guaranteed")
        compare_lbl.setStyleSheet(f"color: {SUCCESS}; font-size: 10px; background: transparent;")
        compare_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        price_col.addWidget(per_night)
        price_col.addWidget(total_lbl)
        price_col.addSpacing(8)
        price_col.addWidget(select_btn)
        price_col.addWidget(compare_lbl)
        lay.addLayout(price_col, stretch=1)

        return card


class HotelDetailPage(QWidget):
    book_requested = Signal(dict, dict)
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hotel = {}
        self._params = {}
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # top bar
        bar = QWidget()
        bar.setStyleSheet(f"background: {BG_CARD}; border-bottom: 1px solid {BORDER};")
        bar_lay = QHBoxLayout(bar)
        bar_lay.setContentsMargins(20, 10, 20, 10)
        back = QPushButton("← Back to Results")
        back.setObjectName("ghost")
        back.clicked.connect(self.back_requested)
        bar_lay.addWidget(back)
        bar_lay.addStretch()
        root.addWidget(bar)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.inner = QWidget()
        self.main_lay = QVBoxLayout(self.inner)
        self.main_lay.setContentsMargins(40, 30, 40, 40)
        self.main_lay.setSpacing(20)
        scroll.setWidget(self.inner)
        root.addWidget(scroll)

    def show_detail(self, hotel: dict, params: dict):
        self._hotel = hotel
        self._params = params
        nights = (params["checkout"] - params["checkin"]).days

        # clear
        while self.main_lay.count():
            item = self.main_lay.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        # hero image
        hero_img = HotelImagePlaceholder(hotel["image_color"], width=9999, height=180)
        hero_img.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.main_lay.addWidget(hero_img)

        # name + rating
        name_row = QHBoxLayout()
        name = QLabel(hotel["name"])
        name.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        name.setStyleSheet("background: transparent;")
        stars = QLabel("⭐" * hotel["stars"])
        stars.setFont(QFont("Segoe UI", 16))
        stars.setStyleSheet("background: transparent;")
        name_row.addWidget(name)
        name_row.addWidget(stars)
        name_row.addStretch()
        self.main_lay.addLayout(name_row)

        loc = QLabel(f"📍 {hotel['location']}")
        loc.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 13px; background: transparent;")
        self.main_lay.addWidget(loc)

        # tabs
        tabs = QTabWidget()
        tabs.addTab(self._make_overview_tab(hotel, nights), "Overview")
        tabs.addTab(self._make_price_compare_tab(hotel, nights), "💰 Price Comparison")
        tabs.addTab(self._make_reviews_tab(hotel), "⭐ Reviews")
        self.main_lay.addWidget(tabs)

        # booking summary
        summary = self._make_booking_summary(hotel, nights, params)
        self.main_lay.addWidget(summary)

    def _make_overview_tab(self, hotel, nights):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(14)

        if hotel["alert"]:
            al_card = QWidget()
            al_card.setStyleSheet(f"background: {ACCENT}22; border: 1px solid {ACCENT}55; border-radius: 6px;")
            al_l = QHBoxLayout(al_card)
            al_lbl = QLabel(hotel["alert"])
            al_lbl.setStyleSheet(f"color: {ACCENT}; background: transparent;")
            al_lbl.setWordWrap(True)
            al_l.addWidget(al_lbl)
            lay.addWidget(al_card)

        am_group = QGroupBox("Amenities")
        am_lay = QHBoxLayout(am_group)
        for a in hotel["amenities"]:
            am_lay.addWidget(Badge(a, SECONDARY))
        am_lay.addStretch()
        lay.addWidget(am_group)

        desc = QLabel(
            f"Experience luxury and comfort at {hotel['name']}, one of the finest hotels "
            f"in {hotel['location']}. Our rooms are designed to provide an unforgettable stay "
            f"with world-class amenities and exceptional service. Book now for {nights} nights "
            f"and enjoy exclusive Travelmania rates."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {TEXT_MUTED}; line-height: 1.6; background: transparent;")
        lay.addWidget(desc)
        lay.addStretch()
        return w

    def _make_price_compare_tab(self, hotel, nights):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        lbl = QLabel("Price comparison across major booking platforms:")
        lbl.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent;")
        lay.addWidget(lbl)

        tbl = QTableWidget(len(PRICE_COMPARISONS), 3)
        tbl.setHorizontalHeaderLabels(["Platform", "Per Night", "Total"])
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tbl.setSelectionMode(QTableWidget.SelectionMode.NoSelection)

        base = hotel["price_per_night"]
        for row, (platform, mult) in enumerate(PRICE_COMPARISONS.items()):
            price = int(base * mult)
            total = price * nights
            tbl.setItem(row, 0, QTableWidgetItem(platform.title()))
            per_item = QTableWidgetItem(f"MYR {price}")
            tot_item = QTableWidgetItem(f"MYR {total:,}")
            if platform == "travelmania":
                per_item.setForeground(QColor(SUCCESS))
                tot_item.setForeground(QColor(SUCCESS))
                tbl.item(row, 0).setText("✓ Travelmania (Best)")
                tbl.item(row, 0).setForeground(QColor(SUCCESS))
            lay.addWidget(tbl)
            tbl.setItem(row, 1, per_item)
            tbl.setItem(row, 2, tot_item)

        lay.addStretch()
        return w

    def _make_reviews_tab(self, hotel):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        rating_row = QHBoxLayout()
        big = QLabel(str(hotel["rating"]))
        big.setFont(QFont("Segoe UI", 36, QFont.Weight.Bold))
        big.setStyleSheet(f"color: {ACCENT}; background: transparent;")
        sub = QLabel(f"out of 5\n{hotel['reviews']:,} reviews")
        sub.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent;")
        rating_row.addWidget(big)
        rating_row.addWidget(sub)
        rating_row.addStretch()
        lay.addLayout(rating_row)
        lay.addWidget(Divider())

        sample_reviews = [
            ("Sarah M.", 5.0, "Absolutely stunning hotel! The service was impeccable and the views were breathtaking."),
            ("James T.", 4.5, "Great location, very clean rooms. Staff were helpful and friendly throughout our stay."),
            ("Liu Wei", 4.0, "Good value for money. Breakfast was excellent. Would definitely return on my next trip."),
        ]
        if hotel["alert"]:
            sample_reviews.append(("Anonymous", 3.0, "Pool was under maintenance which was disappointing, but everything else was fine."))

        for name, rating, text in sample_reviews:
            rev_card = CardFrame()
            rev_card.setStyleSheet(f"background: {BG_INPUT}; border: 1px solid {BORDER}; border-radius: 6px;")
            rc_lay = QVBoxLayout(rev_card)
            rc_lay.setContentsMargins(12, 10, 12, 10)
            top = QHBoxLayout()
            top.addWidget(QLabel(f"<b>{name}</b>"))
            top.addStretch()
            star_lbl = QLabel(f"{'⭐' * int(rating)} {rating}")
            star_lbl.setStyleSheet(f"color: {ACCENT}; background: transparent;")
            top.addWidget(star_lbl)
            rc_lay.addLayout(top)
            body = QLabel(text)
            body.setWordWrap(True)
            body.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent;")
            rc_lay.addWidget(body)
            lay.addWidget(rev_card)

        lay.addStretch()
        return w

    def _make_booking_summary(self, hotel, nights, params):
        card = CardFrame()
        card.setStyleSheet(f"background: {BG_INPUT}; border: 1px solid {ACCENT}55; border-radius: 10px;")
        lay = QHBoxLayout(card)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(20)

        # details
        info = QVBoxLayout()
        info.addWidget(QLabel(f"<b>{hotel['name']}</b>"))
        info.addWidget(QLabel(f"📅 {params['checkin']} → {params['checkout']}  ({nights} nights)"))
        info.addWidget(QLabel(f"👥 {params['guests']} guest(s), {params['rooms']} room(s)"))
        lay.addLayout(info, stretch=2)

        # price
        total = hotel["price_per_night"] * nights * params["rooms"]
        price_col = QVBoxLayout()
        price_col.setAlignment(Qt.AlignmentFlag.AlignRight)
        t = QLabel(f"MYR {total:,}")
        t.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        t.setStyleSheet(f"color: {ACCENT}; background: transparent;")
        t.setAlignment(Qt.AlignmentFlag.AlignRight)
        price_col.addWidget(t)
        price_col.addWidget(SubTitle("Total (taxes included)"))

        btn = QPushButton("Book Now →")
        btn.setObjectName("accent")
        btn.setFixedHeight(44)
        btn.clicked.connect(lambda: self.book_requested.emit(self._hotel, self._params))
        price_col.addWidget(btn)
        lay.addLayout(price_col, stretch=1)
        return card


class BookingFormPage(QWidget):
    confirm_requested = Signal(dict)
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hotel = {}
        self._params = {}
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # top bar
        bar = QWidget()
        bar.setStyleSheet(f"background: {BG_CARD}; border-bottom: 1px solid {BORDER};")
        bar_lay = QHBoxLayout(bar)
        bar_lay.setContentsMargins(20, 10, 20, 10)
        back = QPushButton("← Back")
        back.setObjectName("ghost")
        back.clicked.connect(self.back_requested)
        bar_lay.addWidget(back)
        bar_lay.addStretch()
        bar_lay.addWidget(QLabel("Step 1 of 2: Guest Details"))
        root.addWidget(bar)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        self.main_lay = QVBoxLayout(inner)
        self.main_lay.setContentsMargins(40, 30, 40, 40)
        self.main_lay.setSpacing(20)
        scroll.setWidget(inner)
        root.addWidget(scroll)

        # ── Personal Info ───────────────────────────
        grp1 = QGroupBox("Guest Information")
        f1 = QFormLayout(grp1)
        f1.setSpacing(12)
        self.full_name    = QLineEdit(); self.full_name.setPlaceholderText("Full name as per IC/Passport")
        self.email        = QLineEdit(); self.email.setPlaceholderText("email@example.com")
        self.phone        = QLineEdit(); self.phone.setPlaceholderText("+60 12-3456789")
        self.address      = QLineEdit(); self.address.setPlaceholderText("Residential address")
        self.passport     = QLineEdit(); self.passport.setPlaceholderText("Passport / IC number")
        self.nationality  = QComboBox()
        self.nationality.addItems(["Malaysian", "Singaporean", "Indonesian", "Thai", "Filipino", "Other"])
        f1.addRow("Full Name *", self.full_name)
        f1.addRow("Email *", self.email)
        f1.addRow("Phone *", self.phone)
        f1.addRow("Address", self.address)
        f1.addRow("Passport / IC *", self.passport)
        f1.addRow("Nationality", self.nationality)
        self.main_lay.addWidget(grp1)

        # ── ID Verification ─────────────────────────
        grp2 = QGroupBox("ID Verification")
        f2 = QVBoxLayout(grp2)
        f2.setSpacing(10)
        hint = QLabel("Upload a photo of your IC/Passport for verification.\n(Simulated — no real upload in this demo)")
        hint.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px; background: transparent;")
        hint.setWordWrap(True)
        f2.addWidget(hint)

        self.id_status = QLabel("Status: Not verified")
        self.id_status.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent;")
        verify_btn = QPushButton("🪪  Simulate ID Verification")
        verify_btn.setObjectName("ghost")
        verify_btn.clicked.connect(self._simulate_id_verify)
        row = QHBoxLayout()
        row.addWidget(verify_btn)
        row.addWidget(self.id_status)
        row.addStretch()
        f2.addLayout(row)
        self.main_lay.addWidget(grp2)

        # ── Payment ─────────────────────────────────
        grp3 = QGroupBox("Payment Details")
        f3 = QFormLayout(grp3)
        f3.setSpacing(12)
        self.card_name   = QLineEdit(); self.card_name.setPlaceholderText("Name on card")
        self.card_number = QLineEdit(); self.card_number.setPlaceholderText("1234 5678 9012 3456")
        self.card_expiry = QLineEdit(); self.card_expiry.setPlaceholderText("MM/YY")
        self.card_cvv    = QLineEdit(); self.card_cvv.setPlaceholderText("CVV")
        self.card_cvv.setMaxLength(4)
        self.card_cvv.setEchoMode(QLineEdit.EchoMode.Password)
        self.card_type   = QComboBox()
        self.card_type.addItems(["Visa", "Mastercard", "American Express", "UnionPay"])
        f3.addRow("Card Type", self.card_type)
        f3.addRow("Cardholder Name *", self.card_name)
        f3.addRow("Card Number *", self.card_number)
        f3.addRow("Expiry Date *", self.card_expiry)
        f3.addRow("CVV *", self.card_cvv)
        self.main_lay.addWidget(grp3)

        # ── Booking Summary Label ───────────────────
        self.summary_lbl = QLabel()
        self.summary_lbl.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent; font-size: 12px;")
        self.main_lay.addWidget(self.summary_lbl)

        # ── Submit ───────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.submit_btn = QPushButton("Confirm Booking & Pay →")
        self.submit_btn.setObjectName("success")
        self.submit_btn.setFixedHeight(46)
        self.submit_btn.setMinimumWidth(240)
        self.submit_btn.clicked.connect(self._submit)
        btn_row.addWidget(self.submit_btn)
        self.main_lay.addLayout(btn_row)
        self.main_lay.addStretch()

        self._id_verified = False

    def load(self, hotel: dict, params: dict):
        self._hotel  = hotel
        self._params = params
        nights = (params["checkout"] - params["checkin"]).days
        total  = hotel["price_per_night"] * nights * params["rooms"]
        self.summary_lbl.setText(
            f"Booking: {hotel['name']}  ·  {params['checkin']} – {params['checkout']}"
            f"  ·  {params['guests']} guest(s)  ·  Total: MYR {total:,}"
        )
        self._id_verified = False
        self.id_status.setText("Status: Not verified")
        self.id_status.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent;")

    def _simulate_id_verify(self):
        bar_dlg = QDialog(self)
        bar_dlg.setWindowTitle("Verifying ID…")
        bar_dlg.setFixedSize(320, 100)
        dl = QVBoxLayout(bar_dlg)
        dl.addWidget(QLabel("Contacting ID verification service…"))
        pb = QProgressBar()
        pb.setRange(0, 100)
        dl.addWidget(pb)

        def tick():
            v = pb.value() + 5
            pb.setValue(v)
            if v >= 100:
                timer.stop()
                bar_dlg.accept()

        timer = QTimer(bar_dlg)
        timer.timeout.connect(tick)
        timer.start(50)
        bar_dlg.exec()

        self._id_verified = True
        self.id_status.setText("✓ ID Verified")
        self.id_status.setStyleSheet(f"color: {SUCCESS}; font-weight: bold; background: transparent;")

    def _submit(self):
        errors = []
        if not self.full_name.text().strip():   errors.append("Full Name")
        if not self.email.text().strip():        errors.append("Email")
        if not self.phone.text().strip():        errors.append("Phone")
        if not self.passport.text().strip():     errors.append("Passport / IC")
        if not self.card_name.text().strip():    errors.append("Cardholder Name")
        if len(self.card_number.text().replace(" ", "")) < 12: errors.append("Card Number (min 12 digits)")
        if not self.card_expiry.text().strip():  errors.append("Expiry Date")
        if not self.card_cvv.text().strip():     errors.append("CVV")

        if errors:
            QMessageBox.warning(self, "Missing Information",
                                "Please fill in:\n• " + "\n• ".join(errors))
            return

        if not self._id_verified:
            res = QMessageBox.question(self, "ID Not Verified",
                "You haven't verified your ID.\nProceed without verification?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if res == QMessageBox.StandardButton.No:
                return

        # simulate payment processing
        bar_dlg = QDialog(self)
        bar_dlg.setWindowTitle("Processing Payment…")
        bar_dlg.setFixedSize(320, 110)
        dl = QVBoxLayout(bar_dlg)
        dl.addWidget(QLabel("Authorising payment, please wait…"))
        pb = QProgressBar(); pb.setRange(0, 100)
        dl.addWidget(pb)
        def tick():
            v = pb.value() + 4
            pb.setValue(v)
            if v >= 100:
                t.stop(); bar_dlg.accept()
        t = QTimer(bar_dlg); t.timeout.connect(tick); t.start(40)
        bar_dlg.exec()

        nights = (self._params["checkout"] - self._params["checkin"]).days
        total  = self._hotel["price_per_night"] * nights * self._params["rooms"]
        self.confirm_requested.emit({
            "hotel":     self._hotel,
            "params":    self._params,
            "nights":    nights,
            "total":     total,
            "guest_name": self.full_name.text().strip(),
            "email":     self.email.text().strip(),
            "passport":  self.passport.text().strip(),
            "ref":       generate_booking_ref(),
            "id_verified": self._id_verified,
        })


class ConfirmationPage(QWidget):
    new_booking = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        self.lay = QVBoxLayout(inner)
        self.lay.setContentsMargins(60, 40, 60, 40)
        self.lay.setSpacing(20)
        scroll.setWidget(inner)
        root.addWidget(scroll)

    def show_confirmation(self, booking: dict):
        # clear
        while self.lay.count():
            item = self.lay.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        # success header
        hdr = QLabel("✅  Booking Confirmed!")
        hdr.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        hdr.setStyleSheet(f"color: {SUCCESS}; background: transparent;")
        hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lay.addWidget(hdr)

        ref_lbl = QLabel(f"Booking Reference: {booking['ref']}")
        ref_lbl.setFont(QFont("Segoe UI", 14))
        ref_lbl.setStyleSheet(f"color: {ACCENT}; background: transparent;")
        ref_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lay.addWidget(ref_lbl)

        self.lay.addWidget(Divider())

        # two columns: details + QR
        cols = QHBoxLayout()
        cols.setSpacing(30)

        # left: details
        details = QGroupBox("Booking Details")
        df = QFormLayout(details)
        df.setSpacing(10)

        def add_row(lbl, val, color=TEXT_MAIN):
            v = QLabel(str(val))
            v.setStyleSheet(f"color: {color}; background: transparent;")
            df.addRow(lbl, v)

        h = booking["hotel"]
        p = booking["params"]
        add_row("Hotel:",       h["name"])
        add_row("Location:",    h["location"])
        add_row("Check-in:",    str(p["checkin"]))
        add_row("Check-out:",   str(p["checkout"]))
        add_row("Nights:",      str(booking["nights"]))
        add_row("Guests:",      str(p["guests"]))
        add_row("Rooms:",       str(p["rooms"]))
        add_row("Guest Name:",  booking["guest_name"])
        add_row("Email:",       booking["email"])
        add_row("Total Paid:",  f"MYR {booking['total']:,}", ACCENT)
        add_row("ID Verified:", "✓ Yes" if booking["id_verified"] else "✗ No",
                SUCCESS if booking["id_verified"] else ACCENT)
        cols.addWidget(details, stretch=2)

        # right: QR code
        qr_frame = QGroupBox("Hotel Check-in QR Code")
        qr_lay = QVBoxLayout(qr_frame)
        qr_data = f"TRAVELMANIA|{booking['ref']}|{h['name']}|{p['checkin']}|{p['checkout']}|{booking['guest_name']}"
        qr_pm = generate_qr_pixmap(qr_data, 200)
        qr_lbl = QLabel()
        qr_lbl.setPixmap(qr_pm)
        qr_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_lay.addWidget(qr_lbl)
        qr_note = QLabel("Present this QR at the hotel front desk")
        qr_note.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px; background: transparent;")
        qr_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qr_lay.addWidget(qr_note)
        cols.addWidget(qr_frame, stretch=1)

        self.lay.addLayout(cols)

        # refund note
        note = CardFrame()
        note.setStyleSheet(f"background: {BG_CARD}; border: 1px solid {BORDER}; border-radius: 8px;")
        nl = QHBoxLayout(note)
        nl.setContentsMargins(16, 12, 16, 12)
        nl.addWidget(QLabel("ℹ️  Free cancellation up to 48 hours before check-in.  Payment will appear as 'TRAVELMANIA' on your statement."))
        self.lay.addWidget(note)

        # new booking
        nb = QPushButton("🔍  Make Another Booking")
        nb.setObjectName("accent")
        nb.setFixedHeight(44)
        nb.setMinimumWidth(220)
        nb.clicked.connect(self.new_booking)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(nb)
        row.addStretch()
        self.lay.addLayout(row)
        self.lay.addStretch()


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Travelmania — Hotel Booking System")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 780)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.search_page = SearchPage()
        self.results_page = ResultsPage()
        self.detail_page = HotelDetailPage()
        self.booking_page = BookingFormPage()
        self.confirm_page = ConfirmationPage()

        self.stack.addWidget(self.search_page)    # 0
        self.stack.addWidget(self.results_page)   # 1
        self.stack.addWidget(self.detail_page)    # 2
        self.stack.addWidget(self.booking_page)   # 3
        self.stack.addWidget(self.confirm_page)   # 4

        # wire signals
        self.search_page.search_requested.connect(self._on_search)
        self.results_page.hotel_selected.connect(self._on_hotel_selected)
        self.results_page.back_requested.connect(lambda: self.stack.setCurrentIndex(0))
        self.detail_page.book_requested.connect(self._on_book)
        self.detail_page.back_requested.connect(lambda: self.stack.setCurrentIndex(1))
        self.booking_page.confirm_requested.connect(self._on_confirm)
        self.booking_page.back_requested.connect(lambda: self.stack.setCurrentIndex(2))
        self.confirm_page.new_booking.connect(lambda: self.stack.setCurrentIndex(0))

        self.stack.setCurrentIndex(0)

    def _on_search(self, params):
        self.results_page.show_results(params)
        self.stack.setCurrentIndex(1)

    def _on_hotel_selected(self, hotel, params):
        self.detail_page.show_detail(hotel, params)
        self.stack.setCurrentIndex(2)

    def _on_book(self, hotel, params):
        self.booking_page.load(hotel, params)
        self.stack.setCurrentIndex(3)

    def _on_confirm(self, booking):
        self.confirm_page.show_confirmation(booking)
        self.stack.setCurrentIndex(4)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(GLOBAL_STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
