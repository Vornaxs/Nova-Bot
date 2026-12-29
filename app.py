"""NOVA VISION 1.0 — educational chart-study desktop app."""

import sys
from pathlib import Path

from dotenv import load_dotenv
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QPushButton, QComboBox, QPlainTextEdit,
    QVBoxLayout, QWidget,
)

from nova_vision.analyzer import StudyInputs, analyze
from nova_vision.vision_api import describe_chart

load_dotenv()

STYLES = """
QWidget { background: #202326; color: #e8e8e5; font-family: "Segoe UI"; font-size: 13px; }
QMainWindow { background: #202326; }
QFrame#Panel { background: #292d30; border: 1px solid #3b4145; border-radius: 7px; }
QLabel#Brand { color: #f1f0eb; font-size: 23px; font-weight: 650; }
QLabel#Sub, QLabel#Muted { color: #a9adae; }
QLabel#Section { color: #d7d8d4; font-size: 12px; font-weight: 650; }
QComboBox, QPlainTextEdit { background: #1d2022; border: 1px solid #454b4f; border-radius: 4px; padding: 7px; color: #ededeb; }
QComboBox:focus, QPlainTextEdit:focus { border-color: #9aab9f; }
QComboBox QAbstractItemView { background: #292d30; selection-background-color: #48564e; }
QPushButton { background: #52675a; color: #ffffff; border: 1px solid #718477; border-radius: 4px; padding: 9px 12px; }
QPushButton:hover { background: #607766; }
QPushButton#Secondary { background: #343a3d; border-color: #50585c; }
QLabel#Result { font-size: 17px; font-weight: 650; color: #d9e2d9; }
QLabel#Preview { background: #191c1e; border: 1px dashed #555d60; border-radius: 4px; color: #a9adae; padding: 8px; }
"""


class ChartPreview(QLabel):
    """Keep the source pixmap and scale it whenever the preview area changes."""

    def __init__(self):
        super().__init__("No chart loaded\n\nOpen a historical or simulated chart image to begin.")
        self._source = QPixmap()
        self.setObjectName("Preview")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(420, 300)
        self.setScaledContents(False)
        self.setWordWrap(True)

    def set_image(self, pixmap: QPixmap):
        self._source = pixmap
        self._refresh()

    def clear_image(self):
        self._source = QPixmap()
        self.setPixmap(QPixmap())
        self.setText("No chart loaded\n\nOpen a historical or simulated chart image to begin.")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh()

    def _refresh(self):
        if not self._source.isNull():
            self.setText("")
            self.setPixmap(self._source.scaled(
                self.contentsRect().size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NOVA VISION — Chart Study")
        self.resize(1120, 760)
        self.image_path: str | None = None
        self._build_ui()

    def panel(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("Panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(9)
        heading = QLabel(title)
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
        outer.setContentsMargins(20, 18, 20, 18)
        outer.setSpacing(12)

        header = QHBoxLayout()
        brand_box = QVBoxLayout()
        brand = QLabel("NOVA VISION")
        brand.setObjectName("Brand")
        subtitle = QLabel("CHART STUDY  /  VERSION 1.0")
        subtitle.setObjectName("Sub")
        brand_box.addWidget(brand)
        brand_box.addWidget(subtitle)
        header.addLayout(brand_box)
        header.addStretch()
        status = QLabel("Offline analysis available")
        status.setObjectName("Sub")
        header.addWidget(status)
        outer.addLayout(header)

        notice = QLabel(
            "Study historical, replayed or simulated charts. This application does not connect to broker accounts, "
            "monitor live broker windows, execute trades or produce live trading instructions."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("background:#303638; border:1px solid #485154; border-radius:4px; padding:9px; color:#d2d8d5;")
        outer.addWidget(notice)

        columns = QGridLayout()
        columns.setHorizontalSpacing(12)
        columns.setVerticalSpacing(12)
        left, left_layout = self.panel("Chart")
        self.preview = ChartPreview()
        left_layout.addWidget(self.preview, 1)
        buttons = QHBoxLayout()
        upload = QPushButton("Open image")
        upload.clicked.connect(self.open_image)
        buttons.addWidget(upload)
        clear = QPushButton("Clear image")
        clear.setObjectName("Secondary")
        clear.clicked.connect(self.clear_image)
        buttons.addWidget(clear)
        left_layout.addLayout(buttons)

        right, right_layout = self.panel("Record observations")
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

        run = QPushButton("Review observations")
        run.clicked.connect(self.run_analysis)
        right_layout.addWidget(run)
        api = QPushButton("Describe chart with AI")
        api.setObjectName("Secondary")
        api.setToolTip("Sends the selected image to the AI provider configured in your local .env file.")
        api.clicked.connect(self.run_vision)
        right_layout.addWidget(api)
        right_layout.addStretch()

        columns.addWidget(left, 0, 0)
        columns.addWidget(right, 0, 1)
        columns.setColumnStretch(0, 3)
        columns.setColumnStretch(1, 2)
        outer.addLayout(columns, 3)

        result_panel, result_layout = self.panel("Study notes")
        self.result_title = QLabel("No review yet")
        self.result_title.setObjectName("Result")
        result_layout.addWidget(self.result_title)
        self.report = QPlainTextEdit()
        self.report.setReadOnly(True)
        self.report.setPlaceholderText("Load a chart and record the observations you want to review.")
        self.report.setMinimumHeight(125)
        result_layout.addWidget(self.report)
        outer.addWidget(result_panel, 2)

        footer = QLabel("Observations are entered by you; the app does not automatically detect chart structures. AI image descriptions may be inaccurate.")
        footer.setObjectName("Sub")
        footer.setWordWrap(True)
        outer.addWidget(footer)
        self.setCentralWidget(root)

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open historical or simulated chart", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)",
        )
        if not path:
            return
        pixmap = QPixmap(path)
        if pixmap.isNull():
            QMessageBox.warning(self, "Image error", "That image could not be opened.")
            return
        self.image_path = path
        self.preview.set_image(pixmap)
        self.report.setPlainText(
            f"Loaded: {Path(path).name}\n\nRecord the visible observations, then review them."
        )
        self.result_title.setText("Ready for review")

    def clear_image(self):
        self.image_path = None
        self.preview.clear_image()
        self.report.clear()
        self.result_title.setText("No review yet")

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
        lines = [result["explanation"], "", "RECORDED OBSERVATIONS"]
        lines.extend(f"- {item}" for item in result["notes"])
        lines.extend([
            "",
            "This is a descriptive review of manually selected observations, not a forecast, trade instruction or probability of profit.",
        ])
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
        self.report.setPlainText(
            "AI IMAGE DESCRIPTION\n\n" + description
            + "\n\nThis description was generated by an external AI service. Verify observations manually."
        )
        self.result_title.setText("AI description ready")


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLES)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
