import os
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk


class TankGameMenu:

    def __init__(self, root):
        self.root = root
        self.root.title("Tank Game Interface")

        # Устанавливаем размер окна (примерно под пропорции вашей картинки)
        self.window_width = 1024
        self.window_height = 576
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.resizable(False, False)

        # 1. Создаем фон
        self.setup_background()

        # 2. Создаем кнопки
        self.setup_menu_buttons()

    def setup_background(self):
        """Загружает фоновое изображение или ставит заглушку, если файла нет."""
        bg_filename = "background.webp"

        if os.path.exists(bg_filename):
            # Открываем и подгоняем картинку под размер окна
            img = Image.open(bg_filename)
            img = img.resize(
                (self.window_width, self.window_height), Image.Resampling.LANCZOS
            )
            self.bg_image = ImageTk.PhotoImage(img)

            # Размещаем картинку как подложку
            self.bg_label = tk.Label(self.root, image=self.bg_image)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            # Если картинки нет рядом с файлом скрипта
            print(f"Предупреждение: Файл '{bg_filename}' не найден.")
            self.bg_label = tk.Label(self.root, bg="#2c3e50")
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

            # Текст-подсказка по центру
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
        # Названия кнопок точно как на фото
        buttons_data = [
            ("ИГРАТЬ", self.on_play),
            ("НАСТРОЙКИ", self.on_settings),
            ("КОЛЛЕКЦИЯ", self.on_collection),
            ("ВЫХОД", self.root.quit),
        ]

        # Настройка стиля (шрифт Impact отлично передает этот блочный "военный" стиль)
        button_style = {
            "font": ("Impact", 22),
            "fg": "#1a1a1a",  # Темно-серый цвет текста
            "bg": "#8c8d8a",  # Базовый цвет кнопки (имитация металла)
            "activebackground": "#a6a7a4",  # Цвет при клике
            "activeforeground": "#000000",
            "bd": 4,  # Толщина рамки
            "relief": "ridge",  # Выпуклый "металлический" тип рамки
            "width": 16,  # Ширина кнопки
            "cursor": "hand2",  # Курсор при наведении
        }

        # Начальная координата Y для первой кнопки (чуть смещено к центру)
        start_y = 140
        distance_between = 75  # Расстояние между кнопками

        for i, (text, command) in enumerate(buttons_data):
            btn = tk.Button(self.root, text=text, command=command, **button_style)

            # Размещаем по центру экрана (relx=0.5), рассчитывая высоту для каждой
            btn.place(relx=0.5, y=start_y + (i * distance_between), anchor="center")

    # --- Функции-обработчики нажатий ---
    def on_play(self):
        messagebox.showinfo("Меню", "Запуск боевого выезда... В бой!")

    def on_settings(self):
        messagebox.showinfo("Настройки", "Открытие окна настроек графики и звука.")

    def on_collection(self):
        messagebox.showinfo("Коллекция", "Просмотр вашей доступной техники.")


if __name__ == "__main__":
    root = tk.Tk()
    app = TankGameMenu(root)
    root.mainloop()