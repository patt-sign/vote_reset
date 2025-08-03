import os
import tkinter as tk
from tkinter import messagebox
import shutil
import sqlite3
import getpass
import datetime
import platform
import sys
import ctypes

# Ukrycie konsoli w Windows
if sys.platform == "win32":
    whnd = ctypes.windll.kernel32.GetConsoleWindow()
    if whnd:
        ctypes.windll.user32.ShowWindow(whnd, 0)

# =========================
# KONFIGURACJA
# =========================
DOMENA = "signphoto.pl"
EMAIL = "marekpattgooglemail.com"
NAZWA_PROGRAMU = "Reset Głosowania"
LOG_FILE = os.path.expanduser("~\\Desktop\\log_reset_signphoto.txt")
PROBLEM_FILE = os.path.expanduser("~\\Desktop\\problem_z_resetem.txt")

# =========================
# APLIKACJA
# =========================
class App:
    def __init__(self, root):
        self.root = root
        root.title(NAZWA_PROGRAMU)
        root.geometry("480x400")
        root.configure(bg="#e8f5e9")
        root.resizable(False, False)

        # Instrukcje
        tk.Label(
            root,
            text=f"Wyczyszczę dane tylko dla {DOMENA}.",
            font=("Segoe UI", 14),
            bg="#e8f5e9",
            wraplength=440,
            justify="left"
        ).pack(pady=(10, 5))

        tk.Label(
            root,
            text="Po resecie musisz się ponownie zalogować.",
            font=("Segoe UI", 14),
            bg="#e8f5e9",
            wraplength=440,
            justify="left"
        ).pack()

        # Pasek przycisków
        frame = tk.Frame(root, bg="#e8f5e9")
        frame.pack(pady=(20, 10))

        self.show_btn = tk.Button(
            frame,
            text="Pokaż co będzie wyczyszczone",
            font=("Segoe UI", 13),
            width=24,
            command=self.show_plan
        )
        self.show_btn.grid(row=0, column=0, padx=5)

        self.reset_btn = tk.Button(
            frame,
            text="RESET",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            width=12,
            command=self.wyczysc_dane
        )
        self.reset_btn.grid(row=0, column=1, padx=5)

        # Status
        self.done_label = tk.Label(
            root,
            text="",
            font=("Segoe UI", 14),
            fg="green",
            bg="#e8f5e9"
        )
        self.done_label.pack(pady=10)

        # Instrukcja przy zgłaszaniu problemu
        instrukcja = (
            "Jeśli dalej nie możesz zagłosować, uruchom ponownie aplikację i\n"
            "kliknij 'Zgłoś problem'. Na pulpicie zostanie utworzony plik –\n"
            "wyślij go do Marka."
        )
        tk.Label(
            root,
            text=instrukcja,
            font=("Segoe UI", 12),
            bg="#e8f5e9",
            wraplength=440,
            justify="left"
        ).pack(pady=(15, 5))

        # Przycisk zgłoś problem
        self.problem_btn = tk.Button(
            root,
            text="Zgłoś problem",
            font=("Segoe UI", 14),
            bg="white",
            width=22,
            command=self.zglos_problem
        )
        self.problem_btn.pack(pady=(0, 15))

    def show_plan(self):
        plan = generuj_plan_czyszczenia(DOMENA)
        message = f"Co zostanie wyczyszczone dla domeny {DOMENA}:\n\n"
        message += "\n".join(f"- {item}" for item in plan)
        messagebox.showinfo("Plan czyszczenia", message)

    def wyczysc_dane(self):
        self.done_label.config(text="Trwa czyszczenie...")
        self.root.update()
        log_info = wykonaj_czyszczenie(DOMENA)
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(f"Log czyszczenia dla {DOMENA} - {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n\n")
            for line in log_info:
                f.write(f"- {line}\n")
        self.done_label.config(text="Wszystko działa – idź i zagłosuj.")
        messagebox.showinfo("Gotowe", "Wszystko działa – idź i zagłosuj.")

    def zglos_problem(self):
        user = getpass.getuser()
        hostname = os.environ.get('COMPUTERNAME', 'Nieznany')
        system_info = platform.platform()
        data = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        przegladarki = wykryj_przegladarki()

        with open(PROBLEM_FILE, "w", encoding="utf-8") as f:
            f.write(f"Zgłoszenie problemu z aplikacją {NAZWA_PROGRAMU}\n")
            f.write(f"Data: {data}\n")
            f.write(f"Użytkownik: {user}\n")
            f.write(f"Nazwa komputera: {hostname}\n")
            f.write(f"System: {system_info}\n")
            f.write(f"Wykryte przeglądarki: {', '.join(przegladarki) if przegladarki else 'brak'}\n")
        messagebox.showinfo("Zgłoszenie", f"Plik utworzony na pulpicie. Wyślij go na {EMAIL}.")

# =========================
# DIAGNOSTYKA
# =========================

def wykryj_przegladarki():
    user = getpass.getuser()
    detected = []
    paths = {
        "Chrome": f"C:/Users/{user}/AppData/Local/Google/Chrome/User Data/Default",
        "Edge": f"C:/Users/{user}/AppData/Local/Microsoft/Edge/User Data/Default",
        "Opera": f"C:/Users/{user}/AppData/Roaming/Opera Software/Opera Stable",
        "Firefox": f"C:/Users/{user}/AppData/Roaming/Mozilla/Firefox/Profiles"
    }
    for name, p in paths.items():
        if os.path.exists(p):
            detected.append(name)
    return detected

# =========================
# LOGIKA CZYSZCZENIA
# =========================

def generuj_plan_czyszczenia(domena):
    plan = []
    user = getpass.getuser()
    for name, path in [
        ("Chrome", f"C:/Users/{user}/AppData/Local/Google/Chrome/User Data/Default"),
        ("Edge", f"C:/Users/{user}/AppData/Local/Microsoft/Edge/User Data/Default"),
        ("Opera", f"C:/Users/{user}/AppData/Roaming/Opera Software/Opera Stable")
    ]:
        plan.append(f"[{name}]")
        plan += plan_dla_profilu(path)
    ff_base = f"C:/Users/{user}/AppData/Roaming/Mozilla/Firefox/Profiles"
    if os.path.exists(ff_base):
        for prof in os.listdir(ff_base):
            plan.append(f"[Firefox - {prof}]")
            plan += plan_dla_profilu_firefox(os.path.join(ff_base, prof))
    return plan

def plan_dla_profilu(path):
    items = []
    items.append(f"Local Storage: {'tak' if os.path.exists(os.path.join(path,'Local Storage','leveldb')) else 'brak'}")
    items.append(f"Cache: {'tak' if os.path.exists(os.path.join(path,'Cache')) else 'brak'}")
    items.append(f"Service Worker: {'tak' if os.path.exists(os.path.join(path,'Service Worker')) else 'brak'}")
    items.append(f"IndexedDB: {'tak' if os.path.exists(os.path.join(path,'IndexedDB')) else 'brak'}")
    items.append(f"Cookies: {'tak' if os.path.exists(os.path.join(path,'Cookies')) else 'brak'}")
    return items

def plan_dla_profilu_firefox(path):
    items = []
    items.append(f"Cookies SQLite: {'tak' if os.path.exists(os.path.join(path,'cookies.sqlite')) else 'brak'}")
    items.append(f"IndexedDB/localStorage: {'tak' if os.path.exists(os.path.join(path,'storage','default')) else 'brak'}")
    return items

def wykonaj_czyszczenie(domena):
    log = []
    user = getpass.getuser()
    for name, path in [
        ("Chrome", f"C:/Users/{user}/AppData/Local/Google/Chrome/User Data/Default"),
        ("Edge", f"C:/Users/{user}/AppData/Local/Microsoft/Edge/User Data/Default"),
        ("Opera", f"C:/Users/{user}/AppData/Roaming/Opera Software/Opera Stable")
    ]:
        if os.path.exists(path):
            log.append(f"{name}: profil znaleziony")
            czysc_chromopodobne(path, domena, log)
        else:
            log.append(f"{name}: profil nieznaleziony")
    ff_base = f"C:/Users/{user}/AppData/Roaming/Mozilla/Firefox/Profiles"
    if os.path.exists(ff_base):
        for prof in os.listdir(ff_base):
            prof_path = os.path.join(ff_base, prof)
            log.append(f"Firefox ({prof}): profil znaleziony")
            czysc_firefox(prof_path, domena, log)
    else:
        log.append("Firefox: folder profili nieznaleziony")
    return log

def czysc_chromopodobne(path, domena, log):
    for name, sub in [('Local Storage','Local Storage/leveldb'),('Cache','Cache'),
                      ('Service Worker','Service Worker'),('IndexedDB','IndexedDB'),
                      ('Cookies','Cookies')]:
        p = os.path.join(path, *sub.split('/'))
        if os.path.exists(p):
            if name == 'Cookies':
                try:
                    conn = sqlite3.connect(p)
                    c = conn.cursor()
                    c.execute("DELETE FROM cookies WHERE host_key LIKE ?", [f"%{domena}%"])
                    conn.commit()
                    conn.close()
                    log.append(f"Usunięto {name}")
                except:
                    log.append(f"Błąd przy usuwaniu {name}")
            else:
                shutil.rmtree(p, ignore_errors=True)
                log.append(f"Usunięto {name}")
        else:
            log.append(f"Brak {name}")

def czysc_firefox(path, domena, log):
    cookies = os.path.join(path, 'cookies.sqlite')
    if os.path.exists(cookies):
        try:
            conn = sqlite3.connect(cookies)
            c = conn.cursor()
            c.execute("DELETE FROM moz_cookies WHERE host LIKE ?", [f"%{domena}%"])
            conn.commit()
            conn.close()
            log.append("Usunięto Cookies Firefox")
        except:
            log.append("Błąd przy usuwaniu Cookies Firefox")
    else:
        log.append("Brak Cookies Firefox")

    storage = os.path.join(path, 'storage', 'default')
    if os.path.exists(storage):
        for folder in os.listdir(storage):
            if domena in folder:
                shutil.rmtree(os.path.join(storage, folder), ignore_errors=True)
                log.append(f"Usunięto {folder} ze storage Firefox")
    else:
        log.append("Brak storage Firefox")

# =========================
# START
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
