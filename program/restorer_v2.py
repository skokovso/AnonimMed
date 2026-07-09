#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
================================================================================
ВОССТАНОВИТЕЛЬ ОБЕЗЛИЧЕННЫХ ДОКУМЕНТОВ v2
================================================================================
Версия: 2.0
Дата: 21.06.2026

ОПИСАНИЕ:
---------
Восстанавливает исходный документ из обезличенного, используя файл _list.txt
с парами соответствий (оригинал → замена).

ПРИНЦИП РАБОТЫ:
---------------
1. Загружаем файл _list.txt (пары: оригинал → замена)
2. Загружаем обезличенный файл _anonim.txt (можно выбрать любой)
3. Строим обратные пары (замена → оригинал)
4. Применяем обратные замены к тексту
5. Сохраняем восстановленный файл

ИСПОЛЬЗОВАНИЕ:
--------------
python restorer_v2.py
================================================================================
"""

import re
import os
import sys
import chardet
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
from tkinter import font as tkfont
import threading
from datetime import datetime

# ============================================================================
# ПУТИ
# ============================================================================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "data")

# ============================================================================
# ФУНКЦИИ ДЛЯ РАБОТЫ С ФАЙЛАМИ
# ============================================================================

def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        return result['encoding']

def read_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        encoding = detect_encoding(file_path)
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            return f.read()

def write_file(file_path, content):
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

# ============================================================================
# ПАРСЕР _list.txt
# ============================================================================

def parse_list_file(file_path):
    """
    Парсит файл _list.txt и возвращает список пар (оригинал, замена)
    """
    pairs = []
    
    content = read_file(file_path)
    lines = content.split('\n')
    
    in_replacements = False
    skip_section = False
    
    for line in lines:
        line = line.strip()
        
        if not line:
            continue
        if line.startswith('#'):
            continue
        
        if line.startswith('['):
            if line == '[ЗАМЕНЫ]':
                in_replacements = True
                skip_section = False
            elif line == '[ИСКЛЮЧЕНИЯ]':
                skip_section = True
                in_replacements = False
            else:
                continue
        
        if skip_section:
            continue
        
        if in_replacements or not line.startswith('['):
            if '→' in line:
                parts = line.split('→')
                if len(parts) == 2:
                    original = parts[0].strip()
                    replacement = parts[1].strip()
                    if original and replacement:
                        pairs.append((original, replacement))
    
    return pairs

# ============================================================================
# КЛАСС ДЛЯ ВОССТАНОВЛЕНИЯ
# ============================================================================

class DocumentRestorer:
    def __init__(self, log_callback=None):
        self.log_callback = log_callback
        self.pairs = []
        self.reverse_pairs = []
    
    def log(self, message):
        if self.log_callback:
            self.log_callback(message)
        print(message)
    
    def load_pairs(self, pairs):
        """Загружает пары соответствий"""
        self.pairs = pairs
        self.log(f"📊 Загружено пар: {len(self.pairs)}")
        return self.pairs
    
    def build_reverse_pairs(self):
        """Строит обратные пары (замена → оригинал)"""
        self.reverse_pairs = []
        for original, replacement in self.pairs:
            self.reverse_pairs.append((replacement, original))
        
        # Сортируем по длине (сначала длинные) для корректной замены
        self.reverse_pairs.sort(key=lambda x: len(x[0]), reverse=True)
        
        self.log(f"🔄 Построено обратных пар: {len(self.reverse_pairs)}")
        return self.reverse_pairs
    
    def restore(self, text):
        """Восстанавливает текст, применяя обратные замены"""
        self.log("\n" + "=" * 60)
        self.log("🔄 НАЧАЛО ВОССТАНОВЛЕНИЯ")
        self.log("=" * 60)
        
        if not self.reverse_pairs:
            self.build_reverse_pairs()
        
        result = text
        replaced_count = 0
        
        for i, (old_text, new_text) in enumerate(self.reverse_pairs):
            if old_text in result:
                count = result.count(old_text)
                result = result.replace(old_text, new_text)
                replaced_count += count
                self.log(f"  {i+1}. {old_text[:30]} → {new_text[:30]} ({count} раз)")
            else:
                self.log(f"  {i+1}. {old_text[:30]} → (не найдено)")
        
        self.log(f"\n✅ Восстановление завершено! Всего замен: {replaced_count}")
        return result

# ============================================================================
# GUI ПРИЛОЖЕНИЕ
# ============================================================================

class RestorerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔄 Восстановитель обезличенных документов v2.0")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)
        
        self.list_file_path = None
        self.anonim_file_path = None
        self.original_content = ""
        self.restored_content = ""
        self.pairs = []
        
        style = ttk.Style()
        style.theme_use('clam')
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Верхняя панель ---
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_font = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        title_label = ttk.Label(top_frame, text="🔄 Восстановитель обезличенных документов v2.0", font=title_font)
        title_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Кнопки
        self.load_list_btn = ttk.Button(top_frame, text="📂 Загрузить _list.txt", command=self.load_list_file, width=18)
        self.load_list_btn.pack(side=tk.LEFT, padx=2)
        
        self.load_anonim_btn = ttk.Button(top_frame, text="📂 Загрузить _anonim.txt", command=self.load_anonim_file, state=tk.DISABLED, width=18)
        self.load_anonim_btn.pack(side=tk.LEFT, padx=2)
        
        self.restore_btn = ttk.Button(top_frame, text="🔄 Восстановить", command=self.restore_document, state=tk.DISABLED, width=18)
        self.restore_btn.pack(side=tk.LEFT, padx=2)
        
        self.save_btn = ttk.Button(top_frame, text="💾 Сохранить результат", command=self.save_result, state=tk.DISABLED, width=18)
        self.save_btn.pack(side=tk.LEFT, padx=2)
        
        # Прогресс
        self.progress = ttk.Progressbar(top_frame, mode='indeterminate', length=150)
        self.progress.pack(side=tk.RIGHT, padx=10)
        
        # --- Информация ---
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.file_info_label = ttk.Label(info_frame, text="📄 Файлы не загружены", font=("Segoe UI", 9), foreground="gray")
        self.file_info_label.pack(side=tk.LEFT)
        
        self.status_label = ttk.Label(info_frame, text="✅ Загрузите _list.txt", font=("Segoe UI", 9), foreground="green")
        self.status_label.pack(side=tk.RIGHT)
        
        # --- Информация о парах ---
        pairs_frame = ttk.LabelFrame(main_frame, text="📋 Пары соответствий (оригинал → замена)", padding="5")
        pairs_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.pairs_text = scrolledtext.ScrolledText(
            pairs_frame, height=5, wrap=tk.WORD, font=("Consolas", 9), bg="#f5f5f5"
        )
        self.pairs_text.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
        self.pairs_text.insert(tk.END, "Загрузите файл _list.txt для отображения пар соответствий")
        self.pairs_text.config(state=tk.DISABLED)
        
        # --- Текстовые поля (2 колонки) ---
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        # Левая колонка: обезличенный текст
        left_frame = ttk.Frame(text_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 2))
        
        ttk.Label(left_frame, text="📋 Обезличенный текст (исходник для восстановления):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        self.anonim_text = scrolledtext.ScrolledText(
            left_frame, height=20, wrap=tk.WORD, font=("Consolas", 9), bg="#f5f5f5"
        )
        self.anonim_text.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
        
        # Правая колонка: восстановленный текст
        right_frame = ttk.Frame(text_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(2, 0))
        
        ttk.Label(right_frame, text="✅ Восстановленный текст (оригинал):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        self.restored_text = scrolledtext.ScrolledText(
            right_frame, height=20, wrap=tk.WORD, font=("Consolas", 9), bg="#f0f7f0"
        )
        self.restored_text.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
    
    def _set_pairs_text(self, pairs):
        """Отображает пары в текстовом поле"""
        self.pairs_text.config(state=tk.NORMAL)
        self.pairs_text.delete(1.0, tk.END)
        
        if not pairs:
            self.pairs_text.insert(tk.END, "Нет пар соответствий")
            self.pairs_text.config(state=tk.DISABLED)
            return
        
        text = f"Всего пар: {len(pairs)}\n\n"
        for i, (orig, repl) in enumerate(pairs[:20]):
            # Обрезаем длинные строки
            orig_short = orig[:60] + "..." if len(orig) > 60 else orig
            repl_short = repl[:60] + "..." if len(repl) > 60 else repl
            text += f"{i+1}. {orig_short} → {repl_short}\n"
        
        if len(pairs) > 20:
            text += f"\n... и ещё {len(pairs) - 20} пар"
        
        self.pairs_text.insert(tk.END, text)
        self.pairs_text.config(state=tk.DISABLED)
    
    def load_list_file(self):
        """Загружает файл _list.txt"""
        file_path = filedialog.askopenfilename(
            title="Выберите файл _list.txt",
            initialdir=DATA_DIR,
            filetypes=[("Файлы соответствий", "*_list.txt"), ("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if not file_path:
            return
        
        self.list_file_path = file_path
        self.pairs = parse_list_file(file_path)
        
        if not self.pairs:
            messagebox.showerror("Ошибка", "Не удалось найти пары соответствий в файле!\n\n"
                                        "Убедитесь, что файл имеет формат:\n"
                                        "оригинал → замена")
            return
        
        # Отображаем пары
        self._set_pairs_text(self.pairs)
        
        # Активируем кнопку загрузки обезличенного файла
        self.load_anonim_btn.config(state=tk.NORMAL)
        
        self.file_info_label.config(
            text=f"📄 Загружен _list: {os.path.basename(file_path)} (пар: {len(self.pairs)})",
            foreground="black"
        )
        
        self.status_label.config(
            text="📂 Теперь загрузите _anonim.txt",
            foreground="blue"
        )
        
        # Пытаемся автоматически найти соответствующий _anonim файл
        base_name = os.path.basename(file_path).replace('_list.txt', '')
        anonim_name = f"{base_name}_anonim.txt"
        anonim_path = os.path.join(os.path.dirname(file_path), anonim_name)
        
        if os.path.exists(anonim_path):
            result = messagebox.askyesno(
                "Автоматическая загрузка",
                f"Найден файл: {anonim_name}\n\nЗагрузить его автоматически?"
            )
            if result:
                self.anonim_file_path = anonim_path
                self._load_anonim_file(anonim_path)
    
    def load_anonim_file(self):
        """Загружает обезличенный файл (ручной выбор)"""
        file_path = filedialog.askopenfilename(
            title="Выберите обезличенный файл (*_anonim.txt)",
            initialdir=DATA_DIR,
            filetypes=[("Обезличенные файлы", "*_anonim.txt"), ("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if file_path:
            self.anonim_file_path = file_path
            self._load_anonim_file(file_path)
    
    def _load_anonim_file(self, file_path):
        """Загружает обезличенный файл"""
        try:
            content = read_file(file_path)
            self.original_content = content
            self.anonim_text.delete(1.0, tk.END)
            self.anonim_text.insert(1.0, content)
            
            self.restore_btn.config(state=tk.NORMAL)
            self.load_anonim_btn.config(text="✅ _anonim загружен")
            self.status_label.config(
                text=f"✅ Загружен обезличенный файл: {os.path.basename(file_path)}",
                foreground="green"
            )
            self.file_info_label.config(
                text=f"📄 _list: {os.path.basename(self.list_file_path)} | _anonim: {os.path.basename(file_path)}",
                foreground="black"
            )
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{e}")
    
    def restore_document(self):
        """Запускает восстановление"""
        if not self.pairs:
            messagebox.showwarning("Предупреждение", "Сначала загрузите _list.txt!")
            return
        
        if not self.original_content:
            messagebox.showwarning("Предупреждение", "Сначала загрузите обезличенный файл!")
            return
        
        self.restore_btn.config(state=tk.DISABLED)
        self.load_list_btn.config(state=tk.DISABLED)
        self.load_anonim_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.status_label.config(text="⏳ Восстановление...", foreground="orange")
        self.progress.start()
        
        thread = threading.Thread(target=self._restore_thread, daemon=True)
        thread.start()
    
    def _restore_thread(self):
        try:
            restorer = DocumentRestorer(log_callback=self._log_status)
            restorer.load_pairs(self.pairs)
            restorer.build_reverse_pairs()
            
            result = restorer.restore(self.original_content)
            self.restored_content = result
            
            self.root.after(0, self._update_restored_text, result)
            self.root.after(0, lambda: self.save_btn.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.progress.stop())
            self.root.after(0, lambda: self.status_label.config(
                text="✅ Восстановление завершено! Нажмите 'Сохранить результат'",
                foreground="green"
            ))
            
        except Exception as e:
            self.root.after(0, self._show_error, str(e))
    
    def _log_status(self, message):
        print(message)
        self.root.after(0, lambda: self.status_label.config(
            text=message[:150] + "..." if len(message) > 150 else message,
            foreground="orange"
        ))
    
    def _update_restored_text(self, content):
        self.restored_text.delete(1.0, tk.END)
        self.restored_text.insert(1.0, content)
        
        self.restore_btn.config(state=tk.NORMAL)
        self.load_list_btn.config(state=tk.NORMAL)
        self.load_anonim_btn.config(state=tk.NORMAL)
    
    def save_result(self):
        """Сохраняет восстановленный файл"""
        if not self.restored_content:
            messagebox.showwarning("Предупреждение", "Нет данных для сохранения! Сначала выполните восстановление.")
            return
        
        if self.anonim_file_path:
            base_name = os.path.basename(self.anonim_file_path).replace('_anonim.txt', '')
            default_name = f"{base_name}_restored.txt"
        elif self.list_file_path:
            base_name = os.path.basename(self.list_file_path).replace('_list.txt', '')
            default_name = f"{base_name}_restored.txt"
        else:
            default_name = "restored_document.txt"
        
        file_path = filedialog.asksaveasfilename(
            title="Сохранить восстановленный файл",
            initialdir=DATA_DIR,
            initialfile=default_name,
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if file_path:
            try:
                write_file(file_path, self.restored_content)
                self.status_label.config(
                    text=f"✅ Сохранен: {os.path.basename(file_path)}",
                    foreground="green"
                )
                messagebox.showinfo("Успех", f"Файл сохранен:\n{file_path}")
            except Exception as e:
                self.status_label.config(text=f"❌ Ошибка: {e}", foreground="red")
                messagebox.showerror("Ошибка", str(e))
    
    def _show_error(self, error_msg):
        self.restore_btn.config(state=tk.NORMAL)
        self.load_list_btn.config(state=tk.NORMAL)
        self.load_anonim_btn.config(state=tk.NORMAL)
        self.progress.stop()
        self.status_label.config(text=f"❌ {error_msg}", foreground="red")
        messagebox.showerror("Ошибка", error_msg)

# ============================================================================
# ЗАПУСК
# ============================================================================

def main():
    root = tk.Tk()
    try:
        root.tk.call('tk', 'scaling', 1.2)
    except:
        pass
    
    app = RestorerApp(root)
    
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()