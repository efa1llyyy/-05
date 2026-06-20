import json
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, simpledialog

FILE = Path("medical_portal_data.json")
BG, FG, PANEL, BTN, ACCENT = "#121212", "#f2f2f2", "#1e1e1e", "#2b2b2b", "#2d89ef"


def nid(items):
    return max([i["id"] for i in items], default=0) + 1


def find(items, id_):
    return next((i for i in items if i["id"] == id_), None)


def load():
    if FILE.exists():
        with open(FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}
    for k in ("users", "doctors", "articles", "appointments"):
        data.setdefault(k, [])
    if not any(u["role"] == "admin" for u in data["users"]):
        data["users"].append({"id": nid(data["users"]), "login": "admin", "password": "admin", "role": "admin"})
    return data


def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Медицинский информационный портал")
        self.root.geometry("850x520")
        self.data = load()
        self.user = None
        self.appointment_ids = []
        save(self.data)
        self.login()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.configure(bg=BG)

    def title(self, text):
        tk.Label(self.root, text=text, bg=BG, fg=FG, font=("Arial", 20, "bold")).pack(pady=18)

    def btn(self, text, cmd, color=BTN):
        tk.Button(self.root, text=text, command=cmd, width=34, height=2, bg=color, fg=FG, relief="flat",
                  activebackground=ACCENT).pack(pady=5)

    def inp(self, text, show=None):
        tk.Label(self.root, text=text, bg=BG, fg=FG).pack()
        e = tk.Entry(self.root, width=32, bg=PANEL, fg=FG, insertbackground=FG, show=show, relief="flat")
        e.pack(pady=6, ipady=6)
        return e

    def admin(self):
        return self.user and self.user["role"] == "admin"

    def login(self):
        self.clear()
        self.user = None
        self.title("Медицинский информационный портал")
        login = self.inp("Логин")
        password = self.inp("Пароль", "*")

        def enter():
            for u in self.data["users"]:
                if u["login"] == login.get() and u["password"] == password.get():
                    self.user = u
                    self.menu()
                    return
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

        self.btn("Войти", enter, ACCENT)
        self.btn("Регистрация", self.register)

    def register(self):
        self.clear()
        self.title("Регистрация")
        login = self.inp("Логин")
        password = self.inp("Пароль", "*")

        def add_user():
            l, p = login.get().strip(), password.get().strip()
            if not l or not p:
                messagebox.showwarning("Ошибка", "Заполните все поля")
                return
            if any(u["login"] == l for u in self.data["users"]):
                messagebox.showwarning("Ошибка", "Такой пользователь уже есть")
                return
            self.data["users"].append({"id": nid(self.data["users"]), "login": l, "password": p, "role": "user"})
            save(self.data)
            messagebox.showinfo("Готово", "Регистрация успешна")
            self.login()

        self.btn("Зарегистрироваться", add_user, ACCENT)
        self.btn("Назад", self.login)

    def menu(self):
        self.clear()
        self.title("Панель администратора" if self.admin() else "Панель пользователя")
        tk.Label(self.root, text=f"Пользователь: {self.user['login']} | Роль: {self.user['role']}", bg=BG, fg=FG).pack(
            pady=5)
        self.btn("Врачи", self.doctors)
        self.btn("Медицинские статьи", self.articles)
        self.btn("Записаться к врачу", self.create_appointment, ACCENT)
        self.btn("Мои записи" if not self.admin() else "Все записи", self.appointments)
        if self.admin():
            self.btn("Пользователи", self.users)
        self.btn("Выйти", self.login)

    def screen(self, title, rows, actions=()):
        self.clear()
        self.title(title)
        box = tk.Listbox(self.root, width=115, height=15, bg=PANEL, fg=FG, selectbackground=ACCENT, relief="flat")
        box.pack(pady=10)
        for r in rows or ["Нет данных"]:
            box.insert(tk.END, r)
        for text, cmd in actions:
            self.btn(text, lambda c=cmd: c(box), ACCENT)
        self.btn("Назад", self.menu)

    def doctors(self):
        rows = [f'ID {d["id"]} | {d["name"]} | {d["speciality"]} | кабинет {d["room"]} | {d["schedule"]}' for d in
                self.data["doctors"]]
        actions = [("Добавить врача", lambda b: self.add_doctor())] if self.admin() else []
        self.screen("Список врачей", rows, actions)

    def add_doctor(self):
        name = simpledialog.askstring("Врач", "ФИО врача:")
        if not name:
            return
        speciality = simpledialog.askstring("Врач", "Специальность:") or ""
        room = simpledialog.askstring("Врач", "Кабинет:") or ""
        schedule = simpledialog.askstring("Врач", "График работы:") or ""
        self.data["doctors"].append(
            {"id": nid(self.data["doctors"]), "name": name, "speciality": speciality, "room": room,
             "schedule": schedule})
        save(self.data)
        self.doctors()

    def articles(self):
        rows = [f'ID {a["id"]} | {a["title"]} | {a["text"][:70]}...' for a in self.data["articles"]]
        actions = []
        if self.admin():
            actions.append(("Добавить статью", lambda b: self.add_article()))
        actions.append(("Открыть статью", self.open_article))
        self.screen("Медицинские статьи", rows, actions)

    def add_article(self):
        title = simpledialog.askstring("Статья", "Название статьи:")
        if not title:
            return
        text = simpledialog.askstring("Статья", "Текст статьи:") or ""
        self.data["articles"].append({"id": nid(self.data["articles"]), "title": title, "text": text})
        save(self.data)
        self.articles()

    def open_article(self, box):
        if not box.curselection():
            messagebox.showwarning("Ошибка", "Выберите статью")
            return
        article = self.data["articles"][box.curselection()[0]]
        messagebox.showinfo(article["title"], article["text"])

    def create_appointment(self):
        if not self.data["doctors"]:
            messagebox.showwarning("Ошибка", "Сначала администратор должен добавить врача")
            return
        doctors = "\n".join(f'{d["id"]} - {d["name"]} ({d["speciality"]})' for d in self.data["doctors"])
        doctor_id = simpledialog.askinteger("Запись", "Введите ID врача:\n\n" + doctors)
        doctor = find(self.data["doctors"], doctor_id)
        if not doctor:
            messagebox.showwarning("Ошибка", "Врач не найден")
            return
        date = simpledialog.askstring("Запись", "Дата приема, например 25.06.2026:")
        time = simpledialog.askstring("Запись", "Время приема, например 14:30:")
        reason = simpledialog.askstring("Запись", "Причина обращения:")
        if not date or not time or not reason:
            messagebox.showwarning("Ошибка", "Заполните все данные")
            return
        self.data["appointments"].append({
            "id": nid(self.data["appointments"]),
            "doctor": doctor_id,
            "patient": self.user["login"],
            "date": date,
            "time": time,
            "reason": reason,
            "status": "Ожидает подтверждения",
            "created": datetime.now().strftime("%d.%m.%Y %H:%M")
        })
        save(self.data)
        messagebox.showinfo("Готово", "Запись к врачу создана")

    def appointments(self):
        rows = []
        self.appointment_ids = []
        for a in self.data["appointments"]:
            if not self.admin() and a["patient"] != self.user["login"]:
                continue
            doctor = find(self.data["doctors"], a["doctor"])
            doctor_name = doctor["name"] if doctor else "Врач не найден"
            rows.append(
                f'ID {a["id"]} | {a["date"]} {a["time"]} | {doctor_name} | пациент: {a["patient"]} | {a["status"]}')
            self.appointment_ids.append(a["id"])
        actions = [("Подтвердить запись", self.confirm_appointment)] if self.admin() else []
        self.screen("Записи к врачу", rows, actions)

    def confirm_appointment(self, box):
        if not box.curselection() or box.curselection()[0] >= len(self.appointment_ids):
            messagebox.showwarning("Ошибка", "Выберите запись")
            return
        appointment = find(self.data["appointments"], self.appointment_ids[box.curselection()[0]])
        appointment["status"] = "Подтверждена"
        save(self.data)
        messagebox.showinfo("Готово", "Запись подтверждена")
        self.appointments()

    def users(self):
        rows = [f'ID {u["id"]} | логин: {u["login"]} | роль: {u["role"]}' for u in self.data["users"]]
        self.screen("Пользователи", rows)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
