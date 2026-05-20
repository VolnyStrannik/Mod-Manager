import os
import customtkinter as ctk
from PIL import Image

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class FrontArenaUI(ctk.CTk):
    def init(self):
        super().__init__()

        self.title("ФРОНТ АРЕНА 1941 - Интерфейс")
        self.geometry("800x600")
        self.resizable(False, False)

        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        self.show_main_menu()

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def show_main_menu(self):
        self.clear_container()

        title_label = ctk.CTkLabel(
            self.main_container,
            text="ФРОНТ АРЕНА",
            font=ctk.CTkFont(size=42, weight="bold", family="Arial")
        )
        title_label.pack(pady=(120, 10))

        subtitle_label = ctk.CTkLabel(
            self.main_container,
            text="СТРАТЕГИЧЕСКИЙ СИМУЛЯТОР 1941",
            font=ctk.CTkFont(size=14, weight="bold", family="Arial"),
            text_color="#3B8ED0"
        )
        subtitle_label.pack(pady=(0, 40))

        start_btn = ctk.CTkButton(
            self.main_container,
            text="ВСТУПИТЬ В БОЙ (ВЫБОР ВОЙСК)",
            command=self.show_army_cards,
            width=320, height=55, font=ctk.CTkFont(size=16, weight="bold")
        )
        start_btn.pack(pady=15)

        exit_btn = ctk.CTkButton(
            self.main_container,
            text="ВЫХОД ИЗ ИГРЫ",
            command=self.quit,
            fg_color="#A32A2A", hover_color="#7A1E1E",
            width=320, height=55, font=ctk.CTkFont(size=16, weight="bold")
        )
        exit_btn.pack(pady=15)

    def show_army_cards(self):
        self.clear_container()

        top_bar = ctk.CTkFrame(self.main_container, height=60, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=10)

        back_btn = ctk.CTkButton(top_bar, text="⬅ В меню", command=self.show_main_menu, width=100)
        back_btn.pack(side="left", padx=20, pady=10)

        screen_title = ctk.CTkLabel(top_bar, text="ШТАБ: СТРУКТУРА ДИВИЗИИ", font=ctk.CTkFont(size=22, weight="bold"))
        screen_title.pack(side="left", padx=110, pady=10)

        cards_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        cards_frame.pack(fill="both", expand=True, padx=30, pady=20)

        units = [
            {"name": "Танк Т-34", "hp": "120", "atk": "45", "armor": "Высокая",
             "desc": "Тяжелый прорывной юнит.\nЭффективен против пехоты."},
            {"name": "Штурмовая Пехота", "hp": "60", "atk": "15", "armor": "Нет",
             "desc": "Основной стрелковый отряд.\nЗахватывает здания и базы."},
            {"name": "Гаубица (Арт)", "hp": "80", "atk": "60", "armor": "Низкая",
             "desc": "Дальнобойное орудие.\nУничтожает доты и танки."}
        ]

        for i, unit in enumerate(units):
            card = ctk.CTkFrame(cards_frame, width=220, height=380, corner_radius=15, border_width=2,
                                border_color="#3B8ED0")
            card.grid(row=0, column=i, padx=15, pady=10)
            card.grid_propagate(False)

            img_placeholder = ctk.CTkFrame(card, width=190, height=140, fg_color="#2B2B2B", corner_radius=10)
            img_placeholder.pack(pady=15, padx=15)
            img_label = ctk.CTkLabel(img_placeholder, text="📸 [МИНИАТЮРА ТЕХНИКИ]", font=ctk.CTkFont(size=12))
            img_label.pack(expand=True)

            name_lbl = ctk.CTkLabel(card, text=unit["name"], font=ctk.CTkFont(size=18, weight="bold"))
            name_lbl.pack(pady=5)

            stats_text = f"❤️ Здоровье: {unit['hp']}\n⚔️ Атака: {unit['atk']}\n🛡️ Броня: {unit['armor']}"
            stats_lbl = ctk.CTkLabel(card, text=stats_text, justify="left", font=ctk.CTkFont(size=13))
            stats_lbl.pack(pady=5, padx=15, anchor="w")

            desc_lbl = ctk.CTkLabel(card, text=unit["desc"], justify="left", font=ctk.CTkFont(size=11),
                                    text_color="gray")
            desc_lbl.pack(pady=10, padx=15, anchor="w")
if __name__ == "__main__":
    app = FrontArenaUI()
    app.mainloop()