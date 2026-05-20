import os

def open_path(path):
    # Автоматически расширяет системные пути типа %USERPROFILE%
    full_path = os.path.expandvars(path)
    if os.path.exists(full_path):
        os.startfile(full_path)
    else:
        print(f"Ошибка: Путь не найден -> {full_path}")

def main():
    # --- ПРОПИШИ ПУТЬ К СВОЕЙ ИГРЕ ТУТ ---
    wt_root = r"C:\Program Files (x86)\Steam\steamapps\common\War Thunder"
    wt_skins = os.path.join(wt_root, "UserSkins")

    while True:
        print("\n--- ЧТО ОТКРЫТЬ? ---")
        print("1. Корневая папка War Thunder")
        print("2. Папка UserSkins (WT)")
        print("3. Загрузки")
        print("4. Документы")
        print("5. Изображения")
        print("6. Видео")
        print("7. Музыка")
        print("0. Выход")

        choice = input("\nВыбери номер: ")

        if choice == "1":
            open_path(wt_root)
        elif choice == "2":
            open_path(wt_skins)
        elif choice == "3":
            open_path("%USERPROFILE%\\Downloads")
        elif choice == "4":
            open_path("%USERPROFILE%\\Documents")
        elif choice == "5":
            open_path("%USERPROFILE%\\Pictures")
        elif choice == "6":
            open_path("%USERPROFILE%\\Videos")
        elif choice == "7":
            open_path("%USERPROFILE%\\Music")
        elif choice == "0":
            break
        else:
            print("Неверный ввод, попробуй еще раз.")

if __name__ == "__main__":
    main()