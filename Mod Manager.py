import sys
import os
import zipfile
import shutil
import json
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QFileDialog, QProgressBar, QComboBox, QCheckBox)
from PyQt6.QtCore import QRect, Qt, QTimer
from PyQt6.QtGui import QPixmap

CONFIG_FILE = "config.json"


def load_saved_path():
    """Загружает сохраненный путь из JSON файла"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("game_path", "")
        except Exception:
            return ""
    return ""


def save_path(path):
    """Сохраняет путь в JSON файл"""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({"game_path": path}, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения конфига: {e}")


def clear_saved_path():
    """Удаляет файл конфигурации при сбросе"""
    if os.path.exists(CONFIG_FILE):
        try:
            os.remove(CONFIG_FILE)
        except Exception:
            pass


class DropZoneWidget(QLabel):
    """Специальный виджет пунктирной зоны для перетаскивания файлов (Drag & Drop)"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("Перетащите ZIP-архив с камо сюда")

        self.default_style = """
            QLabel {
                border: 2px dashed #ff9900;
                border-radius: 8px;
                background-color: rgba(0, 0, 0, 0.4);
                color: #ffffff;
                font-size: 15px;
                font-weight: bold;
            }
        """
        self.hover_style = """
            QLabel {
                border: 2px dashed #ffffff;
                border-radius: 8px;
                background-color: rgba(210, 90, 0, 0.4);
                color: #ff9900;
                font-size: 15px;
                font-weight: bold;
            }
        """
        self.setStyleSheet(self.default_style)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1 and urls[0].toLocalFile().lower().endswith('.zip'):
                self.setStyleSheet(self.hover_style)
                event.acceptProposedAction()

    def dragLeaveEvent(self, event):
        self.setStyleSheet(self.default_style)

    def dropEvent(self, event):
        self.setStyleSheet(self.default_style)
        file_path = event.mimeData().urls()[0].toLocalFile()
        if hasattr(self.parent_window, "handle_dropped_file"):
            self.parent_window.handle_dropped_file(file_path)


class ModSelectorWindow(QMainWindow):
    """ЭКРАН Выбора модификаций (Главный Хаб)"""

    def __init__(self, main_menu_instance, game_path):
        super().__init__()
        self.main_menu = main_menu_instance
        self.game_path = game_path
        self.current_mode = "camo"  # Переключатель режимов: camo / hangar

        self.setWindowTitle("War Thunder Mod Manager - Выбор модификации")
        self.setFixedSize(1024, 620)

        self.setStyleSheet("""
            QMainWindow {
                background-image: url('photo_2026-06-21_21-33-27.jpg');
                background-position: center;
                background-repeat: no-repeat;
            }
        """)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        button_style = """
            QPushButton {
                background-color: rgba(0, 0, 0, 0.7);
                color: #ffffff;
                font-family: 'Arial', sans-serif;
                font-size: 16px;
                font-weight: bold;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 4px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: rgba(210, 90, 0, 0.6);
                border: 1px solid #ff6600;
            }
            QPushButton#btn_back {
                background-color: rgba(40, 40, 40, 0.8);
            }
            QPushButton#btn_back:hover {
                background-color: rgba(150, 0, 0, 0.7);
                border: 1px solid #ff0000;
            }
        """

        self.menu_container = QWidget(self.central_widget)
        self.menu_container.setGeometry(QRect(50, 150, 240, 250))

        layout = QVBoxLayout(self.menu_container)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)

        self.btn_hangars = QPushButton("АНГАРЫ")
        self.btn_skins = QPushButton("КАМО")
        self.btn_back = QPushButton("В ГЛАВНОЕ МЕНЮ")
        self.btn_back.setObjectName("btn_back")

        self.btn_hangars.setStyleSheet(button_style)
        self.btn_skins.setStyleSheet(button_style)
        self.btn_back.setStyleSheet(button_style)

        # Включаем кнопку ангаров обратно
        self.btn_hangars.setEnabled(True)

        self.btn_hangars.clicked.connect(self.go_to_hangar_hub)
        self.btn_skins.clicked.connect(self.go_to_camo_hub)
        self.btn_back.clicked.connect(self.return_to_main)

        layout.addWidget(self.btn_hangars)
        layout.addWidget(self.btn_skins)
        layout.addStretch()
        layout.addWidget(self.btn_back)

        self.window_styles = """
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                font-family: 'Arial', sans-serif;
                font-size: 14px;
                border: 1px solid #444444;
                border-radius: 6px;
            }
            QLineEdit, QComboBox {
                background-color: #3b3b3b;
                border: 1px solid #555555;
                border-radius: 3px;
                padding: 6px;
                color: #ffffff;
            }
            QComboBox::drop-down {
                border: none;
                background: transparent;
            }
            QProgressBar {
                border: 1px solid #555555;
                border-radius: 3px;
                text-align: center;
                background-color: #1f1f1f;
                color: white;
                font-weight: bold;
                height: 25px;
            }
            QProgressBar::chunk { background-color: #ff6600; width: 10px; margin: 0.5px; }
        """

        # ХАБ УСТАНОВКИ
        self.hub_container = QWidget(self.central_widget)
        self.hub_container.setGeometry(QRect(350, 60, 620, 500))
        self.hub_container.setStyleSheet(self.window_styles + """
            QLabel#status_title { font-size: 14px; font-weight: bold; color: #ff9900; border: none; }
            QPushButton#btn_action { font-size: 14px; padding: 8px 15px; font-weight: bold; color: white; border-radius: 3px; }
            QLabel { border: none; }
        """)
        self.hub_container.setVisible(False)

        hub_layout = QVBoxLayout(self.hub_container)
        hub_layout.setContentsMargins(20, 20, 20, 20)
        hub_layout.setSpacing(10)

        self.label_hub_header = QLabel("ХАБ УСТАНОВКИ КАМУФЛЯЖА")
        self.label_hub_header.setStyleSheet("color: #888888; font-weight: bold;")

        self.label_hub_status = QLabel("Ожидание файла модификации...")
        self.label_hub_status.setObjectName("status_title")
        self.label_hub_status.setWordWrap(True)

        # Виджет для вывода скриншота строящегося ангара
        self.label_hangar_image = QLabel()
        self.label_hangar_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_hangar_image.setFixedSize(580, 240)
        self.label_hangar_image.setStyleSheet("border: 1px solid #444444; background-color: #1f1f1f;")
        self.label_hangar_image.setVisible(False)

        self.drop_zone = DropZoneWidget(self)
        self.drop_zone.setMinimumHeight(120)

        self.manual_selection_widget = QWidget()
        self.manual_selection_widget.setStyleSheet("background: transparent; border: none;")
        manual_layout = QVBoxLayout(self.manual_selection_widget)
        manual_layout.setContentsMargins(0, 5, 0, 5)
        manual_layout.setSpacing(8)

        lbl_manual_title = QLabel("Или укажите целевой шаблон в UserSkins вручную:")
        lbl_manual_title.setStyleSheet("color: #ff9900; font-weight: bold;")

        filters_widget = QWidget()
        filters_widget.setStyleSheet("background: transparent; border: none;")
        filters_layout = QHBoxLayout(filters_widget)
        filters_layout.setContentsMargins(0, 0, 0, 0)
        filters_layout.setSpacing(10)

        self.combo_nation = QComboBox()
        self.combo_nation.addItems(["Все нации", "США", "Германия", "СССР", "Другие"])

        self.combo_type = QComboBox()
        self.combo_type.addItems(["Вся техника", "Наземная техника", "Воздушная техника", "Вертолёты"])

        filters_layout.addWidget(QLabel("Нация:"))
        filters_layout.addWidget(self.combo_nation, 1)
        filters_layout.addWidget(QLabel("Тип:"))
        filters_layout.addWidget(self.combo_type, 1)

        folder_select_layout = QHBoxLayout()
        self.combo_target_folder = QComboBox()

        folder_select_layout.addWidget(QLabel("Шаблон техники:"))
        folder_select_layout.addWidget(self.combo_target_folder, 1)

        manual_layout.addWidget(lbl_manual_title)
        manual_layout.addWidget(filters_widget)
        manual_layout.addLayout(folder_select_layout)

        self.combo_nation.currentIndexChanged.connect(self.populate_target_folders)
        self.combo_type.currentIndexChanged.connect(self.populate_target_folders)

        self.hub_progress_bar = QProgressBar()
        self.hub_progress_bar.setRange(0, 100)
        self.hub_progress_bar.setVisible(False)

        hub_bottom = QWidget()
        hub_bottom.setStyleSheet("border: none; background: transparent;")
        hub_bottom_layout = QHBoxLayout(hub_bottom)
        hub_bottom_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_hub_cancel = QPushButton("<- Назад")
        self.btn_hub_cancel.setStyleSheet(
            "QPushButton { background-color: #4a4a4a; border: 1px solid #666666; border-radius: 3px; padding: 6px 15px; color: white; }")

        self.btn_hub_process = QPushButton("ПРОВЕРИТЬ И ЗАМЕНИТЬ")
        self.btn_hub_process.setObjectName("btn_action")
        self.btn_hub_process.setStyleSheet(
            "QPushButton { background-color: #2e5c2e; border: 1px solid #3e7c3e; } QPushButton:hover { background-color: #3e7c3e; } QPushButton:disabled { background-color: #1f1f1f; color: #555555; border: 1px solid #333333; }")
        self.btn_hub_process.setEnabled(False)

        hub_bottom_layout.addWidget(self.btn_hub_cancel)
        hub_bottom_layout.addStretch()
        hub_bottom_layout.addWidget(self.btn_hub_process)

        hub_layout.addWidget(self.label_hub_header)
        hub_layout.addWidget(self.label_hub_status)
        hub_layout.addWidget(self.label_hangar_image)  # Сюда встанет скриншот
        hub_layout.addWidget(self.drop_zone)
        hub_layout.addWidget(self.manual_selection_widget)
        hub_layout.addWidget(self.hub_progress_bar)
        hub_layout.addStretch()
        hub_layout.addWidget(hub_bottom)

        self.camo_timer = QTimer()
        self.camo_timer.timeout.connect(self.update_camo_installation_progress)
        self.current_camo_progress = 0
        self.selected_camo_zip = ""
        self.auto_detected_folder = None

        self.btn_hub_cancel.clicked.connect(self.back_from_hub)
        self.btn_hub_process.clicked.connect(self.start_camo_installation)

    def back_from_hub(self):
        """Исправленный метод возврата в меню выбора категорий хаба"""
        self.hub_container.setVisible(False)
        self.menu_container.setVisible(True)

    def go_to_camo_hub(self):
        self.current_mode = "camo"
        self.menu_container.setVisible(False)
        self.selected_camo_zip = ""
        self.auto_detected_folder = None

        self.label_hub_header.setText("ХАБ УСТАНОВКИ КАМУФЛЯЖА")
        self.label_hub_status.setText("Ожидание файла модификации...")
        self.label_hub_status.setStyleSheet("color: #ff9900; border: none;")

        self.label_hangar_image.setVisible(False)
        self.drop_zone.setVisible(True)
        self.manual_selection_widget.setVisible(True)
        self.btn_hub_process.setVisible(True)
        self.btn_hub_process.setEnabled(False)
        self.hub_progress_bar.setVisible(False)

        self.combo_nation.setCurrentIndex(0)
        self.combo_type.setCurrentIndex(0)
        self.populate_target_folders()

        self.hub_container.setVisible(True)

    def go_to_hangar_hub(self):
        """Новый хаб ангаров с выводом текста обращения и скриншота стройки"""
        self.current_mode = "hangar"
        self.menu_container.setVisible(False)

        self.label_hub_header.setText("ХАБ УСТАНОВКИ АНГАРОВ [ИНФО]")

        # Установка точного текста обращения по ТЗ
        self.label_hub_status.setText(
            "Автор не может создать автоматизированный инструмент установки ангаров "
            "если у вас есть информация/идеи как это реализовать прошу сообщить  @Hiro_33100"
        )
        self.label_hub_status.setStyleSheet("color: #ffcc00; font-size: 14px; font-weight: bold; border: none;")

        # Прячем всё лишнее от камо
        self.drop_zone.setVisible(False)
        self.manual_selection_widget.setVisible(False)
        self.btn_hub_process.setVisible(False)
        self.hub_progress_bar.setVisible(False)

        # Подгружаем и отображаем скриншот стройки
        img_path = "photo_2026-06-23_03-32-37.jpg"
        if os.path.exists(img_path):
            pixmap = QPixmap(img_path)
            # Масштабируем картинку с сохранением пропорций
            scaled_pixmap = pixmap.scaled(self.label_hangar_image.size(),
                                          Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            self.label_hangar_image.setPixmap(scaled_pixmap)
        else:
            self.label_hangar_image.setText("[ Изображение стройки ангара не найдено ]")
            self.label_hangar_image.setStyleSheet("color: #888888; font-family: monospace; text-align: center;")

        self.label_hangar_image.setVisible(True)
        self.hub_container.setVisible(True)

    def populate_target_folders(self):
        self.combo_target_folder.clear()
        target_dir = os.path.join(self.game_path, "UserSkins").replace("\\", "/")

        if not os.path.exists(target_dir):
            self.combo_target_folder.addItem("Папка UserSkins не найдена")
            return

        all_folders = [d for d in os.listdir(target_dir) if os.path.isdir(os.path.join(target_dir, d))]
        selected_nation = self.combo_nation.currentText()
        selected_type = self.combo_type.currentText()
        filtered_folders = []

        for folder in all_folders:
            folder_lower = folder.lower()
            clean_name = folder_lower.replace("template_", "")

            folder_nation = "Другие"
            if clean_name.startswith("us_"):
                folder_nation = "США"
            elif clean_name.startswith("germ_") or clean_name.startswith(
                    ("bf-", "fw-", "ju-", "he-", "me-", "do-", "hs-", "ar-", "fw_")):
                folder_nation = "Германия"
            elif clean_name.startswith("ussr_") or clean_name.startswith(
                    ("su_", "yak_", "la_", "il_", "mi_", "mig_", "pe_", "tu_")):
                folder_nation = "СССР"

            aviation_prefixes = ("bf-", "fw-", "ju-", "he-", "me-", "do-", "hs-", "ar-", "su_", "yak_", "la_", "il_",
                                 "mig_", "pe_", "tu_", "f-", "p-", "a-", "a6m", "spitfire")
            helicopter_prefixes = ("ah_", "mi_", "ka_", "uh_", "eurocopter", "lynx")

            if clean_name.startswith("germ_"):
                folder_type = "Наземная техника"
            elif clean_name.startswith(aviation_prefixes):
                folder_type = "Воздушная техника"
            elif clean_name.startswith(helicopter_prefixes):
                folder_type = "Вертолёты"
            else:
                folder_type = "Наземная техника"

            if selected_nation != "Все нации" and folder_nation != selected_nation:
                continue
            if selected_type != "Вся техника" and folder_type != selected_type:
                continue

            filtered_folders.append(folder)

        filtered_folders.sort()
        if filtered_folders:
            self.combo_target_folder.addItems(filtered_folders)
            if self.auto_detected_folder in filtered_folders:
                idx = self.combo_target_folder.findText(self.auto_detected_folder)
                self.combo_target_folder.setCurrentIndex(idx)
        else:
            self.combo_target_folder.addItem("Нет созданных шаблонов под этот фильтр")

    def handle_dropped_file(self, file_path):
        if self.current_mode == "hangar":
            return
        self.selected_camo_zip = file_path
        filename = os.path.basename(file_path)
        self.drop_zone.setText(f"Файл принят:\n{filename}")
        self.run_auto_detect_from_zip()

    def run_auto_detect_from_zip(self):
        target_userskins_dir = os.path.join(self.game_path, "UserSkins").replace("\\", "/")
        self.auto_detected_folder = None

        try:
            with zipfile.ZipFile(self.selected_camo_zip, 'r') as z:
                blk_files = [f for f in z.namelist() if f.lower().endswith('.blk')]
                if blk_files:
                    blk_filename = os.path.basename(blk_files[0]).lower()
                    vehicle_keyword = os.path.splitext(blk_filename)[0].replace("template_", "")

                    if os.path.exists(target_userskins_dir):
                        all_folders = [d for d in os.listdir(target_userskins_dir) if
                                       os.path.isdir(os.path.join(target_userskins_dir, d))]

                        for folder in all_folders:
                            clean_folder = folder.lower().replace("template_", "")
                            if vehicle_keyword == clean_folder or vehicle_keyword in clean_folder or clean_folder in vehicle_keyword:
                                self.auto_detected_folder = folder
                                break
        except Exception:
            pass

        if self.auto_detected_folder:
            self.label_hub_status.setText(f"Автомат определил технику: {self.auto_detected_folder}")
            self.label_hub_status.setStyleSheet("color: #00ff00; border: none;")
            self.populate_target_folders()
        else:
            self.label_hub_status.setText("Техника не определена автоматом. Выберите шаблон вручную ниже.")
            self.label_hub_status.setStyleSheet("color: #ff9900; border: none;")

        self.btn_hub_process.setEnabled(True)

    def start_camo_installation(self):
        if self.current_mode == "hangar":
            return
        self.drop_zone.setVisible(False)
        self.manual_selection_widget.setEnabled(False)
        self.btn_hub_cancel.setEnabled(False)
        self.btn_hub_process.setEnabled(False)

        self.label_hub_status.setText("Установка модификации в целевую директорию...")
        self.hub_progress_bar.setValue(0)
        self.hub_progress_bar.setVisible(True)

        self.current_camo_progress = 0
        self.camo_timer.start(15)

    def update_camo_installation_progress(self):
        self.current_camo_progress += 5
        self.hub_progress_bar.setValue(self.current_camo_progress)

        if self.current_camo_progress >= 100:
            self.camo_timer.stop()
            self.execute_real_extraction()

    def execute_real_extraction(self):
        target_userskins_dir = os.path.join(self.game_path, "UserSkins").replace("\\", "/")
        chosen_folder = self.combo_target_folder.currentText()

        if not chosen_folder or chosen_folder in ["Папка UserSkins не найдена",
                                                  "Нет созданных шаблонов под этот фильтр"]:
            self.finish_with_status(success=False, text="Ошибка: Не выбран корректный шаблон для установки!")
            return

        final_skin_path = os.path.join(target_userskins_dir, chosen_folder).replace("\\", "/")

        try:
            if os.path.exists(final_skin_path):
                for filename in os.listdir(final_skin_path):
                    file_path = os.path.join(final_skin_path, filename)
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)

            with zipfile.ZipFile(self.selected_camo_zip, 'r') as z:
                for member in z.infolist():
                    if member.is_dir():
                        continue
                    filename = os.path.basename(member.filename)
                    if not filename:
                        continue

                    source = z.open(member)
                    target_file_path = os.path.join(final_skin_path, filename)
                    with open(target_file_path, "wb") as target_f:
                        shutil.copyfileobj(source, target_f)

                self.finish_with_status(success=True, text="камо успешно установлен")

        except Exception as e:
            self.finish_with_status(success=False, text=f"Ошибка при установке: {str(e)}")

    def finish_with_status(self, success, text):
        self.hub_progress_bar.setVisible(False)
        self.btn_hub_cancel.setEnabled(True)
        self.manual_selection_widget.setEnabled(True)

        if success:
            self.label_hub_status.setText(text)
            self.label_hub_status.setStyleSheet("color: #2e5c2e; font-weight: bold; font-size: 16px; border: none;")
        else:
            self.label_hub_status.setText(text)
            self.label_hub_status.setStyleSheet("color: #7c2e2e; font-weight: bold; font-size: 14px; border: none;")

        QTimer.singleShot(3500, self.auto_close_hub_and_reset)

    def auto_close_hub_and_reset(self):
        self.hub_container.setVisible(False)
        if self.current_mode == "camo":
            self.go_to_camo_hub()
        elif self.current_mode == "hangar":
            self.go_to_hangar_hub()

    def return_to_main(self):
        self.close()
        self.main_menu.reset_to_initial_state()


class MainMenu(QMainWindow):
    """ЭКРАН Главного меню ввода корневого пути игры"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("War Thunder Mod Manager")
        self.setFixedSize(1024, 576)

        self.setStyleSheet("""
            QMainWindow {
                background-image: url('Gemini_Generated_Image_fipem3fipem3fipe.png');
                background-position: center;
                background-repeat: no-repeat;
            }
        """)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        transparent_button_style = """
            QPushButton { background-color: transparent; border: none; }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.05); }
        """

        self.btn_start = QPushButton(self.central_widget)
        self.btn_start.setGeometry(QRect(250, 390, 210, 65))
        self.btn_start.setStyleSheet(transparent_button_style)
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.clicked.connect(self.handle_start_click)

        self.btn_exit = QPushButton(self.central_widget)
        self.btn_exit.setGeometry(QRect(590, 390, 210, 65))
        self.btn_exit.setStyleSheet(transparent_button_style)
        self.btn_exit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_exit.clicked.connect(self.close)

        self.path_container = QWidget(self.central_widget)
        self.path_container.setGeometry(QRect(212, 160, 600, 240))
        self.path_container.setVisible(False)

        self.path_container.setStyleSheet("""
            QWidget { background-color: #2b2b2b; color: #ffffff; font-family: 'Arial', sans-serif; font-size: 14px; border: 1px solid #444444; border-radius: 6px; }
            QLineEdit { background-color: #3b3b3b; border: 1px solid #555555; border-radius: 3px; padding: 6px; color: #ffffff; }
            QProgressBar { border: 1px solid #555555; border-radius: 3px; text-align: center; background-color: #1f1f1f; color: white; font-weight: bold; height: 25px; }
            QProgressBar::chunk { background-color: #ff6600; width: 10px; margin: 0.5px; }
            QCheckBox { border: none; background: transparent; color: #ffffff; padding: 5px; }
            QCheckBox::indicator { width: 16px; height: 16px; }
        """)

        self.path_layout = QVBoxLayout(self.path_container)
        self.path_layout.setContentsMargins(20, 20, 20, 20)
        self.path_layout.setSpacing(12)

        self.label_info = QLabel("Укажите корневую папку с установленной игрой War Thunder:")
        self.label_info.setStyleSheet("border: none;")

        self.input_widget = QWidget()
        self.input_widget.setStyleSheet("border: none; background: transparent;")
        input_layout = QHBoxLayout(self.input_widget)
        input_layout.setContentsMargins(0, 0, 0, 0)

        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("C:/Program Files (x86)/Steam/steamapps/common/War Thunder")

        self.btn_browse = QPushButton("Обзор...")
        self.btn_browse.setStyleSheet(
            "QPushButton { background-color: #7a661b; border: 1px solid #9e8528; border-radius: 3px; padding: 6px 15px; color: #ffffff; font-weight: bold; } QPushButton:hover { background-color: #9e8528; }")

        input_layout.addWidget(self.path_input)
        input_layout.addWidget(self.btn_browse)

        self.checkbox_remember = QCheckBox("Запомнить путь к игре и не спрашивать при запуске")
        self.checkbox_remember.setChecked(False)  # Теперь выключена по умолчанию!

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setVisible(False)

        self.bottom_widget = QWidget()
        self.bottom_widget.setStyleSheet("border: none; background: transparent;")
        bottom_layout = QHBoxLayout(self.bottom_widget)
        bottom_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_cancel = QPushButton("Отмена")
        self.btn_cancel.setStyleSheet(
            "QPushButton { background-color: #7c2e2e; border: 1px solid #9c3e3e; border-radius: 3px; padding: 6px 15px; color: #ffffff; font-weight: bold; } QPushButton:hover { background-color: #9c3e3e; }")

        self.btn_next = QPushButton("Далее ->")
        self.btn_next.setStyleSheet(
            "QPushButton { background-color: #2e5c2e; border: 1px solid #3e7c3e; border-radius: 3px; padding: 6px 15px; color: #ffffff; font-weight: bold; } QPushButton:hover { background-color: #3e7c3e; } QPushButton:disabled { background-color: #1f1f1f; color: #555555; border: 1px solid #333333; }")
        self.btn_next.setEnabled(False)

        bottom_layout.addWidget(self.btn_cancel)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.btn_next)

        self.path_layout.addWidget(self.label_info)
        self.path_layout.addWidget(self.input_widget)
        self.path_layout.addWidget(self.checkbox_remember)
        self.path_layout.addWidget(self.progress_bar)
        self.path_layout.addStretch()
        self.path_layout.addWidget(self.bottom_widget)

        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self.update_verification_progress)
        self.current_progress_value = 0

        self.btn_browse.clicked.connect(self.open_folder_dialog)
        self.btn_cancel.clicked.connect(self.hide_path_selector)
        self.btn_next.clicked.connect(self.start_folder_verification)
        self.path_input.textChanged.connect(self.validate_path)

    def handle_start_click(self):
        saved = load_saved_path()
        if saved and os.path.exists(os.path.join(saved, "config.blk")):
            self.path_input.setText(saved)
            self.show_path_selector()
            self.btn_next.setEnabled(True)
            self.checkbox_remember.setChecked(True)  # Если путь уже сохранен, ставим галочку активной

            self.label_info.setText("Будет использован сохраненный путь. Автозапуск через 2 сек...")

            self.auto_start_timer = QTimer(self)
            self.auto_start_timer.setSingleShot(True)
            self.auto_start_timer.timeout.connect(self.start_folder_verification)
            self.auto_start_timer.start(2000)
        else:
            self.checkbox_remember.setChecked(False)  # При чистом старте галочка всегда выключена
            self.show_path_selector()

    def start_folder_verification(self):
        self.input_widget.setVisible(False)
        self.checkbox_remember.setVisible(False)
        self.bottom_widget.setVisible(False)
        self.label_info.setText("Проверка целостности директории игры...")
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)
        self.current_progress_value = 0
        self.progress_timer.start(15)

    def update_verification_progress(self):
        self.current_progress_value += 5
        self.progress_bar.setValue(self.current_progress_value)
        if self.current_progress_value >= 100:
            self.progress_timer.stop()

            # Жесткая проверка: сохраняем только если галочка была реально нажата вручную
            if self.checkbox_remember.isChecked():
                save_path(self.path_input.text())
            else:
                clear_saved_path()  # Принудительно чистим конфиг, если галочку сняли/не ставили

            self.go_to_mod_selector()

    def show_path_selector(self):
        self.btn_start.setVisible(False)
        self.btn_exit.setVisible(False)
        self.label_info.setText("Укажите корневую папку с установленной игрой War Thunder:")
        self.input_widget.setVisible(True)
        self.checkbox_remember.setVisible(True)
        self.bottom_widget.setVisible(True)
        self.progress_bar.setVisible(False)
        self.path_container.setVisible(True)

    def hide_path_selector(self):
        if hasattr(self, 'auto_start_timer') and self.auto_start_timer.isActive():
            self.auto_start_timer.stop()

        self.path_container.setVisible(False)
        self.btn_start.setVisible(True)
        self.btn_exit.setVisible(True)

    def open_folder_dialog(self):
        if hasattr(self, 'auto_start_timer') and self.auto_start_timer.isActive():
            self.auto_start_timer.stop()
            self.label_info.setText("Укажите корневую папку с установленной игрой War Thunder:")

        folder_selected = QFileDialog.getExistingDirectory(self, "Выберите папку War Thunder")
        if folder_selected:
            self.path_input.setText(folder_selected)

    def validate_path(self, text):
        if hasattr(self, 'auto_start_timer') and self.auto_start_timer.isActive():
            self.auto_start_timer.stop()
            self.label_info.setText("Укажите корневую папку с установленной игрой War Thunder:")

        is_valid = os.path.exists(os.path.join(text, "config.blk"))
        self.btn_next.setEnabled(is_valid)

    def go_to_mod_selector(self):
        self.hide()
        self.selector_window = ModSelectorWindow(self, self.path_input.text())
        self.selector_window.show()

    def reset_to_initial_state(self):
        self.path_container.setVisible(False)
        self.btn_start.setVisible(True)
        self.btn_exit.setVisible(True)
        self.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    menu = MainMenu()
    menu.show()
    sys.exit(app.exec())