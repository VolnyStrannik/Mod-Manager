import os
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk


class TankGameMenu:

    def __init__(self, root):
        self.root = root
        self.root.title("Tank Game Interface")

        # Устанавливаем размер окна
        self.window_width = 1024
        self.window_height = 576
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.resizable(False, False)

        # Список для хранения кнопок главного меню (чтобы их можно было скрывать)
        self.menu_buttons = []

        # 1. Создаем фон
        self.setup_background()

        # 2. Создаем кнопки главного меню
        self.setup_menu_buttons()

        # 3. Создаем панель настроек (пока держим её скрытой)
        self.setup_settings_panel()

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

            hint = tk.Label(
                self.root,
                text=f"Положите фото '{bg_filename}' в папку со скриптом",
                fg="white",
                bg="#2c3e50",
                font=("Arial", 14),
            )
            hint.place(relx=0.5, rely=0.1, anchor="center")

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
            # Сохраняем кнопку в список, чтобы иметь к ней доступ
            self.menu_buttons.append(btn)

    def setup_settings_panel(self):
        """Создает скрытую панель настроек звука по центру экрана."""
        # Сама тёмная металлическая панель (Фрейм)
        self.settings_panel = tk.Frame(
            self.root, bg="#2b2b2b", bd=6, relief="ridge", width=420, height=380
        )
        # Запрещаем фрейму сжиматься под размер ползунков
        self.settings_panel.pack_propagate(False)

        # Заголовок внутри настроек
        title = tk.Label(
            self.settings_panel,
            text="НАСТРОЙКИ ЗВУКА",
            font=("Impact", 24),
            fg="#e6e6e6",
            bg="#2b2b2b"
        )
        title.pack(pady=(20, 15))

        # Общие стили для текстов и ползунков
        label_style = {"font": ("Impact", 14), "fg": "#8c8d8a", "bg": "#2b2b2b"}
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

        # --- 1. Ползунок: Общий звук ---
        self.lbl_master = tk.Label(self.settings_panel, text="ОБЩИЙ ЗВУК", **label_style)
        self.lbl_master.pack(pady=(10, 0))

        self.slider_master = tk.Scale(self.settings_panel, **slider_style)
        self.slider_master.set(80)  # Громкость по умолчанию
        self.slider_master.pack(pady=(0, 10))

        # --- 2. Ползунок: Звук музыки ---
        self.lbl_music = tk.Label(self.settings_panel, text="ЗВУК МУЗЫКИ", **label_style)
        self.lbl_music.pack(pady=(10, 0))

        self.slider_music = tk.Scale(self.settings_panel, **slider_style)
        self.slider_music.set(50)  # Громкость по умолчанию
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

    # --- Функции-обработчики нажатий ---
    def on_play(self):
        messagebox.showinfo("Меню", "Запуск боевого выезда... В бой!")

    def on_settings(self):
        """Переход в настройки: прячем меню, показываем панель."""
        # Прячем все кнопки главного меню
        for btn in self.menu_buttons:
            btn.place_forget()

        # Выводим панель настроек ровно по центру экрана поверх фона
        self.settings_panel.place(relx=0.5, rely=0.5, anchor="center")

    def on_back_to_menu(self):
        """Возврат в меню: прячем панель, возвращаем кнопки."""
        # Скрываем панель настроек
        self.settings_panel.place_forget()

        # Возвращаем кнопки главного меню на их исходные места
        start_y = 140
        distance_between = 75
        for i, btn in enumerate(self.menu_buttons):
            btn.place(relx=0.5, y=start_y + (i * distance_between), anchor="center")

    def on_collection(self):
        messagebox.showinfo("Collection", "Просмотр вашей доступной техники.")


if __name__ == "__main__":
    root = tk.Tk()
    app = TankGameMenu(root)
    root.mainloop()