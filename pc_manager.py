import os, shutil, psutil, platform, subprocess, ctypes
# Цвета по твоему списку
R, Y, B, W, O, G, RS, BD = "\033[31m", "\033[33m", "\033[34m", "\033[37m", "\033[38;5;208m", "\033[32m", "\033[0m", "\033[1m"

def get_s(b):
    for u in ["","K","M","G","T"]:
        if b < 1024: return f"{b:.2f}{u}B"
        b /= 1024

def get_d_s(p):
    total = 0
    try:
        with os.scandir(p) as it:
            for e in it:
                if e.is_file(): total += e.stat().st_size
                elif e.is_dir(): total += get_d_s(e.path)
    except: pass
    return total

def clr():
    print(f"\n{R}>>> Чистка...{RS}"); f_ls = [os.environ.get('TEMP'), r'C:\Windows\Temp']
    d, c = 0, 0
    for f in f_ls:
        if not f or not os.path.exists(f): continue
        for i in os.listdir(f):
            p = os.path.join(f, i)
            try:
                sz = os.path.getsize(p) if os.path.isfile(p) else 0
                if os.path.isfile(p): os.unlink(p)
                else: shutil.rmtree(p)
                d += sz; c += 1
            except: continue
    print(f"{R}Готово! Объектов: {c} | Свободно: {get_s(d)}{RS}")

def anz():
    print(f"\n{Y}>>> Анализ...{RS}"); data = []
    for p in [r"C:\Program Files", r"C:\Program Files (x86)"]:
        if not os.path.exists(p): continue
        for i in os.listdir(p):
            fp = os.path.join(p, i)
            if os.path.isdir(fp):
                print(f" Вес: {i[:15]}...", end="\r"); s = get_d_s(fp)
                if s > 10*1024*1024: data.append((i, s))
    data.sort(key=lambda x: x[1], reverse=True)
    print(f"\n{Y}--- ТОП-10 ПАПОК ---{RS}")
    for n, s in data[:10]: print(f"{Y}{n[:25]:<25} | {get_s(s)}{RS}")

def spc():
    gpu = "N/A"
    try: gpu = subprocess.check_output("wmic path win32_VideoController get name", shell=True).decode().split('\n')[1].strip()
    except: pass
    print(f"\n{B}ЦП: {platform.processor()}\nГПУ: {gpu}\nОЗУ: {get_s(psutil.virtual_memory().total)}{RS}")

def top_m():
    print(f"\n{O}--- ТОП ОЗУ ---{RS}")
    ps = sorted([(p.info['name'], p.info['memory_info'].rss) for p in psutil.process_iter(['name', 'memory_info'])], key=lambda x: x[1], reverse=True)
    for n, m in ps[:10]: print(f"{O}{n[:20]:<20} | {get_s(m)}{RS}")

if __name__ == "__main__":
    os.system('')
    while True:
        u_c = psutil.disk_usage('C:'); mem = psutil.virtual_memory().percent
        print(f"\n{BD}[Диск C: {get_s(u_c.free)} своб.] [ОЗУ: {mem}%]{RS}")
        print(f"{R}1-Кеш{RS}\n{Y}2-Анализ{RS}\n{B}3-Specs{RS}\n{W}4-Корзина{RS}\n{O}5-ОЗУ{RS}\n{G}6-ЦП{RS}\n{R}7-ВЫХОД{RS}")
        ch = input(f"\n{BD}Выбор: {RS}")
        if ch == '1': clr()
        elif ch == '2': anz()
        elif ch == '3': spc()
        elif ch == '4': ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 1|2|4); print(f"{W}Очищено!{RS}")
        elif ch == '5': top_m()
        elif ch == '6': print(f"{G}ЦП: {psutil.cpu_percent(interval=1)}%{RS}")
        elif ch == '7': break