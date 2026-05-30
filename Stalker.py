import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import pygame
import json


class StalkerMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("S.T.A.L.K.E.R. — Директива Монолит")

        # Базовые константы для масштабирования (пропорции 16:9)
        self.base_width = 1024
        self.base_height = 576

        self.settings_file = "settings.json"

        # Загружаем настройки
        self.load_settings()

        # Применяем режим экрана при старте
        if self.is_fullscreen:
            self.window_width = self.root.winfo_screenwidth()
            self.window_height = self.root.winfo_screenheight()
            self.root.attributes("-fullscreen", True)
        else:
            self.root.geometry(f"{self.window_width}x{self.window_height}")

        self.root.resizable(False, False)
        self.current_screen = "main"

        pygame.mixer.init()

        self.canvas = tk.Canvas(root, width=self.window_width, height=self.window_height, bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.last_hovered_button = None

        # Идеально подогнанные координаты кнопок главного меню со скриншота
        self.main_button_zones = {
            "play": (575, 66, 815, 153),
            "load": (575, 150, 815, 243),
            "settings": (575, 234, 815, 320),
            "manual": (575, 318, 815, 420),
            "exit": (575, 402, 815, 500)
        }

        # Координаты кнопок интерфейса настроек
        self.settings_button_zones = {
            "fullscreen": (575, 395, 815, 435),
            "back": (575, 455, 815, 495)
        }

        self.setup_background()
        self.load_audio_assets()
        self.play_bg_music()

        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<Motion>", self.handle_motion)

    # --- СИСТЕМА НАСТРОЕК (JSON) ---
    def load_settings(self):
        default_settings = {
            "window_width": 1024,
            "window_height": 576,
            "master_volume": 0.8,
            "music_volume": 0.7,
            "sfx_volume": 0.7,
            "is_fullscreen": False
        }

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    self.window_width = config.get("window_width", 1024)
                    self.window_height = config.get("window_height", 576)
                    self.master_volume = config.get("master_volume", 0.8)
                    self.music_volume = config.get("music_volume", 0.7)
                    self.sfx_volume = config.get("sfx_volume", 0.7)
                    self.is_fullscreen = config.get("is_fullscreen", False)
                    return
            except Exception as e:
                print(f"Ошибка чтения файла настроек: {e}")

        self.window_width = default_settings["window_width"]
        self.window_height = default_settings["window_height"]
        self.master_volume = default_settings["master_volume"]
        self.music_volume = default_settings["music_volume"]
        self.sfx_volume = default_settings["sfx_volume"]
        self.is_fullscreen = default_settings["is_fullscreen"]

    def save_settings(self):
        config = {
            "window_width": self.window_width,
            "window_height": self.window_height,
            "master_volume": self.master_volume,
            "music_volume": self.music_volume,
            "sfx_volume": self.sfx_volume,
            "is_fullscreen": self.is_fullscreen
        }
        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    @property
    def scale_x(self):
        return self.window_width / self.base_width

    @property
    def scale_y(self):
        return self.window_height / self.base_height

    def setup_background(self):
        if hasattr(self, 'bg_image_id'):
            self.canvas.delete(self.bg_image_id)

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
                self.bg_image_id = self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
                self.canvas.tag_lower(self.bg_image_id)
            except Exception as e:
                self.show_error_screen(f"Ошибка чтения файла: {e}")
        else:
            self.show_error_screen("Критическая ошибка:\nФайл меню не найден!")

    def show_error_screen(self, text):
        self.canvas.configure(bg="#1c1f19")
        self.canvas.create_text(self.window_width // 2, self.window_height // 2, text=text, fill="red",
                                font=("Arial", 14), justify="center")

    def load_audio_assets(self):
        self.hover_sound = None
        self.click_sound = None
        try:
            if os.path.exists("audio/hover.wav"):
                self.hover_sound = pygame.mixer.Sound("audio/hover.wav")
            if os.path.exists("audio/click.wav"):
                self.click_sound = pygame.mixer.Sound("audio/click.wav")
            self.update_actual_volumes()
        except Exception as e:
            print(f"Предупреждение: {e}")

    def play_bg_music(self):
        try:
            if os.path.exists("audio/music.wav"):
                pygame.mixer.music.load("audio/music.wav")
                pygame.mixer.music.play(loops=-1)
                self.update_actual_volumes()
        except Exception as e:
            print(f"Ошибка музыки: {e}")

    def update_actual_volumes(self):
        actual_music = self.music_volume * self.master_volume
        actual_sfx = self.sfx_volume * self.master_volume
        pygame.mixer.music.set_volume(actual_music)
        if self.hover_sound:
            self.hover_sound.set_volume(actual_sfx)
        if self.click_sound:
            self.click_sound.set_volume(actual_sfx)

    def set_master_volume(self, val):
        self.master_volume = float(val) / 100
        self.update_actual_volumes()

    def set_music_volume(self, val):
        self.music_volume = float(val) / 100
        self.update_actual_volumes()

    def set_sfx_volume(self, val):
        self.sfx_volume = float(val) / 100
        self.update_actual_volumes()

    def change_resolution(self, res_string):
        self.is_fullscreen = False
        self.root.attributes("-fullscreen", False)

        width, height = map(int, res_string.split("x"))
        self.window_width = width
        self.window_height = height

        self.root.geometry(f"{self.window_width}x{self.window_height}")
        self.canvas.config(width=self.window_width, height=self.window_height)

        self.setup_background()
        if self.current_screen == "settings":
            self.show_settings_screen()
        else:
            self.show_main_menu()

    # --- ПЕРЕКЛЮЧАТЕЛЬ ПОЛНОГО ЭКРАНА ---
    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        if self.is_fullscreen:
            self.window_width = self.root.winfo_screenwidth()
            self.window_height = self.root.winfo_screenheight()
            self.root.attributes("-fullscreen", True)
        else:
            width, height = map(int, self.res_var.get().split("x"))
            self.window_width = width
            self.window_height = height
            self.root.attributes("-fullscreen", False)
            self.root.geometry(f"{self.window_width}x{self.window_height}")

        self.canvas.config(width=self.window_width, height=self.window_height)
        self.setup_background()
        self.show_settings_screen()

    # --- ИНТЕРФЕЙС НАСТРОЕК ---
    def show_settings_screen(self):
        self.current_screen = "settings"
        self.clear_settings_widgets()
        self.canvas.delete("hover_effect")
        self.last_hovered_button = None

        sx, sy = self.scale_x, self.scale_y

        self.canvas.create_rectangle(550 * sx, 25 * sy, 840 * sx, 535 * sy, fill="#1c1f19", outline="#ff9000", width=2,
                                     tags="settings_ui")
        self.canvas.create_text(695 * sx, 50 * sy, text="НАСТРОЙКИ КПК", fill="#ff9000",
                                font=("Arial", int(13 * sy), "bold"), tags="settings_ui")

        # 1. Ползунки звука
        self.master_scale = tk.Scale(self.root, from_=0, to=100, orient="horizontal", bg="#1c1f19", fg="#ff9000",
                                     troughcolor="#0b0c08", activebackground="#ff9000", highlightthickness=0,
                                     font=("Arial", int(9 * sy), "bold"), label="Общая громкость",
                                     command=self.set_master_volume)
        self.master_scale.set(int(self.master_volume * 100))
        self.canvas.create_window(695 * sx, 110 * sy, window=self.master_scale, width=240 * sx, tags="settings_ui")

        self.music_scale = tk.Scale(self.root, from_=0, to=100, orient="horizontal", bg="#1c1f19", fg="#ff9000",
                                    troughcolor="#0b0c08", activebackground="#ff9000", highlightthickness=0,
                                    font=("Arial", int(9 * sy), "bold"), label="Громкость музыки",
                                    command=self.set_music_volume)
        self.music_scale.set(int(self.music_volume * 100))
        self.canvas.create_window(695 * sx, 190 * sy, window=self.music_scale, width=240 * sx, tags="settings_ui")

        self.sfx_scale = tk.Scale(self.root, from_=0, to=100, orient="horizontal", bg="#1c1f19", fg="#ff9000",
                                  troughcolor="#0b0c08", activebackground="#ff9000", highlightthickness=0,
                                  font=("Arial", int(9 * sy), "bold"), label="Громкость эффектов",
                                  command=self.set_sfx_volume)
        self.sfx_scale.set(int(self.sfx_volume * 100))
        self.canvas.create_window(695 * sx, 270 * sy, window=self.sfx_scale, width=240 * sx, tags="settings_ui")

        # 2. Выбор разрешения (включая 1920x1080)
        self.canvas.create_text(695 * sx, 325 * sy, text="Разрешение экрана:", fill="#ff9000",
                                font=("Arial", int(9 * sy), "bold"), tags="settings_ui")
        self.res_var = tk.StringVar(self.root)

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r") as f:
                    cfg = json.load(f)
                    self.res_var.set(f"{cfg.get('window_width', 1024)}x{cfg.get('window_height', 576)}")
            except:
                self.res_var.set(f"{self.window_width}x{self.window_height}")
        else:
            self.res_var.set(f"{self.window_width}x{self.window_height}")

        resolutions = ["1024x576", "1280x720", "1600x900", "1920x1080"]
        self.res_menu = tk.OptionMenu(self.root, self.res_var, *resolutions, command=self.change_resolution)
        self.res_menu.config(bg="#252920", fg="#ff9000", activebackground="#ff9000", activeforeground="#1c1f19",
                             highlightthickness=0, font=("Arial", int(9 * sy)))
        self.res_menu["menu"].config(bg="#1c1f19", fg="#ff9000")
        self.canvas.create_window(695 * sx, 350 * sy, window=self.res_menu, width=160 * sx, tags="settings_ui")

        # 3. Кнопка переключения полного экрана
        bx1, by1, bx2, by2 = self.settings_button_zones["fullscreen"]
        fs_label = "ЭКРАН: ПОЛНЫЙ" if self.is_fullscreen else "ЭКРАН: ОКОННЫЙ"
        self.canvas.create_rectangle(bx1 * sx, by1 * sy, bx2 * sx, by2 * sy, fill="#252920", outline="#555555", width=1,
                                     tags="settings_ui")
        self.canvas.create_text(695 * sx, 415 * sy, text=fs_label, fill="#ff9000", font=("Arial", int(10 * sy), "bold"),
                                tags="settings_ui")

        # 4. Кнопка НАЗАД
        bx2_1, by2_1, bx2_2, by2_2 = self.settings_button_zones["back"]
        self.canvas.create_rectangle(bx2_1 * sx, by2_1 * sy, bx2_2 * sx, by2_2 * sy, fill="#252920", outline="#555555",
                                     width=1, tags="settings_ui")
        self.canvas.create_text(695 * sx, 475 * sy, text="НАЗАД", fill="#ff9000", font=("Arial", int(11 * sy), "bold"),
                                tags="settings_ui")

    def show_main_menu(self):
        self.current_screen = "main"
        self.canvas.delete("hover_effect")
        self.canvas.delete("settings_ui")
        self.clear_settings_widgets()
        self.last_hovered_button = None

    def clear_settings_widgets(self):
        for widget_name in ['master_scale', 'music_scale', 'sfx_scale', 'res_menu']:
            if hasattr(self, widget_name):
                getattr(self, widget_name).destroy()

    def check_button_under_mouse(self, x, y, zones):
        sx, sy = self.scale_x, self.scale_y
        for btn_name, coords in zones.items():
            x1, y1, x2, y2 = coords
            if (x1 * sx) <= x <= (x2 * sx) and (y1 * sy) <= y <= (y2 * sy):
                return btn_name, (x1 * sx, y1 * sy, x2 * sx, y2 * sy)
        return None, None

    def handle_motion(self, event):
        x, y = event.x, event.y
        zones = self.main_button_zones if self.current_screen == "main" else self.settings_button_zones
        btn_name, scaled_coords = self.check_button_under_mouse(x, y, zones)

        if btn_name != self.last_hovered_button:
            self.last_hovered_button = btn_name
            self.canvas.delete("hover_effect")

            if btn_name:
                if self.hover_sound:
                    self.hover_sound.play()

                x1, y1, x2, y2 = scaled_coords
                pad = 2
                self.canvas.create_rectangle(x1 - pad + 2, y1 - pad + 2, x2 + pad + 2, y2 + pad + 2, outline="#111111",
                                             width=3, tags="hover_effect")
                self.canvas.create_rectangle(x1 - pad, y1 - pad, x2 + pad, y2 + pad, outline="#ff9000", width=2,
                                             tags="hover_effect")

    def handle_click(self, event):
        x, y = event.x, event.y

        if self.current_screen == "main":
            btn_name, _ = self.check_button_under_mouse(x, y, self.main_button_zones)
            if btn_name:
                if self.click_sound:
                    self.click_sound.play()

                if btn_name == "play":
                    pygame.mixer.music.stop()
                    messagebox.showinfo("Пролог",
                                        "7 апреля 2013 года, ночь...\nВы пролезаете сквозь колючую проволоку...")
                elif btn_name == "load":
                    messagebox.showinfo("ПДА", "Загрузка данных... Сохранений пока не обнаружено.")
                elif btn_name == "settings":
                    self.show_settings_screen()
                elif btn_name == "manual":
                    messagebox.showinfo("Справочник Зоны",
                                        "Доступные разделы:\n1. Дозиметристы (1986)\n2. Группировка 'Monolith'")
                elif btn_name == "exit":
                    self.root.destroy()

        elif self.current_screen == "settings":
            btn_name, _ = self.check_button_under_mouse(x, y, self.settings_button_zones)
            if btn_name == "fullscreen":
                if self.click_sound:
                    self.click_sound.play()
                self.toggle_fullscreen()
            elif btn_name == "back":
                if self.click_sound:
                    self.click_sound.play()
                self.save_settings()
                self.show_main_menu()


if __name__ == "__main__":
    root = tk.Tk()
    app = StalkerMenu(root)
    root.mainloop()