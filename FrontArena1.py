import os
import tkinter as tk
from tkinter import messagebox

import self
from PIL import Image, ImageTk
import pygame  # Импортируем библиотеку для работы со звуком


class TankGameMenu:

    def __init__(self, root):
        self.root = root
        self.root.title("Tank Game Interface")

        # Устанавливаем размер окна
        self.window_width = 1024
        self.window_height = 576
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.resizable(False, False)

        # Список для хранения кнопок главного меню
        self.menu_buttons = []

        # Инициализируем звуковой движок Pygame
        pygame.mixer.init()
        self.load_audio()

        # 1. Создаем фон
        self.setup_background()

        # 2. Создаем кнопки главного меню
        self.setup_menu_buttons()

        # 3. Создаем панель настроек
        self.setup_settings_panel()

    def load_audio(self):
        """Загружает фоновую музыку и звуки эффектов."""
        # Сначала определяем папку скрипта:
        current_dir = os.path.dirname(os.path.abspath(__file__))

        # Прописываем скрытые расширения, которые дорисовала Windows
        self.music_path = os.path.join(current_dir, "audio", "music.mp3.mp3")
        self.click_path = os.path.join(current_dir, "audio", "click.wav.mp3")

        # Загружаем фоновую музыку
        if os.path.exists(self.music_path):
            pygame.mixer.music.load(self.music_path)
            pygame.mixer.music.set_volume(0.5)  # Громкость музыки 50% при старте
            pygame.mixer.music.play(-1)  # Означает играть бесконечно по кругу
        else:
            print(f"Предупреждение: Музыка '{self.music_path}' не найдена.")

        # Загружаем звук клика
        if os.path.exists(self.click_path):
            self.click_sound = pygame.mixer.Sound(self.click_path)
            self.click_sound.set_volume(0.8)  # Громкость клика 80% при старте
        else:
            self.click_sound = None
            print(f"Предупреждение: Звук клика '{self.click_path}' не найден.")
    def play_click(self):
        """Воспроизводит звук клика, если он загружен."""
        if self.click_sound:
            self.click_sound.play()

    def setup_background(self):
        """Загружает фоновое изображение или ставит заглушку, если файла нет."""
        bg_filename = "background.webp"

        if os.path.exists(bg_filename):
            img = Image.open(bg_filename)
            img = img.resize(
                (self.window_width, self.window_height), Image.Resampling.LANCZOS
            )
            self.bg_image = ImageTk.PhotoImage(img)

            self.bg_label = tk.Label(self.root, image=self.bg_image)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            print(f"Предупреждение: Файл '{bg_filename}' не найден.")
            self.bg_label = tk.Label(self.root, bg="#2c3e50")
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    def setup_menu_buttons(self):
        """Создает стилизованные кнопки меню."""
        buttons_data = [
            ("ИГРАТЬ", self.on_play),
            ("НАСТРОЙКИ", self.on_settings),
            ("КОЛЛЕКЦИЯ", self.on_collection),
            ("ВЫХОД", self.root.quit),
        ]

        button_style = {
            "font": ("Impact", 22),
            "fg": "#1a1a1a",
            "bg": "#8c8d8a",
            "activebackground": "#a6a7a4",
            "activeforeground": "#000000",
            "bd": 4,
            "relief": "ridge",
            "width": 16,
            "cursor": "hand2",
        }

        start_y = 140
        distance_between = 75

        for i, (text, command) in enumerate(buttons_data):
            btn = tk.Button(self.root, text=text, command=command, **button_style)
            btn.place(relx=0.5, y=start_y + (i * distance_between), anchor="center")
            self.menu_buttons.append(btn)

    def setup_settings_panel(self):
        """Создает панель настроек звука."""
        self.settings_panel = tk.Frame(
            self.root, bg="#2b2b2b", bd=6, relief="ridge", width=420, height=380
        )
        self.settings_panel.pack_propagate(False)

        title = tk.Label(
            self.settings_panel,
            text="НАСТРОЙКИ ЗВУКА",
            font=("Impact", 24),
            fg="#e6e6e6",
            bg="#2b2b2b"
        )
        title.pack(pady=(20, 15))

        label_style = {"font": ("Impact", 14), "fg": "#8c8d8a", "bg": "#2b2b2b"}

        # Обрати внимание: мы привязали функции изменения громкости через command=
        slider_style = {
            "from_": 0, "to": 100,
            "orient": "horizontal",
            "length": 320,
            "font": ("Arial", 10, "bold"),
            "fg": "#e6e6e6", "bg": "#2b2b2b",
            "activebackground": "#8c8d8a",
            "troughcolor": "#1a1a1a",
            "highlightthickness": 0
        }

        # --- 1. Ползунок: Общий звук (эффекты клика) ---
        self.lbl_master = tk.Label(self.settings_panel, text="ОБЩИЙ ЗВУК", **label_style)
        self.lbl_master.pack(pady=(10, 0))

        self.slider_master = tk.Scale(self.settings_panel, command=self.update_master_volume, **slider_style)
        self.slider_master.set(80)
        self.slider_master.pack(pady=(0, 10))

        # --- 2. Ползунок: Звук музыки ---
        self.lbl_music = tk.Label(self.settings_panel, text="ЗВУК МУЗЫКИ", **label_style)
        self.lbl_music.pack(pady=(10, 0))

        self.slider_music = tk.Scale(self.settings_panel, command=self.update_music_volume, **slider_style)
        self.slider_music.set(50)
        self.slider_music.pack(pady=(0, 25))

        # --- 3. Кнопка НАЗАД ---
        back_btn_style = {
            "font": ("Impact", 18),
            "fg": "#1a1a1a", "bg": "#8c8d8a",
            "activebackground": "#a6a7a4", "activeforeground": "#000000",
            "bd": 4, "relief": "ridge", "width": 12, "cursor": "hand2"
        }
        self.btn_back = tk.Button(
            self.settings_panel, text="НАЗАД", command=self.on_back_to_menu, **back_btn_style
        )
        self.btn_back.pack(pady=10)

    # --- Функции динамического изменения громкости ---
    def update_master_volume(self, val):
        """Меняет громкость звуковых эффектов (кликов)."""
        volume = float(val) / 100  # Переводим из 0-100 в формат 0.0-1.0
        if self.click_sound:
            self.click_sound.set_volume(volume)

    def update_music_volume(self, val):
        """Меняет громкость фоновой музыки."""
        volume = float(val) / 100  # Переводим из 0-100 в формат 0.0-1.0
        pygame.mixer.music.set_volume(volume)

    # --- Функции-обработчики нажатий ---
    def on_play(self):
        self.play_click()
        messagebox.showinfo("Меню", "Запуск боевого выезда... В бой!")

    def on_settings(self):
        self.play_click()
        for btn in self.menu_buttons:
            btn.place_forget()
        self.settings_panel.place(relx=0.5, rely=0.5, anchor="center")

    def on_back_to_menu(self):
        self.play_click()
        self.settings_panel.place_forget()

        start_y = 140
        distance_between = 75
        for i, btn in enumerate(self.menu_buttons):
            btn.place(relx=0.5, y=start_y + (i * distance_between), anchor="center")

    def on_collection(self):
        self.play_click()
        messagebox.showinfo("Коллекция", "Просмотр вашей доступной техники.")


if __name__ == "__main__":
    root = tk.Tk()
    app = TankGameMenu(root)
    root.mainloop()