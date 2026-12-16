"""
Очистка диска C: — остаётся только Windows.

Запуск (от имени администратора):
    python clean_c_drive.py            # проверка: только показывает, что будет удалено
    python clean_c_drive.py --run      # реальное удаление (после подтверждения)
    python clean_c_drive.py --run --wipe-programs   # удалять и Program Files

ВНИМАНИЕ: удаление необратимо. Сделай резервную копию нужного заранее.
"""
import ctypes
import os
import shutil
import stat
import sys

DRIVE = "C:\\"

# Корневые элементы, которые НЕ трогаем (нужны для работы Windows)
KEEP_ROOT = {
    "windows", "users", "programdata", "recovery", "system volume information",
    "$recycle.bin", "$windows.~bt", "$windows.~ws", "boot", "efi",
    "pagefile.sys", "hiberfil.sys", "swapfile.sys", "bootmgr", "bootnxt",
    "config.msi", "documents and settings", "msocache", "perflogs",
}
PROGRAM_DIRS = {"program files", "program files (x86)"}

# Внутри Users остаются системные профили
KEEP_USERS = {"default", "default user", "public", "all users", "desktop.ini"}
# Внутри профиля пользователя чистим только эти папки (AppData не трогаем — там настройки Windows)
USER_CLEAN = {"desktop", "documents", "downloads", "pictures", "videos",
              "music", "onedrive", "saved games", "favorites", "contacts", "links", "3d objects"}


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def on_rm_error(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception as e:
        print(f"  [пропущено] {path}: {e}")


def collect_targets(wipe_programs):
    targets = []
    for name in os.listdir(DRIVE):
        low = name.lower()
        full = os.path.join(DRIVE, name)
        if low in PROGRAM_DIRS:
            if wipe_programs:
                targets.append(full)
            continue
        if low in KEEP_ROOT:
            continue
        targets.append(full)

    users = os.path.join(DRIVE, "Users")
    if os.path.isdir(users):
        for user in os.listdir(users):
            if user.lower() in KEEP_USERS:
                continue
            uhome = os.path.join(users, user)
            if not os.path.isdir(uhome):
                continue
            for item in os.listdir(uhome):
                if item.lower() in USER_CLEAN:
                    targets.append(os.path.join(uhome, item))
    return targets


def delete(path):
    try:
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path, onerror=on_rm_error)
        else:
            os.chmod(path, stat.S_IWRITE)
            os.remove(path)
        print(f"  удалено: {path}")
    except Exception as e:
        print(f"  [ошибка] {path}: {e}")


def main():
    run = "--run" in sys.argv
    wipe_programs = "--wipe-programs" in sys.argv

    if os.name != "nt":
        sys.exit("Скрипт только для Windows.")
    if not is_admin():
        sys.exit("Запусти от имени администратора.")

    me = os.path.abspath(__file__).lower()
    targets = [t for t in collect_targets(wipe_programs) if not me.startswith(t.lower())]

    print(f"Найдено объектов к удалению: {len(targets)}\n")
    for t in targets:
        print(" -", t)

    if not run:
        print("\nЭто была проверка. Для удаления добавь флаг --run")
        return

    print("\nУдаление НЕОБРАТИМО.")
    if input('Для продолжения введи слово УДАЛИТЬ: ').strip() != "УДАЛИТЬ":
        sys.exit("Отменено.")

    for t in targets:
        delete(t)
    print("\nГотово. Часть файлов, занятых системой, могла остаться.")


if __name__ == "__main__":
    main()
