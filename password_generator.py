import tkinter as tk
from tkinter import messagebox, ttk
import random
import json
import os

# Константы
HISTORY_FILE = "password_history.json"
MIN_LENGTH = 4
MAX_LENGTH = 64

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор Паролей GosPrompt")
        self.root.geometry("450x550")
        self.root.resizable(False, False)

        self.history = self.load_history()

        # --- Интерфейс ---
        
        # Заголовок
        title_label = tk.Label(root, text="Генератор Случайных Паролей", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)

        # Настройки длины
        length_frame = tk.Frame(root)
        length_frame.pack(pady=10)
        
        tk.Label(length_frame, text="Длина пароля:").pack(side=tk.LEFT, padx=5)
        self.length_var = tk.IntVar(value=12)
        self.length_scale = ttk.Scale(length_frame, from_=MIN_LENGTH, to=MAX_LENGTH, orient=tk.HORIZONTAL, variable=self.length_var)
        self.length_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.length_label = tk.Label(length_frame, text="12", width=3)
        self.length_label.pack(side=tk.LEFT, padx=5)
        
        self.length_scale.config(command=self.update_length_label)

        # Чекбоксы
        options_frame = tk.Frame(root)
        options_frame.pack(pady=10)

        self.use_digits = tk.BooleanVar(value=True)
        self.use_letters = tk.BooleanVar(value=True)
        self.use_special = tk.BooleanVar(value=True)

        tk.Checkbutton(options_frame, text="Цифры (0-9)", variable=self.use_digits).pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(options_frame, text="Буквы (A-Z, a-z)", variable=self.use_letters).pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(options_frame, text="Спецсимволы (!@#)", variable=self.use_special).pack(side=tk.LEFT, padx=10)

        # Кнопка генерации
        self.gen_btn = tk.Button(root, text="Сгенерировать Пароль", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), command=self.generate_password)
        self.gen_btn.pack(pady=15)

        # Поле вывода
        self.result_var = tk.StringVar()
        self.result_entry = tk.Entry(root, textvariable=self.result_var, font=("Courier", 14), state="readonly", justify="center")
        self.result_entry.pack(pady=10, padx=20, fill=tk.X)

        # Копировать в буфер
        copy_btn = tk.Button(root, text="Копировать", command=self.copy_to_clipboard)
        copy_btn.pack(pady=5)

        # История
        history_label = tk.Label(root, text="История последних 10 паролей:", font=("Arial", 10, "bold"))
        history_label.pack(pady=10)

        # Таблица истории (Treeview)
        columns = ("No.", "Password")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=6)
        self.tree.heading("No.", text="#")
        self.tree.heading("Password", text="Пароль")
        self.tree.column("No.", width=50, anchor="center")
        self.tree.column("Password", width=300)
        
        # Скроллбар для истории
        scrollbar = ttk.Scrollbar(root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Загрузка начальных данных
        self.update_history_view()

    def update_length_label(self, value=None):
        val = int(self.length_scale.get())
        self.length_label.config(text=str(val))

    def generate_password(self):
        length = self.length_var.get()
        digits = "0123456789" if self.use_digits.get() else ""
        letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" if self.use_letters.get() else ""
        special = "!@#$%^&*()_+-=[]{}|;:,.<>?" if self.use_special.get() else ""

        all_chars = digits + letters + special

        if not all_chars:
            messagebox.showwarning("Ошибка", "Выберите хотя бы один тип символов!")
            return

        if length < MIN_LENGTH or length > MAX_LENGTH:
            messagebox.showwarning("Ошибка", f"Длина должна быть от {MIN_LENGTH} до {MAX_LENGTH}.")
            return

        # Генерация
        password = "".join(random.choice(all_chars) for _ in range(length))

        # Отображение
        self.result_var.set(password)

        # Сохранение в историю
        self.history.insert(0, password)
        if len(self.history) > 10:
            self.history.pop()
        
        self.save_history()
        self.update_history_view()

    def update_history_view(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, pwd in enumerate(self.history, 1):
            self.tree.insert("", tk.END, values=(i, pwd))

    def copy_to_clipboard(self):
        password = self.result_var.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена!")
        else:
            messagebox.showwarning("Внимание", "Сначала сгенерируйте пароль.")

    def save_history(self):
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {e}")

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data[:10] # Загружаем только последние 10
            except (json.JSONDecodeError, IOError):
                return []
        return []

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
