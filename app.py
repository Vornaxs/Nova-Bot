"""NOVA VISION — private, local desktop chart-study workspace."""

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QMessageBox, QPushButton, QComboBox,
    QPlainTextEdit, QVBoxLayout, QWidget,
)

from nova_vision.analyzer import StudyInputs, analyze
from nova_vision.vision_api import describe_chart

STYLES = """
QWidget { background: #202326; color: #e8e8e5; font-family: "Segoe UI"; font-size: 13px; }
QMainWindow { background: #202326; }
QFrame#Panel { background: #292d30; border: 1px solid #3b4145; border-radius: 7px; }
QLabel#Brand { color: #f1f0eb; font-size: 23px; font-weight: 650; }
QLabel#Sub, QLabel#Muted { color: #a9adae; }
QLabel#Section { color: #d7d8d4; font-size: 12px; font-weight: 650; }
QComboBox, QLineEdit, QPlainTextEdit { background: #1d2022; border: 1px solid #454b4f; border-radius: 4px; padding: 7px; color: #ededeb; }
QComboBox:focus, QLineEdit:focus, QPlainTextEdit:focus { border-color: #9aab9f; }
QComboBox QAbstractItemView { background: #292d30; selection-background-color: #48564e; }
QPushButton { background: #52675a; color: #ffffff; border: 1px solid #718477; border-radius: 4px; padding: 9px 12px; }
QPushButton:hover { background: #607766; }
QPushButton:disabled { background: #3a4140; color: #9ba39e; }
QPushButton#Secondary { background: #343a3d; border-color: #50585c; }
QLabel#Result { font-size: 17px; font-weight: 650; color: #d9e2d9; }
QLabel#Preview { background: #191c1e; border: 1px dashed #555d60; border-radius: 4px; color: #a9adae; padding: 8px; }
"""


class ChartPreview(QLabel):
    def __init__(self):
        super().__init__("No chart loaded\n\nOpen a historical or simulated chart image to begin.")
        self._source = QPixmap()
        self.setObjectName("Preview")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(420, 300)
        self.setWordWrap(True)

    def set_image(self, pixmap):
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
        self.setWindowTitle("NOVA VISION — Private Chart Study")
        self.resize(1180, 820)
        self.image_path = None
        self._build_ui()

    def panel(self, heading):
        frame = QFrame()
        frame.setObjectName("Panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(9)
        label = QLabel(heading)
        label.setObjectName("Section")
        layout.addWidget(label)
        return frame, layout

    def combo(self, values):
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
        subtitle = QLabel("PRIVATE CHART STUDY  /  LOCAL DESKTOP VERSION")
        subtitle.setObjectName("Sub")
        brand_box.addWidget(brand)
        brand_box.addWidget(subtitle)
        header.addLayout(brand_box)
        header.addStretch()
        status = QLabel("Runs on this computer")
        status.setObjectName("Sub")
        header.addWidget(status)
        outer.addLayout(header)

        notice = QLabel(
            "Use historical or simulated charts for study. The app does not connect to broker accounts, "
            "watch broker windows, place trades or produce live trading instructions. AI image requests "
            "send the selected image to the provider configured below."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("background:#303638; border:1px solid #485154; border-radius:4px; padding:9px; color:#d2d8d5;")
        outer.addWidget(notice)

        columns = QGridLayout()
        columns.setHorizontalSpacing(12)
        columns.setVerticalSpacing(12)

        left, left_layout = self.panel("Chart image")
        self.preview = ChartPreview()
        left_layout.addWidget(self.preview, 1)
        buttons = QHBoxLayout()
        upload = QPushButton("Open image")
        upload.clicked.connect(self.open_image)
        buttons.addWidget(upload)
        clear = QPushButton("Remove image")
        clear.setObjectName("Secondary")
        clear.clicked.connect(self.clear_image)
        buttons.addWidget(clear)
        left_layout.addLayout(buttons)

        right, right_layout = self.panel("Record observations")
        self.trend = self.combo(["Unclear", "Uptrend", "Downtrend", "Sideways"])
        self.shape = self.combo(["Unclear", "Concave", "Convex"])
        self.level = self.combo(["None", "Support", "Resistance"])
        self.reaction = self.combo(["Not confirmed", "Upward bounce observed", "Downward bounce observed"])
        self.candle = self.combo(["None", "Bullish engulfing", "Bearish engulfing", "Bullish pin bar", "Bearish pin bar", "Other / uncertain"])
        self.volume = self.combo(["Not checked", "Higher than nearby bars", "Lower than nearby bars", "Mixed / unclear"])
        for text, control in [
            ("Market trend", self.trend), ("Blow Zone shape", self.shape),
            ("Relevant level", self.level), ("Observed reaction", self.reaction),
            ("Candlestick context", self.candle), ("Volume context", self.volume),
        ]:
            label = QLabel(text)
            label.setObjectName("Muted")
            right_layout.addWidget(label)
            right_layout.addWidget(control)

        review = QPushButton("Review observations")
        review.clicked.connect(self.run_analysis)
        right_layout.addWidget(review)
        right_layout.addStretch()
        columns.addWidget(left, 0, 0)
        columns.addWidget(right, 0, 1)
        columns.setColumnStretch(0, 3)
        columns.setColumnStretch(1, 2)
        outer.addLayout(columns, 3)

        api_panel, api_layout = self.panel("Optional AI image description")
        api_layout.addWidget(QLabel("Provider endpoint"))
        self.endpoint = QLineEdit()
        self.endpoint.setPlaceholderText("https://api.provider.com/v1")
        api_layout.addWidget(self.endpoint)
        api_layout.addWidget(QLabel("Vision model"))
        self.model = QLineEdit()
        self.model.setPlaceholderText("Enter the exact vision model name")
        api_layout.addWidget(self.model)
        api_layout.addWidget(QLabel("API key"))
        self.api_key = QLineEdit()
        self.api_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key.setPlaceholderText("Paste your private API key")
        api_layout.addWidget(self.api_key)
        api_note = QLabel("Credentials stay in this window's memory and are cleared when you close the app. They are not written to the repository or a settings file.")
        api_note.setObjectName("Sub")
        api_note.setWordWrap(True)
        api_layout.addWidget(api_note)
        self.describe_button = QPushButton("Describe chart with AI")
        self.describe_button.setObjectName("Secondary")
        self.describe_button.clicked.connect(self.run_vision)
        api_layout.addWidget(self.describe_button)
        outer.addWidget(api_panel)

        result_panel, result_layout = self.panel("Study report")
        self.result_title = QLabel("No review yet")
        self.result_title.setObjectName("Result")
        result_layout.addWidget(self.result_title)
        self.report = QPlainTextEdit()
        self.report.setReadOnly(True)
        self.report.setPlaceholderText("Load a chart and record the observations you want to review.")
        self.report.setMinimumHeight(130)
        result_layout.addWidget(self.report)
        outer.addWidget(result_panel, 2)

        footer = QLabel("NOVA VISION is an educational chart-study tool. AI descriptions may be inaccurate; verify observations yourself.")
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
        self.report.setPlainText(f"Loaded: {Path(path).name}\n\nRecord the visible observations, then review them.")
        self.result_title.setText("Chart ready")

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
        lines.extend(["", "Descriptive study only; this is not a forecast or trade instruction."])
        self.report.setPlainText("\n".join(lines))

    def run_vision(self):
        if not self.image_path:
            QMessageBox.information(self, "No image", "Open a historical or simulated chart image first.")
            return
        endpoint = self.endpoint.text().strip()
        model = self.model.text().strip()
        key = self.api_key.text().strip()
        if not endpoint or not model or not key:
            QMessageBox.information(self, "API details needed", "Enter your provider endpoint, vision model and API key.")
            return
        self.describe_button.setEnabled(False)
        self.describe_button.setText("Requesting description…")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            description = describe_chart(self.image_path, endpoint, key, model)
        except Exception as exc:
            QMessageBox.warning(self, "Vision API unavailable", str(exc))
        else:
            self.report.setPlainText(
                "AI IMAGE DESCRIPTION\n\n" + description
                + "\n\nAI-generated descriptions can be inaccurate. Verify observations manually."
            )
            self.result_title.setText("AI description ready")
        finally:
            QApplication.restoreOverrideCursor()
            self.describe_button.setEnabled(True)
            self.describe_button.setText("Describe chart with AI")

    def closeEvent(self, event):
        self.api_key.clear()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLES)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
