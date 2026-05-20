import os
import shutil
import logging
import subprocess
from pathlib import Path
from datetime import datetime

# --- НАСТРОЙКИ ОТЛАДКИ (LOGGING) ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(filename="debug_log.txt", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Настройки путей
DOWNLOADS_PATH = Path(os.path.expanduser("~")) / "Downloads"
TEMP_FOLDERS = [
    Path(os.environ.get("TEMP")),  # Пользовательский кэш
    Path(os.environ.get("SystemRoot")) / "Temp"  # Системный кэш
]

FILE_TYPES = {
    "Изображения": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".csv"],
    "Архивы": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Программы": [".exe", ".msi"],
    "Видео": [".mp4", ".mkv", ".mov", ".avi"],
    "Музыка": [".mp3", ".wav", ".flac"]
}


def format_size(size_in_bytes):
    """Конвертирует байты в читаемый формат (Кб, Мб, Гб)."""
    if size_in_bytes < 1024:
        return f"{size_in_bytes} Б"
    elif size_in_bytes < 1024 ** 2:
        return f"{size_in_bytes / 1024:.2f} КБ"
    elif size_in_bytes < 1024 ** 3:
        return f"{size_in_bytes / (1024 ** 2):.2f} МБ"
    else:
        return f"{size_in_bytes / (1024 ** 3):.2f} ГБ"


def get_free_space():
    """Возвращает объем свободного места на диске C:."""
    total, used, free = shutil.disk_usage("C:")
    return format_size(free)


def send_windows_notification(title, message):
    """Отправляет всплывающее уведомление в Windows."""
    powershell_code = f"""
    [void] [System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms');
    $notification = New-Object System.Windows.Forms.NotifyIcon;
    $notification.Icon = [System.Drawing.SystemIcons]::Information;
    $notification.BalloonTipIcon = 'Info';
    $notification.BalloonTipTitle = '{title}';
    $notification.BalloonTipText = '{message}';
    $notification.Visible = $true;
    $notification.ShowBalloonTip(7000);
    """
    try:
        subprocess.run(["powershell", "-Command", powershell_code], capture_output=True, text=True)
    except Exception as e:
        logging.error(f"Не удалось отправить уведомление: {e}")


def clear_system_cache():
    """Функция очистки временных файлов Windows с подсчетом размера."""
    logging.info("Запуск очистки системного кэша...")
    bytes_deleted = 0
    files_deleted = 0

    for folder in TEMP_FOLDERS:
        logging.info(f"Очистка папки: {folder}")
        if not folder.exists():
            continue

        try:
            for item in folder.iterdir():
                try:
                    # Считаем размер файла перед удалением
                    if item.is_file() and not item.is_symlink():
                        file_size = item.stat().st_size
                    else:
                        file_size = 0  # Для папок точный вес сразу не берем, чтобы не тормозить код

                    if item.is_file() or item.is_symlink():
                        item.unlink()
                        bytes_deleted += file_size
                        files_deleted += 1
                    elif item.is_dir():
                        shutil.rmtree(item)
                        files_deleted += 1
                except Exception:
                    continue
        except PermissionError:
            logging.error(f"Нет прав для чтения папки: {folder}.")
        except Exception as e:
            logging.error(f"Не удалось обработать папку {folder}: {e}")

    readable_size = format_size(bytes_deleted)
    free_space_now = get_free_space()

    logging.info(f"Очистка кэша завершена. Удалено объектов: {files_deleted} ({readable_size}).")
    logging.info(f"Свободного места на диске C: {free_space_now}")
    return readable_size, free_space_now


def sort_files():
    """Функция сортировки файлов в Загрузках с делением по датам."""
    logging.info(f"Запуск сортировки в: {DOWNLOADS_PATH}")

    if not DOWNLOADS_PATH.exists():
        logging.error("Папка Загрузки не найдена!")
        return 0

    files_moved = 0
    for file in DOWNLOADS_PATH.iterdir():
        if file.is_dir() or file.name == "debug_log.txt":
            continue

        extension = file.suffix.lower()
        for category, extensions in FILE_TYPES.items():
            if extension in extensions:
                file_timestamp = file.stat().st_mtime
                folder_date = datetime.fromtimestamp(file_timestamp).strftime("%Y-%m")

                target_dir = DOWNLOADS_PATH / category / folder_date
                target_dir.mkdir(exist_ok=True, parents=True)

                destination = target_dir / file.name
                if destination.exists():
                    destination = target_dir / f"copy_{file.name}"

                try:
                    shutil.move(str(file), str(destination))
                    logging.info(f"Перемещено: {file.name} -> {category}/{folder_date}")
                    files_moved += 1
                except Exception as e:
                    logging.error(f"Ошибка перемещения {file.name}: {e}")
                break

    logging.info(f"Сортировка завершена. Перемещено файлов: {files_moved}")
    return files_moved


if __name__ == "__main__":
    while True:
        print("\n" + "=" * 30)
        print("    WINDOWS SYSTEM UTILITY    ")
        print("=" * 30)
        print("1. Очистить системный кэш")
        print("2. Сортировать папку Загрузки")
        print("3. Выполнить всё вместе")
        print("4. Выход")
        print("=" * 30)

        choice = input("Выберите пункт меню (1-4): ").strip()

        if choice == "1":
            deleted_size, free_space = clear_system_cache()
            send_windows_notification(
                "Очистка завершена! 🧹",
                f"Удалено мусора: {deleted_size}.\nСвободно на диске C: {free_space}."
            )

        elif choice == "2":
            moved_count = sort_files()
            free_space = get_free_space()
            send_windows_notification(
                "Сортировка завершена! 📁",
                f"Перемещено файлов: {moved_count}.\nДоступно места: {free_space}."
            )

        elif choice == "3":
            deleted_size, free_space = clear_system_cache()
            moved_count = sort_files()
            # Обновляем инфо о месте после сортировки файлов
            free_space = get_free_space()
            send_windows_notification(
                "Уборка полностью завершена! 🎉",
                f"Очищено кэша: {deleted_size}.\nРазобрано файлов: {moved_count}.\nОсталось места на диске C: {free_space}."
            )

        elif choice == "4":
            print("\nПрограмма завершена. До встречи!")
            break

        else:
            print("\nОшибка: Неверный ввод! Пожалуйста, выберите число от 1 до 4.")