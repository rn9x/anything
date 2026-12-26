import math
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import QTimer, Qt, QRectF
from PyQt5.QtGui import QPainter, QColor, QBrush, QLinearGradient


class StitchWaveformVisualizer(QWidget):

    def __init__(self, parent=None, bar_count=15):
        super().__init__(parent)

        self.bar_count = bar_count
        self.is_playing = False

        self.bars = [0.12] * bar_count
        self.target_bars = [0.12] * bar_count
        self.ambient_time = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(16)

        self.setFixedHeight(24)
        self.setMinimumWidth(180)

    def set_playing(self, playing):
        self.is_playing = playing

    def update_bars(self, values):
        for i in range(min(len(values), self.bar_count)):

            raw = float(values[i]) / 100.0

            freq_balance = (
                0.8 +
                (i / max(1, self.bar_count - 1)) * 0.4
            )

            dynamic_val = math.pow(raw, 1.2) * freq_balance

            val = 0.12 + dynamic_val * 0.55

            self.target_bars[i] = min(
                0.95,
                max(0.12, val)
            )

    def update_animation(self):
        self.ambient_time += 0.05

        for i in range(self.bar_count):

            decay = (
                0.35
                if self.target_bars[i] > self.bars[i]
                else 0.25
            )

            self.bars[i] = (
                self.bars[i] * (1.0 - decay)
                + self.target_bars[i] * decay
            )

            if not self.is_playing:

                phase = self.ambient_time + i * 0.35

                amplitude = (
                    0.4
                    + math.sin(phase) * 0.2
                    + math.cos(phase * 0.6) * 0.1
                )

                self.bars[i] = max(
                    0.12,
                    min(0.9, amplitude)
                )

                self.target_bars[i] = 0.12

        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        bar_w = 3.0
        gap = 4.0

        total_width = (
            self.bar_count * bar_w
            + (self.bar_count - 1) * gap
        )

        start_x = (w - total_width) / 2.0

        # Doomsday Green Gradient
        gradient = QLinearGradient(0, 0, 0, h)

        gradient.setColorAt(
            0.0,
            QColor("#8BFFAC")
        )

        gradient.setColorAt(
            0.45,
            QColor("#35D66F")
        )

        gradient.setColorAt(
            1.0,
            QColor("#168A45")
        )

        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)

        for i in range(self.bar_count):

            bar_height = self.bars[i] * h

            x = start_x + i * (bar_w + gap)
            y = (h - bar_height) / 2.0

            painter.drawRoundedRect(
                QRectF(x, y, bar_w, bar_height),
                1.5,
                1.5
            )

