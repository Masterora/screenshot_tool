from PyQt5.QtGui import QPixmap, QPainter, QPen, QColor, QIcon
from PyQt5.QtCore import Qt


def create_app_icon():
    sizes = [16, 32, 48, 64, 128, 256]
    icon = QIcon()

    for size in sizes:
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        scale = size / 64

        pen_width = max(2, int(4 * scale))
        painter.setPen(QPen(QColor(0, 150, 255), pen_width))
        painter.setBrush(QColor(0, 150, 255, 150))

        margin = int(8 * scale)
        body_height = int(38 * scale)
        painter.drawRoundedRect(
            margin, int(18 * scale),
            size - 2 * margin, body_height,
            int(6 * scale), int(6 * scale)
        )

        painter.setBrush(QColor(0, 150, 255))
        painter.drawRect(
            int(22 * scale), int(12 * scale),
            int(20 * scale), int(10 * scale)
        )

        painter.setPen(QPen(QColor(255, 255, 255), max(2, int(3 * scale))))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(
            int(22 * scale), int(28 * scale),
            int(20 * scale), int(20 * scale)
        )

        painter.end()

        icon.addPixmap(pixmap)

    icon.pixmap(256, 256).save("screenshot_tool.ico")
    print("Icon created: screenshot_tool.ico")


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication

    app = QApplication([])
    create_app_icon()
