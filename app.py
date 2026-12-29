"""NOVA VISION 1.0 — educational chart-study desktop app."""
# Build marker: initial Windows packaging pipeline.

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QPushButton, QComboBox, QPlainTextEdit,
    QScrollArea, QVBoxLayout, QWidget,
)

from nova_vision.analyzer import StudyInputs, analyze
from nova_vision.vision_api import describe_chart

load_dotenv()

STYLES = """
QWidget { background:#0b1020; color:#e6edf7; font-family:'Segoe UI'; font-size:13px; }
QMainWindow { background:#0b1020; }
QFrame#Panel { background:#121a2d; border:1px solid #24324b; border-radius:14px; }
QLabel#Brand { color:#f3f7ff; font-size:25px; font-weight:700; letter-spacing:2px; }
QLabel#Sub { color:#8ea4c4; font-size:12px; }
QLabel#Section { color:#8bdcff; font-size:13px; font-weight:700; }
QComboBox, QPlainTextEdit { background:#0b1324; border:1px solid #2a3b59; border-radius:8px; padding:8px; color:#e6edf7; }
QComboBox QAbstractItemView { background:#121a2d; selection-background-color:#155e75; }
QPushButton { background:#123b55; color:#eafaff; border:1px solid #1d7896; border-radius:9px; padding:10px 14px; font-weight:600; }
QPushButton:hover { background:#15516f; }
QPushButton#Secondary { background:#1a2540; border-color:#344767; }
QLabel#Result { font-size:20px; font-weight:700; color:#8bdcff; }
QLabel#Muted { color:#8294b0; }
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NOVA VISION | Chart Study")
        self.resize(1180, 780)
        self.image_path: str | None = None
        self._build_ui()

    def panel(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("Panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)
        heading = QLabel(title.upper())
        heading.setObjectName("Section")
        layout.addWidget(heading)
        return frame, layout

    def combo(self, values: list[str]) -> QComboBox:
        widget = QComboBox()
        widget.addItems(values)
        return widget

    def _build_ui(self):
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(16)

        header = QHBoxLayout()
        brand_box = QVBoxLayout()
        brand = QLabel("NOVA VISION")
        brand.setObjectName("Brand")
        subtitle = QLabel("V1.0  /  EDUCATIONAL CHART STUDY WORKSPACE")
        subtitle.setObjectName("Sub")
        brand_box.addWidget(brand)
        brand_box.addWidget(subtitle)
        header.addLayout(brand_box)
        header.addStretch()
        status = QLabel("LOCAL ANALYSIS  •  NO TRADE EXECUTION")
        status.setObjectName("Sub")
        header.addWidget(status)
        outer.addLayout(header)

        notice = QLabel("Use historical, replayed or simulated chart images only. NOVA VISION describes patterns for study; it does not monitor broker accounts or issue live trading instructions.")
        notice.setWordWrap(True)
        notice.setStyleSheet("background:#17263b; border:1px solid #294766; border-radius:9px; padding:10px; color:#b9d8ee;")
        outer.addWidget(notice)

        columns = QGridLayout()
        columns.setHorizontalSpacing(14)
        columns.setVerticalSpacing(14)
        left, left_layout = self.panel("Chart image")
        self.preview = QLabel("No chart loaded\n\nOpen a historical or simulated chart image to begin.")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumSize(470, 330)
        self.preview.setStyleSheet("background:#080d18; border:1px dashed #344767; border-radius:10px; color:#8294b0; padding:12px;")
        self.preview.setScaledContents(False)
        left_layout.addWidget(self.preview, 1)
        buttons = QHBoxLayout()
        upload = QPushButton("Open chart image")
        upload.clicked.connect(self.open_image)
        buttons.addWidget(upload)
        clear = QPushButton("Clear")
        clear.setObjectName("Secondary")
        clear.clicked.connect(self.clear_image)
        buttons.addWidget(clear)
        left_layout.addLayout(buttons)

        right, right_layout = self.panel("Strategy observations")
        self.trend = self.combo(["Unclear", "Uptrend", "Downtrend"])
        self.shape = self.combo(["Unclear", "Concave", "Convex"])
        self.level = self.combo(["None", "Support", "Resistance"])
        self.reaction = self.combo(["Not confirmed", "Upward bounce observed", "Downward bounce observed"])
        self.candle = self.combo(["None", "Bullish engulfing", "Bearish engulfing", "Bullish pin bar", "Bearish pin bar", "Other / uncertain"])
        self.volume = self.combo(["Not checked", "Higher than nearby bars", "Lower than nearby bars", "Mixed / unclear"])
        fields = [
            ("Market trend", self.trend), ("Blow Zone shape", self.shape),
            ("Relevant level", self.level), ("Observed reaction", self.reaction),
            ("Candlestick context", self.candle), ("Volume context", self.volume),
        ]
        for label_text, control in fields:
            label = QLabel(label_text)
            label.setObjectName("Muted")
            right_layout.addWidget(label)
            right_layout.addWidget(control)
        run = QPushButton("Analyse selected observations")
        run.clicked.connect(self.run_analysis)
        right_layout.addWidget(run)
        api = QPushButton("Describe image with optional AI vision")
        api.setObjectName("Secondary")
        api.clicked.connect(self.run_vision)
        right_layout.addWidget(api)
        right_layout.addStretch()

        columns.addWidget(left, 0, 0)
        columns.addWidget(right, 0, 1)
        columns.setColumnStretch(0, 3)
        columns.setColumnStretch(1, 2)
        outer.addLayout(columns, 3)

        result_panel, result_layout = self.panel("Study report")
        self.result_title = QLabel("READY FOR REVIEW")
        self.result_title.setObjectName("Result")
        result_layout.addWidget(self.result_title)
        self.report = QPlainTextEdit()
        self.report.setReadOnly(True)
        self.report.setPlaceholderText("Your educational chart-study notes will appear here.")
        self.report.setMinimumHeight(130)
        result_layout.addWidget(self.report)
        outer.addWidget(result_panel, 2)

        footer = QLabel("NOVA VISION is an educational software prototype. Image interpretation can be wrong; no output is a forecast or guarantee.")
        footer.setObjectName("Sub")
        footer.setWordWrap(True)
        outer.addWidget(footer)
        self.setCentralWidget(root)

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open historical/demo chart", "", "Images (*.png *.jpg *.jpeg *.bmp *.webp)")
        if not path:
            return
        pixmap = QPixmap(path)
        if pixmap.isNull():
            QMessageBox.warning(self, "Image error", "That image could not be opened.")
            return
        self.image_path = path
        self.preview.setPixmap(pixmap.scaled(self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.preview.setText("")
        self.report.setPlainText(f"Loaded: {Path(path).name}\nUse the observation controls to record what you see.")

    def clear_image(self):
        self.image_path = None
        self.preview.setPixmap(QPixmap())
        self.preview.setText("No chart loaded\n\nOpen a historical or simulated chart image to begin.")
        self.report.clear()
        self.result_title.setText("READY FOR REVIEW")

    def run_analysis(self):
        inputs = StudyInputs(
            trend=self.trend.currentText(),
            blow_zone_shape=self.shape.currentText(),
            level=self.level.currentText(),
            reaction=self.reaction.currentText(),
            candle_confirmation=self.candle.currentText(),
            volume_context=self.volume.currentText(),
        )
        result = analyze(inputs)
        self.result_title.setText(result["label"])
        lines = [result["explanation"], "", "OBSERVATIONS"]
        lines.extend(f"• {item}" for item in result["notes"])
        lines.extend(["", "This is a descriptive study label, not a trade recommendation or probability of profit."])
        self.report.setPlainText("\n".join(lines))

    def run_vision(self):
        if not self.image_path:
            QMessageBox.information(self, "No image", "Open a historical or simulated chart image first.")
            return
        try:
            description = describe_chart(self.image_path)
        except Exception as exc:
            QMessageBox.warning(self, "Vision API unavailable", str(exc))
            return
        self.report.setPlainText("AI IMAGE DESCRIPTION\n\n" + description + "\n\nAI descriptions can be inaccurate. Verify all observations manually.")
        self.result_title.setText("AI DESCRIPTION READY")


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLES)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
