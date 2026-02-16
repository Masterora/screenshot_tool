import sys
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QMenu, QAction,
                             QFileDialog, QColorDialog, QMessageBox, QDialog,
                             QVBoxLayout, QHBoxLayout, QPushButton, QSystemTrayIcon)
from PyQt5.QtCore import Qt, QRect, QPoint, pyqtSignal, QTimer, QSettings
from PyQt5.QtGui import (QPainter, QPen, QPixmap, QColor, QKeySequence, QIcon)
from datetime import datetime
import os
import traceback


class ShortcutRecorder(QWidget):
    shortcut_recorded = pyqtSignal(str)

    def __init__(self, parent=None, current_shortcut="Ctrl+Shift+A"):
        super().__init__(parent)
        self.current_shortcut = current_shortcut
        self.recording = False
        self.keys = set()
        self.recorded_keys = []

        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumHeight(140)
        self.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 3px solid #0096FF;
                border-radius: 10px;
                padding: 20px;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        self.label = QLabel(current_shortcut)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("border: none; font-weight: bold; color: #0096FF; font-size: 28px; min-height: 50px;")
        layout.addWidget(self.label)

        self.hint_label = QLabel("Click to start recording")
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setStyleSheet("border: none; color: #999; font-size: 14px;")
        layout.addWidget(self.hint_label)

        self.setLayout(layout)

    def mousePressEvent(self, event):
        self.start_recording()

    def start_recording(self):
        self.recording = True
        self.keys = set()
        self.recorded_keys = []
        self.label.setText("Press shortcut keys...")
        self.label.setStyleSheet("border: none; color: #FF6B6B; font-weight: bold; font-size: 28px; min-height: 50px;")
        self.hint_label.setText("Hold all keys then release")
        self.setFocus()

    def keyPressEvent(self, event):
        if not self.recording or event.isAutoRepeat():
            return

        key_text = self.get_key_text(event)
        if key_text:
            self.keys.add(key_text)
            self.update_display()

    def keyReleaseEvent(self, event):
        if not self.recording or event.isAutoRepeat():
            return

        if self.keys and not self.recorded_keys:
            self.recorded_keys = list(self.keys)

        key_text = self.get_key_text(event)
        if key_text:
            self.keys.discard(key_text)

        if not self.keys and self.recorded_keys:
            self.finish_recording()

    def get_key_text(self, event):
        key = event.key()

        modifiers = {
            Qt.Key_Control: "Ctrl",
            Qt.Key_Shift: "Shift",
            Qt.Key_Alt: "Alt",
            Qt.Key_Meta: "Meta"
        }
        if key in modifiers:
            return modifiers[key]

        text = event.text()
        if text and text.isprintable() and not text.isspace():
            return text.upper()

        seq = QKeySequence(key)
        seq_text = seq.toString()

        special = {
            "Return": "Enter",
            "Escape": "Esc",
            "PgUp": "PageUp",
            "PgDown": "PageDown",
            "Backspace": "Backspace",
            "Delete": "Delete",
            "Insert": "Insert",
            "Home": "Home",
            "End": "End",
            "Tab": "Tab",
            "Space": "Space",
            "Up": "Up",
            "Down": "Down",
            "Left": "Left",
            "Right": "Right"
        }

        return special.get(seq_text, seq_text) if seq_text else None

    def update_display(self):
        if self.keys:
            def sort_key(k):
                order = {"Ctrl": 0, "Shift": 1, "Alt": 2, "Meta": 3}
                return (order.get(k, 4), k)

            sorted_keys = sorted(self.keys, key=sort_key)
            self.label.setText("+".join(sorted_keys))

    def finish_recording(self):
        modifiers = {"Ctrl", "Shift", "Alt", "Meta"}
        if all(k in modifiers for k in self.recorded_keys):
            self.label.setText(self.current_shortcut)
            self.label.setStyleSheet(
                "border: none; color: #0096FF; font-weight: bold; font-size: 28px; min-height: 50px;")
            self.hint_label.setText("⚠️ Non-modifier key required")
            self.recording = False
            QTimer.singleShot(2000, lambda: self.hint_label.setText("Click to re-record"))
            return

        def sort_key(k):
            order = {"Ctrl": 0, "Shift": 1, "Alt": 2, "Meta": 3}
            return (order.get(k, 4), k)

        sorted_keys = sorted(self.recorded_keys, key=sort_key)
        shortcut = "+".join(sorted_keys)

        self.current_shortcut = shortcut
        self.label.setText(shortcut)
        self.label.setStyleSheet("border: none; color: #0096FF; font-weight: bold; font-size: 28px; min-height: 50px;")
        self.hint_label.setText("✅ Completed")
        self.recording = False

        self.shortcut_recorded.emit(shortcut)
        QTimer.singleShot(1500, lambda: self.hint_label.setText("Click to re-record"))

    def get_shortcut(self):
        return self.current_shortcut


class SettingsDialog(QDialog):

    def __init__(self, parent=None, current_shortcut="Ctrl+Shift+A"):
        super().__init__(parent)
        self.setWindowTitle("Set Shortcut Key")
        self.setModal(True)
        self.setFixedSize(650, 480)

        self.setStyleSheet("""
            QDialog { background-color: #f5f5f5; }
            QLabel { color: #333; font-size: 15px; }
            QPushButton {
                background-color: #0096FF;
                color: white;
                border: none;
                padding: 15px 30px;
                font-size: 16px;
                border-radius: 8px;
                font-weight: bold;
                min-width: 110px;
            }
            QPushButton:hover { background-color: #0080DD; }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(30)
        layout.setContentsMargins(45, 45, 45, 45)

        title = QLabel("⌨️ Set Screenshot Shortcut")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #0096FF;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        info = QLabel("Click the area below, press shortcut combination then release")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("color: #666; font-size: 15px;")
        layout.addWidget(info)

        self.recorder = ShortcutRecorder(self, current_shortcut)
        layout.addWidget(self.recorder)

        layout.addStretch()

        btn_layout = QHBoxLayout()

        reset_btn = QPushButton("🔄 Reset Default")
        reset_btn.clicked.connect(self.reset_default)
        reset_btn.setStyleSheet("QPushButton { background-color: #FF9800; min-width: 130px; }")
        btn_layout.addWidget(reset_btn)

        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("QPushButton { background-color: #999; }")
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("✅ Save")
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def reset_default(self):
        self.recorder.current_shortcut = "Ctrl+Shift+A"
        self.recorder.label.setText("Ctrl+Shift+A")
        self.recorder.hint_label.setText("Click to re-record")

    def get_shortcut(self):
        return self.recorder.get_shortcut()


class FloatingButton(QWidget):
    clicked = pyqtSignal()
    show_main = pyqtSignal()
    quit_app = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(70, 70)

        self.dragging = False
        self.drag_start_pos = QPoint()
        self.drag_pos = QPoint()
        self.hovered = False
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)

        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - 90, screen.height() - 170)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self.hovered:
            painter.setBrush(QColor(0, 0, 0, 30))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(4, 4, 62, 62)

        color = QColor(0, 150, 255) if self.hovered else QColor(0, 120, 215)
        painter.setBrush(color)
        painter.setPen(QPen(QColor(255, 255, 255), 3))
        painter.drawEllipse(5, 5, 60, 60)

        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(20, 27, 30, 20, 3, 3)
        painter.drawRect(29, 21, 12, 6)
        painter.drawEllipse(28, 32, 14, 14)
        painter.drawEllipse(31, 35, 8, 8)

    def enterEvent(self, event):
        self.hovered = True
        self.update()

    def leaveEvent(self, event):
        self.hovered = False
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_start_pos = event.globalPos()
            self.drag_pos = event.globalPos() - self.pos()
        elif event.button() == Qt.RightButton:
            self.show_menu(event.pos())

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.dragging:
                move_distance = (event.globalPos() - self.drag_start_pos).manhattanLength()
                self.dragging = False

                if move_distance < 5:
                    self.clicked.emit()

    def show_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 5px;
            }
            QMenu::item {
                padding: 10px 30px;
                border-radius: 3px;
            }
            QMenu::item:selected {
                background-color: #0096FF;
                color: white;
            }
        """)

        screenshot_action = QAction("📸 Screenshot-tool", self)
        screenshot_action.triggered.connect(self.clicked.emit)
        menu.addAction(screenshot_action)

        menu.addSeparator()

        show_action = QAction("🏠 Main Window", self)
        show_action.triggered.connect(self.show_main.emit)
        menu.addAction(show_action)

        hide_action = QAction("👁️ Hide", self)
        hide_action.triggered.connect(self.hide)
        menu.addAction(hide_action)

        menu.addSeparator()

        quit_action = QAction("❌ Quit", self)
        quit_action.triggered.connect(self.quit_app.emit)
        menu.addAction(quit_action)

        menu.exec_(self.mapToGlobal(pos))


class ScreenshotSelector(QWidget):
    screenshot_taken = pyqtSignal(QPixmap, QRect)

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        screen = QApplication.primaryScreen()
        self.screenshot = screen.grabWindow(0)
        geometry = screen.geometry()
        self.setGeometry(geometry)
        self.offset = geometry.topLeft()

        self.begin = QPoint()
        self.end = QPoint()
        self.selecting = False
        self.setCursor(Qt.CrossCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))

        if self.selecting:
            rect = QRect(self.begin, self.end).normalized()

            painter.setCompositionMode(QPainter.CompositionMode_Source)
            painter.drawPixmap(rect, self.screenshot, rect)

            painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
            painter.setPen(QPen(QColor(0, 150, 255), 2))
            painter.drawRect(rect)

            text = f"{rect.width()} × {rect.height()}"
            painter.setPen(QColor(255, 255, 255))
            x, y = rect.x(), rect.y() - 8
            if y < 20:
                y = rect.y() + 20
            text_rect = painter.fontMetrics().boundingRect(text)
            text_rect.moveTopLeft(QPoint(x, y - text_rect.height()))
            text_rect.adjust(-4, -2, 4, 2)
            painter.fillRect(text_rect, QColor(0, 150, 255))
            painter.drawText(x, y, text)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.begin = self.end = event.pos()
            self.selecting = True
            self.update()

    def mouseMoveEvent(self, event):
        if self.selecting:
            self.end = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.selecting = False
            rect = QRect(self.begin, self.end).normalized()

            if rect.width() > 10 and rect.height() > 10:
                cropped = self.screenshot.copy(rect)
                global_rect = QRect(
                    rect.x() + self.offset.x(),
                    rect.y() + self.offset.y(),
                    rect.width(),
                    rect.height()
                )
                self.screenshot_taken.emit(cropped, global_rect)
            self.close()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()


class FloatingScreenshot(QLabel):

    def __init__(self, pixmap, position=None):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.original = pixmap
        self.current = pixmap.copy()
        self.scale = 1.0
        self.editing = False

        self.drawing = False
        self.last_point = QPoint()
        self.pen_color = QColor(255, 0, 0)
        self.pen_width = 3
        self.draw_mode = "pen"
        self.start_point = QPoint()
        self.temp = None

        self.drag_pos = QPoint()

        self.update_display()
        if position:
            self.move(position.x(), position.y())
        self.setCursor(Qt.OpenHandCursor)

    def update_display(self):
        try:
            pixmap = self.current if self.editing else self.original
            size = pixmap.size() * self.scale
            scaled = pixmap.scaled(size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setPixmap(scaled)
            self.resize(scaled.size())
        except Exception as e:
            print(f"Update display error: {e}")
            traceback.print_exc()

    def wheelEvent(self, event):
        try:
            if not self.editing:
                delta = event.angleDelta().y()
                change = 1.1 if delta > 0 else 0.9
                new_scale = self.scale * change

                if 0.1 <= new_scale <= 5.0:
                    old_pos = self.pos()
                    mouse_pos = event.pos()
                    self.scale = new_scale
                    self.update_display()
                    new_x = old_pos.x() - int(mouse_pos.x() * (change - 1))
                    new_y = old_pos.y() - int(mouse_pos.y() * (change - 1))
                    self.move(new_x, new_y)
        except Exception as e:
            print(f"Zoom error: {e}")
            traceback.print_exc()

    def mousePressEvent(self, event):
        try:
            if event.button() == Qt.LeftButton:
                if self.editing:
                    self.drawing = True
                    self.last_point = self.map_to_pixmap(event.pos())
                    self.start_point = self.last_point
                    self.temp = self.current.copy()
                else:
                    self.drag_pos = event.globalPos() - self.pos()
                    self.setCursor(Qt.ClosedHandCursor)
            elif event.button() == Qt.RightButton:
                self.show_menu(event.pos())
        except Exception as e:
            print(f"Mouse press error: {e}")
            traceback.print_exc()

    def mouseMoveEvent(self, event):
        try:
            if event.buttons() == Qt.LeftButton:
                if self.editing and self.drawing:
                    end = self.map_to_pixmap(event.pos())
                    if self.draw_mode == "pen":
                        self.draw_line(end)
                    else:
                        self.draw_shape_preview(end)
                elif not self.editing:
                    self.move(event.globalPos() - self.drag_pos)
        except Exception as e:
            print(f"Mouse move error: {e}")
            traceback.print_exc()

    def mouseReleaseEvent(self, event):
        try:
            if event.button() == Qt.LeftButton:
                if self.editing and self.drawing:
                    self.drawing = False
                    if self.draw_mode != "pen":
                        self.draw_shape_final(self.map_to_pixmap(event.pos()))
                else:
                    self.setCursor(Qt.OpenHandCursor)
        except Exception as e:
            print(f"Mouse release error: {e}")
            traceback.print_exc()

    def map_to_pixmap(self, pos):
        return QPoint(int(pos.x() / self.scale), int(pos.y() / self.scale))

    def draw_line(self, end):
        try:
            painter = QPainter(self.current)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(self.pen_color, self.pen_width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawLine(self.last_point, end)
            painter.end()
            self.last_point = end
            self.update_display()
        except Exception as e:
            print(f"Draw line error: {e}")
            traceback.print_exc()

    def draw_shape_preview(self, end):
        try:
            self.current = self.temp.copy()
            painter = QPainter(self.current)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(self.pen_color, self.pen_width, Qt.SolidLine))

            if self.draw_mode == "line":
                painter.drawLine(self.start_point, end)
            elif self.draw_mode == "rect":
                painter.drawRect(QRect(self.start_point, end).normalized())
            elif self.draw_mode == "ellipse":
                painter.drawEllipse(QRect(self.start_point, end).normalized())
            elif self.draw_mode == "arrow":
                self.draw_arrow(painter, self.start_point, end)
            painter.end()
            self.update_display()
        except Exception as e:
            print(f"Preview shape error: {e}")
            traceback.print_exc()

    def draw_shape_final(self, end):
        try:
            painter = QPainter(self.current)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(self.pen_color, self.pen_width, Qt.SolidLine))

            if self.draw_mode == "line":
                painter.drawLine(self.start_point, end)
            elif self.draw_mode == "rect":
                painter.drawRect(QRect(self.start_point, end).normalized())
            elif self.draw_mode == "ellipse":
                painter.drawEllipse(QRect(self.start_point, end).normalized())
            elif self.draw_mode == "arrow":
                self.draw_arrow(painter, self.start_point, end)
            painter.end()
            self.update_display()
        except Exception as e:
            print(f"Final draw error: {e}")
            traceback.print_exc()

    def draw_arrow(self, painter, start, end):
        try:
            import math
            painter.drawLine(start, end)
            angle = math.atan2(end.y() - start.y(), end.x() - start.x())
            size = 15
            p1 = QPoint(int(end.x() - size * math.cos(angle - math.pi / 6)),
                        int(end.y() - size * math.sin(angle - math.pi / 6)))
            p2 = QPoint(int(end.x() - size * math.cos(angle + math.pi / 6)),
                        int(end.y() - size * math.sin(angle + math.pi / 6)))
            painter.drawLine(end, p1)
            painter.drawLine(end, p2)
        except Exception as e:
            print(f"Draw arrow error: {e}")
            traceback.print_exc()

    def show_menu(self, pos):
        try:
            menu = QMenu(self)
            menu.setStyleSheet("""
                QMenu {
                    background-color: white;
                    border: 1px solid #ccc;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 8px 25px;
                    border-radius: 3px;
                }
                QMenu::item:selected {
                    background-color: #0096FF;
                    color: white;
                }
            """)

            if not self.editing:
                menu.addAction(QAction("✏️ Edit", self, triggered=self.enter_edit))
                menu.addSeparator()
                menu.addAction(QAction("📋 Copy", self, triggered=self.copy_clip))
                menu.addAction(QAction("💾 Save", self, triggered=self.save_file))
                menu.addSeparator()
                menu.addAction(QAction("🔍 Reset", self, triggered=self.reset_scale))
                menu.addSeparator()
                menu.addAction(QAction("❌ Close", self, triggered=self.close))
            else:
                tool_menu = menu.addMenu("🎨 Tools")
                for name, mode in [("✏️ Pen", "pen"), ("📏 Line", "line"), ("⬜ Rectangle", "rect"), ("⭕ Ellipse", "ellipse"),
                                   ("➡️ Arrow", "arrow")]:
                    action = QAction(name, self)
                    action.triggered.connect(lambda checked, m=mode: setattr(self, 'draw_mode', m))
                    tool_menu.addAction(action)

                menu.addAction(QAction("🎨 Color", self, triggered=self.choose_color))

                width_menu = menu.addMenu("📏 Width")
                for w in [1, 2, 3, 5, 8, 10]:
                    action = QAction(f"{w}px", self)
                    action.triggered.connect(lambda checked, width=w: setattr(self, 'pen_width', width))
                    width_menu.addAction(action)

                menu.addSeparator()
                menu.addAction(QAction("🔄 Reset", self, triggered=self.reset_edit))
                menu.addSeparator()
                menu.addAction(QAction("✅ Done", self, triggered=self.exit_edit))

            menu.exec_(self.mapToGlobal(pos))
        except Exception as e:
            print(f"Show menu error: {e}")
            traceback.print_exc()

    def enter_edit(self):
        try:
            self.editing = True
            self.scale = 1.0
            self.current = self.original.copy()
            self.update_display()
            self.setCursor(Qt.CrossCursor)
        except Exception as e:
            print(f"Enter edit mode error: {e}")
            traceback.print_exc()

    def exit_edit(self):
        try:
            self.editing = False
            self.original = self.current.copy()
            self.update_display()
            self.setCursor(Qt.OpenHandCursor)
        except Exception as e:
            print(f"Exit edit mode error: {e}")
            traceback.print_exc()

    def reset_scale(self):
        try:
            self.scale = 1.0
            self.update_display()
        except Exception as e:
            print(f"Reset scale error: {e}")
            traceback.print_exc()

    def reset_edit(self):
        try:
            self.current = self.original.copy()
            self.update_display()
        except Exception as e:
            print(f"Reset edit error: {e}")
            traceback.print_exc()

    def choose_color(self):
        try:
            color = QColorDialog.getColor(self.pen_color, self)
            if color.isValid():
                self.pen_color = color
        except Exception as e:
            print(f"Choose color error: {e}")
            traceback.print_exc()

    def copy_clip(self):
        try:
            QApplication.clipboard().setPixmap(self.current if self.editing else self.original)
            QMessageBox.information(self, "Success", "✅ Copied", QMessageBox.Ok)
        except Exception as e:
            print(f"Copy error: {e}")
            traceback.print_exc()
            QMessageBox.warning(self, "Error", f"Copy failed: {str(e)}", QMessageBox.Ok)

    def save_file(self):
        try:
            path = os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")
            os.makedirs(path, exist_ok=True)
            name = os.path.join(path, f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Screenshot",
                name,
                "PNG Image (*.png);;JPEG Image (*.jpg);;All Files (*)"
            )

            if file_path:
                pixmap = self.current if self.editing else self.original
                if pixmap.save(file_path):
                    QMessageBox.information(self, "Success", "✅ Saved", QMessageBox.Ok)
                else:
                    QMessageBox.warning(self, "Error", "❌ Save failed", QMessageBox.Ok)
        except Exception as e:
            print(f"Save error: {e}")
            traceback.print_exc()
            QMessageBox.warning(self, "Error", f"Save failed: {str(e)}", QMessageBox.Ok)


class MainApp(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Screenshot Tool")
        self.resize(380, 280)

        self.icon = self.create_icon()
        self.setWindowIcon(self.icon)

        self.create_tray()

        self.float_btn = FloatingButton()
        self.float_btn.clicked.connect(self.screenshot)
        self.float_btn.show_main.connect(self.show_window)
        self.float_btn.quit_app.connect(self.quit_app)
        self.float_btn.show()

        self.settings = QSettings("ScreenshotTool", "Settings")
        self.shortcut_text = self.settings.value("shortcut", "Ctrl+Shift+A")

        self.init_ui()
        self.setup_shortcut()

        self.screenshot_windows = []
        self.selector = None

    def create_icon(self):
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(0, 150, 255), 4))
        painter.setBrush(QColor(0, 150, 255, 150))
        painter.drawRoundedRect(8, 18, 48, 38, 6, 6)
        painter.setBrush(QColor(0, 150, 255))
        painter.drawRect(22, 12, 20, 10)
        painter.setPen(QPen(QColor(255, 255, 255), 3))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(22, 28, 20, 20)
        painter.end()
        return QIcon(pixmap)

    def create_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.icon)
        self.tray.setToolTip("Screenshot Tool")

        menu = QMenu()
        menu.setStyleSheet("""
            QMenu { background-color: white; border: 1px solid #ccc; padding: 5px; }
            QMenu::item { padding: 10px 30px; border-radius: 3px; }
            QMenu::item:selected { background-color: #0096FF; color: white; }
        """)

        menu.addAction(QAction("📸 Screenshot", self, triggered=self.screenshot))
        menu.addSeparator()
        menu.addAction(QAction("🏠 Main Window", self, triggered=self.show_window))
        menu.addAction(QAction("👁️ Floating Button", self, triggered=self.toggle_float))
        menu.addAction(QAction("⚙️ Settings", self, triggered=self.show_settings))
        menu.addSeparator()
        menu.addAction(QAction("❌ Quit", self, triggered=self.quit_app))

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(lambda r: r == QSystemTrayIcon.DoubleClick and self.show_window())
        self.tray.show()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget { background-color: #f5f5f5; font-family: "Segoe UI", Arial; }
            QPushButton {
                background-color: #0096FF;
                color: white;
                border: none;
                padding: 14px;
                font-size: 15px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0080DD; }
            QLabel { font-size: 14px; color: #333; }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(18)
        layout.setContentsMargins(25, 25, 25, 25)

        title = QLabel("📸 Screenshot Tool")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #0096FF; padding: 12px;")
        layout.addWidget(title)

        self.shortcut_label = QLabel(f"Shortcut: {self.shortcut_text}")
        self.shortcut_label.setAlignment(Qt.AlignCenter)
        self.shortcut_label.setStyleSheet("font-size: 14px; color: #666; padding: 6px;")
        layout.addWidget(self.shortcut_label)

        btn = QPushButton("🖼️ Take Screenshot")
        btn.clicked.connect(self.screenshot)
        btn.setMinimumHeight(55)
        btn.setCursor(Qt.PointingHandCursor)
        layout.addWidget(btn)

        btn = QPushButton("⚙️ Set Shortcut")
        btn.clicked.connect(self.show_settings)
        btn.setStyleSheet("background-color: #4CAF50;")
        btn.setCursor(Qt.PointingHandCursor)
        layout.addWidget(btn)

        float_layout = QHBoxLayout()
        btn = QPushButton("👁️ Show")
        btn.clicked.connect(self.float_btn.show)
        btn.setStyleSheet("background-color: #9C27B0;")
        btn.setCursor(Qt.PointingHandCursor)
        float_layout.addWidget(btn)

        btn = QPushButton("🙈 Hide")
        btn.clicked.connect(self.float_btn.hide)
        btn.setStyleSheet("background-color: #FF9800;")
        btn.setCursor(Qt.PointingHandCursor)
        float_layout.addWidget(btn)
        layout.addLayout(float_layout)

        btn = QPushButton("❌ Quit")
        btn.clicked.connect(self.quit_app)
        btn.setStyleSheet("background-color: #f44336;")
        btn.setCursor(Qt.PointingHandCursor)
        layout.addWidget(btn)

        layout.addStretch()
        self.setLayout(layout)

    def setup_shortcut(self):
        try:
            from PyQt5.QtWidgets import QShortcut
            self.shortcut = QShortcut(QKeySequence(self.shortcut_text), self)
            self.shortcut.activated.connect(self.screenshot)
        except Exception as e:
            print(f"Setup shortcut error: {e}")
            traceback.print_exc()

    def show_window(self):
        self.show()
        self.activateWindow()
        self.raise_()

    def toggle_float(self):
        if self.float_btn.isVisible():
            self.float_btn.hide()
        else:
            self.float_btn.show()

    def changeEvent(self, event):
        if event.type() == event.WindowStateChange and self.isMinimized():
            event.ignore()
            self.hide()
            self.tray.showMessage("Screenshot Tool", f"Minimized | {self.shortcut_text}", QSystemTrayIcon.Information, 1000)

    def show_settings(self):
        try:
            dialog = SettingsDialog(self, self.shortcut_text)
            if dialog.exec_() == QDialog.Accepted:
                new = dialog.get_shortcut()
                if new and new != self.shortcut_text:
                    try:
                        self.shortcut.setKey(QKeySequence(new))
                        self.shortcut_text = new
                        self.shortcut_label.setText(f"Shortcut: {new}")
                        self.settings.setValue("shortcut", new)
                        QMessageBox.information(self, "Success", f"✅ Updated to: {new}", QMessageBox.Ok)
                    except Exception as e:
                        print(f"Update shortcut error: {e}")
                        traceback.print_exc()
                        QMessageBox.warning(self, "Error", f"❌ Setup failed: {str(e)}", QMessageBox.Ok)
        except Exception as e:
            print(f"Show settings dialog error: {e}")
            traceback.print_exc()

    def screenshot(self):
        try:
            self.hide()
            self.float_btn.hide()

            for w in self.screenshot_windows:
                if w:
                    try:
                        w.close()
                    except:
                        pass
            self.screenshot_windows.clear()

            QApplication.processEvents()
            QTimer.singleShot(200, self.show_selector)
        except Exception as e:
            print(f"Screenshot error: {e}")
            traceback.print_exc()

    def show_selector(self):
        try:
            self.selector = ScreenshotSelector()
            self.selector.screenshot_taken.connect(self.show_screenshot)
            self.selector.show()
        except Exception as e:
            print(f"Show selector error: {e}")
            traceback.print_exc()

    def show_screenshot(self, pixmap, rect):
        try:
            self.float_btn.show()

            window = FloatingScreenshot(pixmap, rect.topLeft())
            window.show()
            self.screenshot_windows.append(window)
        except Exception as e:
            print(f"Show screenshot error: {e}")
            traceback.print_exc()

    def quit_app(self):
        try:
            reply = QMessageBox.question(self, 'Confirm', 'Are you sure to quit?', QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                for w in self.screenshot_windows:
                    if w:
                        try:
                            w.close()
                        except:
                            pass
                self.float_btn.close()
                self.tray.hide()
                QApplication.quit()
        except Exception as e:
            print(f"Quit error: {e}")
            traceback.print_exc()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray.showMessage("Screenshot Tool", "Minimized", QSystemTrayIcon.Information, 1000)


def main():
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("Screenshot Tool")
        app.setQuitOnLastWindowClosed(False)
        window = MainApp()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(f"Program startup error: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()
