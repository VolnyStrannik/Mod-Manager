import sys
import os
import ctypes
import string
import shutil

# --- ШАГ 1: БЕЗОПАСНЫЕ ИМПОРТЫ ДЛЯ PYQT6 ---
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QPushButton, QDialog, QHBoxLayout, QLabel,
                             QTableWidget, QTableWidgetItem, QProgressBar, QHeaderView,
                             QSplitter, QTreeView, QStyledItemDelegate)

from PyQt6.QtGui import QPainter, QColor, QPixmap, QPalette, QBrush
from PyQt6.QtCore import Qt, QSize, QModelIndex

# Автоматически проверяем, где в твоей системе лежит файловая модель, чтобы избежать падения
try:
    from PyQt6.QtWidgets import QFileSystemModel
except ImportError:
    from PyQt6.QtGui import QFileSystemModel


# --- ШАГ 2: КАСТОМНЫЙ ОТРИСОВЩИК ДЛЯ ДЕРЕВА ---
class TreeProgressBarDelegate(QStyledItemDelegate):
    """Кастомный отрисовщик для дерева: рисует цветные полосы процентов как в WinDirStat"""

    def paint(self, painter, option, index):
        # Если это колонка, отвечающая за визуализацию процентов (обычно колонка 1 или 2 в зависимости от настроек)
        if index.column() == 1:
            option.version = 2
            self.initStyleOption(option, index)

            painter.save()
            if option.state & option.StateFlag.State_Selected:
                painter.fillRect(option.rect, option.palette.highlight())

            # Считываем значение процентов из модели (предполагается, что оно сохранено как int)
            value_data = index.model().data(index, Qt.ItemDataRole.UserRole)
            if isinstance(value_data, (int, float)):
                percent = max(0, min(100, int(value_data)))

                # Вычисляем размеры полосы внутри ячейки
                margin = 2
                rect = option.rect.adjusted(margin, margin, -margin, -margin)
                width = int(rect.width() * (percent / 100.0))

                if width > 0:
                    fill_rect = rect
                    fill_rect.setWidth(width)
                    # Сине-голубой цвет полосы под стиль программы
                    painter.fillRect(fill_rect, QColor(0, 102, 204, 200))

                painter.restore()
                return
            painter.restore()
        super().paint(painter, option, index)


# --- ШАГ 3: ОКНО ВЫБОРА ОБЛАСТИ СКАНИРОВАНИЯ ---
class DriveSelectDialog(QDialog):
    """Окно выбора дисков"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Выбор области сканирования")
        self.setFixedSize(580, 300)

        # Применяем общие стили для диалога
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
            QLabel { color: #ffffff; font-family: 'Segoe UI'; font-size: 14px; }
            QPushButton {
                background-color: rgba(60, 60, 60, 0.8); color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 4px;
                min-width: 90px; min-height: 30px; font-family: 'Segoe UI';
            }
            QPushButton:hover { background-color: rgba(80, 80, 80, 0.9); border: 1px solid rgba(255, 255, 255, 0.3); }
            QTableWidget {
                background-color: rgba(30, 30, 30, 0.6); border: 1px solid rgba(255, 255, 255, 0.1);
                color: #ffffff; gridline-color: transparent; font-family: 'Segoe UI';
            }
            QTableWidget::item { background-color: transparent; padding: 5px; }
            QTableWidget::item:selected { background-color: rgba(255, 255, 255, 0.1); color: #ffffff; }
            QHeaderView::section { background-color: #2d2d2d; color: #aaaaaa; padding: 4px; border: none; font-size: 12px; }
        """)

        layout = QVBoxLayout()
        self.label = QLabel("Выберите область для анализа:")
        layout.addWidget(self.label)

        # Таблица дисков
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Имя", "Всего", "Свободно", "Занято", "Уровень"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        # Настройка размеров колонок
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.table)

        # Кнопки снизу
        btn_layout = QHBoxLayout()
        self.btn_ok = QPushButton("OK")
        self.btn_cancel = QPushButton("Отмена")
        btn_layout.addWidget(self.btn_ok)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

        # Ивенты кнопок
        self.btn_ok.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

        # Безопасная загрузка дисков
        self.load_drives_info()

    def load_drives_info(self):
        # ЗАЩИТНЫЙ ЩИТ: Полностью изолируем таблицу от сигналов Qt на время изменения ячеек
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        row = 0

        for letter in string.ascii_uppercase:
            if bitmask & 1:
                drive = f"{letter}:\\"
                try:
                    total, free, used = shutil.disk_usage(drive)
                    gb = 1024 ** 3

                    total_gb = total / gb
                    free_gb = free / gb
                    used_gb = (total - free) / gb
                    percent = int((used_gb / total_gb) * 100) if total_gb > 0 else 0

                    self.table.insertRow(row)

                    item_name = QTableWidgetItem(f"Локальный диск ({letter}:)")
                    item_total = QTableWidgetItem(f"{total_gb:.1f} ГБ")
                    item_free = QTableWidgetItem(f"{free_gb:.1f} ГБ")
                    item_percent = QTableWidgetItem(f"{percent}%")

                    # Отключаем возможность редактирования текста пользователем
                    for col, item in enumerate([item_name, item_total, item_free, item_percent]):
                        item.setFlags(item.flags() ^ Qt.ItemFlag.ItemIsEditable)
                        self.table.setItem(row, col, item)

                    # Прогресс-бар заполненности
                    progress = QProgressBar()
                    progress.setValue(percent)
                    progress.setTextVisible(True)
                    progress.setFormat(f"{percent}%")
                    progress.setStyleSheet("""
                        QProgressBar {
                            border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 3px;
                            text-align: center; background: rgba(50, 50, 50, 0.5); color: white;
                        }
                        QProgressBar::chunk { background-color: #0066cc; border-radius: 2px; }
                    """)
                    self.table.setCellWidget(row, 4, progress)

                    row += 1
                except Exception:
                    pass  # Игнорируем заблокированные или пустые дисководы
            bitmask >>= 1

        # Возвращаем обработку сигналов назад
        self.table.blockSignals(False)

    def get_selected_drive(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return "ALL"

        row = selected_rows[0].row()
        item = self.table.item(row, 0)
        if item:
            text = item.text()
            if "(" in text and ":" in text:
                start = text.find("(") + 1
                end = text.find(")")
                return text[start:end]
        return "ALL"


# --- ШАГ 4: ОКНО РЕЗУЛЬТАТОВ СКАНРОВАНИЯ ---
class ScanResultWindow(QMainWindow):
    """Окно с результатами анализа файловой структуры"""

    def __init__(self, target_drive, parent=None):
        super().__init__(parent)
        self.target_drive = target_drive
        self.setWindowTitle(f"Анализ диска {self.target_drive}")
        self.setMinimumSize(800, 600)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Разделитель для дерева папок и списка файлов
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Настраиваем QTreeView дерева папок
        self.tree_view = QTreeView()
        self.dir_model = QFileSystemModel()

        # Настройка корневого пути файловой модели
        if self.target_drive == "ALL":
            self.dir_model.setRootPath("")
            root_index = self.dir_model.index("")
        else:
            self.dir_model.setRootPath(self.target_drive)
            root_index = self.dir_model.index(self.target_drive)

        self.tree_view.setModel(self.dir_model)
        self.tree_view.setRootIndex(root_index)

        # Скрываем лишние колонки (оставляем только имя по умолчанию для теста)
        self.tree_view.setColumnWidth(0, 250)

        splitter.addWidget(self.tree_view)

        # Правая заглушка под список файлов
        right_stub = QWidget()
        right_layout = QVBoxLayout(right_stub)
        right_layout.addWidget(QLabel("Детализация файлов появится здесь..."))
        splitter.addWidget(right_stub)

        layout.addWidget(splitter)


#  ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ ---
class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Системный чистильщик")
        self.setFixedSize(400, 250)

        # --- ЖЕЛЕЗОБЕТОННЫЙ СТАРЫЙ МЕТОД ФОНА ЧЕРЕЗ QPALETTE ---
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(script_dir, "image_81ed38.jpg")
        bg_path = bg_path.replace('\\', '/')

        if os.path.exists(bg_path):
            pixmap = QPixmap(bg_path)
            # Принудительно масштабируем картинку под размер окна (400x250)
            scaled_pixmap = pixmap.scaled(self.size(),
                                          Qt.AspectRatioMode.IgnoreAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            palette = QPalette()
            palette.setBrush(QPalette.ColorRole.Window, QBrush(scaled_pixmap))
            self.setPalette(palette)
            self.setAutoFillBackground(True)
        else:
            print(f"Внимание: Картинка не найдена по пути: {bg_path}")

        # Создаем прозрачный контейнер поверх фоновой картинки
        central_widget = QWidget()
        central_widget.setAutoFillBackground(False)  # Чтобы он не перекрывал фон серостью
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 40, 30, 40)
        main_layout.setSpacing(15)

        self.btn_scan = QPushButton("Начать скан")
        self.btn_market = QPushButton("Торговая площадка")
        self.btn_exit = QPushButton("Выход")

        button_style = """
            QPushButton {
                background-color: rgba(40, 40, 40, 0.85);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 5px;
                padding: 10px;
                font-family: 'Segoe UI';
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: rgba(60, 60, 60, 0.9);
                border: 1px solid rgba(255, 255, 255, 0.3);
            }
        """

        for btn in [self.btn_scan, self.btn_market, self.btn_exit]:
            btn.setStyleSheet(button_style)
            main_layout.addWidget(btn)

        self.btn_scan.clicked.connect(self.show_scan_dialog)
        self.btn_market.clicked.connect(self.open_marketplace)
        self.btn_exit.clicked.connect(self.close)

    def show_scan_dialog(self):
        self.scan_dialog = DriveSelectDialog(None)

        if self.scan_dialog.exec() == QDialog.DialogCode.Accepted:
            selected_drive = self.scan_dialog.get_selected_drive()
            self.result_window = ScanResultWindow(selected_drive, None)
            self.result_window.show()
            self.close()

    def open_marketplace(self):
        pass


# --- ТОЧКА ВХОДА И СТАРТ ПРОГРАММЫ ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec())