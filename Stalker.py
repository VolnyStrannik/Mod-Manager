import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import pygame


class StalkerMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("S.T.A.L.K.E.R. — Директива Монолит")

        self.window_width = 1024
        self.window_height = 576
        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.root.resizable(False, False)

        # Инициализируем аудио-микшер Pygame
        pygame.mixer.init()

        self.canvas = tk.Canvas(root, width=self.window_width, height=self.window_height, bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.last_hovered_button = None

        # ТОЧНАЯ КАЛИБРОВКА КООРДИНАТ (X1, Y1, X2, Y2)
        # Сузили по бокам (575 -> 815) и поймали высоту каждой плашки с учётом зазоров
        self.button_zones = {
            "play": (575, 66, 810, 153),
            "load": (575, 150, 810, 243),
            "settings": (575, 234, 815, 320),
            "manual": (575, 318, 815, 420),
            "exit": (575, 402, 815, 500)
        }

        self.setup_background()
        self.load_audio_assets()
        self.play_bg_music()

        # Привязываем события мыши
        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<Motion>", self.handle_motion)

    def setup_background(self):
        possible_names = ["menu.png", "menu.jpg", "menu.png.png", "ChatGPT Image 28 мая 2026 г., 01_01_49.png"]
        bg_file = None
        for name in possible_names:
            if os.path.exists(name):
                bg_file = name
                break

        if bg_file:
            try:
                raw_image = Image.open(bg_file)
                resized_image = raw_image.resize((self.window_width, self.window_height))
                self.bg_photo = ImageTk.PhotoImage(resized_image)
                self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
                print(f"Успешно загружен фон: {bg_file}")
            except Exception as e:
                self.show_error_screen(f"Ошибка чтения файла: {e}")
        else:
            self.show_error_screen("Критическая ошибка:\nФайл меню не найден в папке проекта!")

    def show_error_screen(self, text):
        self.canvas.configure(bg="#1c1f19")
        self.canvas.create_text(512, 258, text=text, fill="red", font=("Arial", 14), justify="center")

    def load_audio_assets(self):
        self.hover_sound = None
        self.click_sound = None
        try:
            if os.path.exists("audio/hover.wav"):
                self.hover_sound = pygame.mixer.Sound("audio/hover.wav")
            if os.path.exists("audio/click.wav"):
                self.click_sound = pygame.mixer.Sound("audio/click.wav")
        except Exception as e:
            print(f"Предупреждение: Не удалось加载 аудио: {e}")

    def play_bg_music(self):
        try:
            if os.path.exists("audio/music.wav"):
                pygame.mixer.music.load("audio/music.wav")
                pygame.mixer.music.play(loops=-1)
                print("Фоновое музыкальное сопровождение зациклено и запущено.")
            else:
                print("Файл audio/music.wav не найден.")
        except Exception as e:
            print(f"Не удалось запустить фоновую музыку: {e}")

    def check_button_under_mouse(self, x, y):
        for btn_name, coords in self.button_zones.items():
            x1, y1, x2, y2 = coords
            if x1 <= x <= x2 and y1 <= y <= y2:
                return btn_name, coords
        return None, None

    def handle_motion(self, event):
        x, y = event.x, event.y
        btn_name, coords = self.check_button_under_mouse(x, y)

        if btn_name != self.last_hovered_button:
            self.last_hovered_button = btn_name
            self.canvas.delete("hover_effect")

            if btn_name:
                if self.hover_sound:
                    self.hover_sound.play()

                x1, y1, x2, y2 = coords

                # Тонкие настройки внешнего вида рамки
                pad = 2  # Небольшой аккуратный отступ наружу
                line_w = 2  # Толщина линии
                shadow_offset = 2  # Тень для объёма

                # 1. Чёрная тень под рамкой
                self.canvas.create_rectangle(
                    x1 - pad + shadow_offset, y1 - pad + shadow_offset,
                    x2 + pad + shadow_offset, y2 + pad + shadow_offset,
                    outline="#111111", width=line_w + 1, tags="hover_effect"
                )

                # 2. Основная оранжевая рамка
                self.canvas.create_rectangle(
                    x1 - pad, y1 - pad,
                    x2 + pad, y2 + pad,
                    outline="#ff9000", width=line_w, tags="hover_effect"
                )

    def handle_click(self, event):
        x, y = event.x, event.y
        btn_name, _ = self.check_button_under_mouse(x, y)

        if btn_name:
            if self.click_sound:
                self.click_sound.play()

            if btn_name == "play":
                pygame.mixer.music.stop()
                self.start_game()
            elif btn_name == "load":
                messagebox.showinfo("ПДА", "Загрузка данных... Сохранений пока не обнаружено.")
            elif btn_name == "settings":
                messagebox.showinfo("ПДА", "Настройки КПК: Громкость помех — 100%")
            elif btn_name == "manual":
                messagebox.showinfo("Справочник Зоны",
                                    "Доступные разделы:\n1. Дозиметристы (1986)\n2. Группировка 'Monolith'")
            elif btn_name == "exit":
                self.root.destroy()

    def start_game(self):
        messagebox.showinfo("Пролог", "7 апреля 2013 года, ночь...\nВы пролезаете сквозь колючую проволоку...")


if __name__ == "__main__":
    root = tk.Tk()
    app = StalkerMenu(root)
    root.mainloop()