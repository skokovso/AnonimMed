#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
================================================================================
АНОНИМИЗАТОР ПРОТОКОЛОВ ВРАЧЕБНОЙ КОМИССИИ (ВК) v18.4
================================================================================
Версия: 18.4
Дата: 20.06.2026

ИСПРАВЛЕНИЯ В v18.4:
--------------------
1. Добавлена поддержка географических терминов в верхнем регистре
2. Добавлена замена ГОБУЗ МОКМЦ → ГОБУЗ НОКМЦ
3. Улучшена обработка заглавных вариантов

ИСПОЛЬЗОВАНИЕ:
--------------
python anonymizer_v18_4.py
================================================================================
"""

import re
import random
import os
import sys
import time
import chardet
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
from tkinter import font as tkfont
import threading
from datetime import datetime, timedelta

# ============================================================================
# ПУТИ
# ============================================================================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "data")
EXCEPTIONS_FILE = os.path.join(SCRIPT_DIR, "exceptions.txt")

def create_dirs():
    for dir_path in [DATA_DIR]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"📁 Создана папка: {dir_path}")

create_dirs()

# ============================================================================
# ЗАГРУЗКА ИСКЛЮЧЕНИЙ
# ============================================================================

def load_exceptions():
    exceptions = set()
    if os.path.exists(EXCEPTIONS_FILE):
        try:
            with open(EXCEPTIONS_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip().lower()
                    if word:
                        exceptions.add(word)
            print(f"📂 Загружено исключений: {len(exceptions)}")
        except Exception as e:
            print(f"⚠️ Ошибка загрузки исключений: {e}")
    else:
        try:
            with open(EXCEPTIONS_FILE, 'w', encoding='utf-8') as f:
                pass
            print(f"📝 Создан пустой файл исключений")
        except Exception as e:
            print(f"⚠️ Не удалось создать файл исключений: {e}")
    return exceptions

def save_exceptions(exceptions):
    try:
        with open(EXCEPTIONS_FILE, 'w', encoding='utf-8') as f:
            for word in sorted(exceptions):
                f.write(f"{word}\n")
        return True
    except Exception as e:
        print(f"❌ Ошибка сохранения исключений: {e}")
        return False

# ============================================================================
# ГЕОГРАФИЧЕСКИЕ ТЕРМИНЫ
# ============================================================================

GEO_TERMS = [
    'Мурманский', 'Мурманская', 'Мурманское', 'Мурманском',
    'Мурманского', 'Мурманской', 'Мурманскую',
    'МУРМАНСКИЙ', 'МУРМАНСКАЯ', 'МУРМАНСКОЕ', 'МУРМАНСКОМ',
    'МУРМАНСКОГО', 'МУРМАНСКОЙ', 'МУРМАНСКУЮ',
    'областной', 'областная', 'областное', 'областного', 'областной',
    'клинический', 'клиническая', 'клиническое',
    'многопрофильный', 'многопрофильная', 'многопрофильное',
    'стационар', 'отделение', 'центр', 'больница',
    'поликлиника', 'диспансер', 'санаторий',
    'ГОБУЗ', 'МОКМЦ', 'НОКМЦ',
]

def is_geo_term(text):
    for term in GEO_TERMS:
        if term.lower() in text.lower():
            return True
    return False

# ============================================================================
# КОНФИГУРАЦИЯ
# ============================================================================

PATIENT_KEYWORDS = [
    'пациент', 'пациентка', 'пациенту', 'пациентке',
    'больной', 'больная', 'больного', 'больную',
    'гражданин', 'гражданка', 'гражданину', 'гражданке',
    'застрахованная', 'застрахованный', 'застрахованной',
]

DOCTOR_KEYWORDS = [
    'главный врач', 'заместитель главного врача', 'зам. главного врача',
    'директор', 'руководитель', 'начальник',
    'заведующий', 'зав. отделением', 'заведующий отделением',
    'заведующий стационаром', 'председатель', 'заместитель председателя',
    'секретарь', 'член комиссии', 'приглашенный',
    'исполняющий обязанности', 'и.о.', 'врио',
    'терапевт', 'хирург', 'травматолог', 'ортопед',
    'анестезиолог', 'реаниматолог', 'кардиолог', 'невролог',
    'гинеколог', 'уролог', 'офтальмолог', 'отоларинголог',
    'педиатр', 'инфекционист', 'эндокринолог', 'гастроэнтеролог',
    'онколог', 'рентгенолог', 'радиолог', 'стоматолог',
    'физиотерапевт', 'фельдшер', 'медсестра', 'лаборант',
    'врач-методист', 'врач-травматолог', 'врач-ортопед',
    'лечащий врач', 'дежурный врач', 'операционная м/с'
]

GEO_DICT = {
    # Обычный регистр
    "Мурманская область": "Новосибирская область",
    "Мурманской области": "Новосибирской области",
    "Мурманскую область": "Новосибирскую область",
    "Мурманск": "Новосибирск",
    "Мурманске": "Новосибирске",
    "Мурманска": "Новосибирска",
    "Мурманску": "Новосибирску",
    "Мурманском": "Новосибирском",
    "Мурманский": "Новосибирский",
    "Мурманского": "Новосибирского",
    "Мурманскому": "Новосибирскому",
    "Мурманскую": "Новосибирскую",
    "Мурманской": "Новосибирской",
    
    # ЗАГЛАВНЫЙ РЕГИСТР
    "МУРМАНСКАЯ ОБЛАСТЬ": "НОВОСИБИРСКАЯ ОБЛАСТЬ",
    "МУРМАНСКОЙ ОБЛАСТИ": "НОВОСИБИРСКОЙ ОБЛАСТИ",
    "МУРМАНСКУЮ ОБЛАСТЬ": "НОВОСИБИРСКУЮ ОБЛАСТЬ",
    "МУРМАНСК": "НОВОСИБИРСК",
    "МУРМАНСКИЙ": "НОВОСИБИРСКИЙ",
    "МУРМАНСКОГО": "НОВОСИБИРСКОГО",
    "МУРМАНСКОМ": "НОВОСИБИРСКОМ",
    "МУРМАНСКУЮ": "НОВОСИБИРСКУЮ",
    "МУРМАНСКОЙ": "НОВОСИБИРСКОЙ",
    
    # Город Полярный
    "Полярный": "Бердск",
    "Полярном": "Бердске",
    "Полярного": "Бердска",
    "Полярному": "Бердску",
    
    # Улицы
    "Володарского": "Ленина",
    "Видяева": "Морская",
    "Беринга": "Портовая",
    "Ломоносова": "Ленина",
    
    # Индексы
    "183038": "630000",
    "184650": "633000",
    
    # Организации
    "ГОБУЗ МОКМЦ": "ГОБУЗ НОКМЦ",
    "ГОБУЗ МОКМЦ,": "ГОБУЗ НОКМЦ,",
    "(ГОБУЗ МОКМЦ)": "(ГОБУЗ НОКМЦ)",
}

SURNAMES_MALE = [
    "Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов", "Попов",
    "Соколов", "Лебедев", "Козлов", "Новиков", "Морозов", "Волков",
    "Алексеев", "Андреев", "Артемьев", "Баранов", "Белов", "Борисов",
    "Васильев", "Виноградов", "Гаврилов", "Григорьев", "Давыдов", "Денисов",
    "Егоров", "Емельянов", "Ермаков", "Захаров", "Ильин", "Киселев",
    "Комаров", "Королев", "Крылов", "Лазарев", "Максимов", "Михайлов",
    "Никитин", "Орлов", "Осипов", "Павлов", "Романов", "Савельев",
    "Сергеев", "Степанов", "Тарасов", "Тимофеев", "Ушаков", "Федоров",
]
SURNAMES_FEMALE = [s[:-1] + "а" if s.endswith('в') else s + "а" for s in SURNAMES_MALE]

NAMES_MALE = ["Александр", "Дмитрий", "Максим", "Сергей", "Андрей", "Алексей", 
              "Артём", "Илья", "Кирилл", "Михаил", "Николай", "Владимир"]
NAMES_FEMALE = ["Александра", "Екатерина", "Ольга", "Татьяна", "Мария", "Анна", 
                "Елена", "Ирина", "Светлана", "Наталья", "Оксана", "Людмила"]

PATRONYMICS_MALE = ["Александрович", "Дмитриевич", "Максимович", "Сергеевич", "Андреевич",
                    "Алексеевич", "Артёмович", "Ильич", "Кириллович", "Михайлович"]
PATRONYMICS_FEMALE = ["Александровна", "Дмитриевна", "Максимовна", "Сергеевна", "Андреевна",
                      "Алексеевна", "Артёмовна", "Ильинична", "Кирилловна", "Михайловна"]

# ============================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================================

def generate_fake_name(gender='M'):
    if gender == 'M':
        return f"{random.choice(SURNAMES_MALE)} {random.choice(NAMES_MALE)} {random.choice(PATRONYMICS_MALE)}"
    return f"{random.choice(SURNAMES_FEMALE)} {random.choice(NAMES_FEMALE)} {random.choice(PATRONYMICS_FEMALE)}"

def generate_fake_name_short(gender='M'):
    full = generate_fake_name(gender)
    parts = full.split()
    return f"{parts[0]} {parts[1][0]}.{parts[2][0]}."

def get_gender_by_surname(surname):
    if surname.endswith(('а', 'я', 'на', 'ва')):
        return 'F'
    return 'M'

def get_surname_root(surname):
    return surname[:4].lower()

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
# КЛАСС ДЛЯ РАБОТЫ С ПАДЕЖАМИ
# ============================================================================

class RussianCase:
    @staticmethod
    def detect_case(word):
        if not word:
            return 'nominative'
        if word.endswith(('а', 'я')):
            return 'genitive'
        elif word.endswith(('е', 'и')):
            return 'dative'
        elif word.endswith(('у', 'ю')):
            return 'accusative'
        elif word.endswith(('ой', 'ей', 'ом', 'ем')):
            return 'instrumental'
        else:
            return 'nominative'
    
    @staticmethod
    def decline_surname(surname, case):
        if case == 'nominative':
            return surname
        elif case == 'genitive':
            if surname.endswith(('а', 'я')):
                return surname[:-1] + 'ой'
            elif surname.endswith('й'):
                return surname[:-1] + 'я'
            elif surname.endswith('в'):
                return surname + 'а'
            elif surname.endswith('н'):
                return surname + 'а'
            else:
                return surname + 'а'
        elif case == 'dative':
            if surname.endswith(('а', 'я')):
                return surname[:-1] + 'ой'
            elif surname.endswith('й'):
                return surname[:-1] + 'ю'
            elif surname.endswith('в'):
                return surname + 'у'
            elif surname.endswith('н'):
                return surname + 'у'
            else:
                return surname + 'у'
        elif case == 'instrumental':
            if surname.endswith(('а', 'я')):
                return surname[:-1] + 'ой'
            elif surname.endswith('й'):
                return surname[:-1] + 'ем'
            elif surname.endswith('в'):
                return surname + 'ом'
            elif surname.endswith('н'):
                return surname + 'ом'
            else:
                return surname + 'ом'
        else:
            return surname

    @staticmethod
    def decline_name(full_name, target_case):
        parts = full_name.split()
        if len(parts) < 3:
            return full_name
        
        surname, first_name, patronymic = parts[0], parts[1], parts[2]
        new_surname = RussianCase.decline_surname(surname, target_case)
        
        if target_case == 'genitive':
            if first_name.endswith(('а', 'я')):
                first_name = first_name[:-1] + 'ы'
            elif first_name.endswith('й'):
                first_name = first_name[:-1] + 'я'
            else:
                first_name = first_name + 'а'
            if patronymic.endswith('на'):
                patronymic = patronymic[:-1] + 'ы'
            elif patronymic.endswith('вич'):
                patronymic = patronymic + 'а'
            else:
                patronymic = patronymic + 'а'
                
        elif target_case == 'dative':
            if first_name.endswith(('а', 'я')):
                first_name = first_name[:-1] + 'е'
            elif first_name.endswith('й'):
                first_name = first_name[:-1] + 'ю'
            else:
                first_name = first_name + 'у'
            if patronymic.endswith('на'):
                patronymic = patronymic[:-1] + 'е'
            elif patronymic.endswith('вич'):
                patronymic = patronymic + 'у'
            else:
                patronymic = patronymic + 'у'
        
        elif target_case == 'instrumental':
            if first_name.endswith(('а', 'я')):
                first_name = first_name[:-1] + 'ой'
            elif first_name.endswith('й'):
                first_name = first_name[:-1] + 'ем'
            else:
                first_name = first_name + 'ом'
            if patronymic.endswith('на'):
                patronymic = patronymic[:-1] + 'ой'
            elif patronymic.endswith('вич'):
                patronymic = patronymic + 'ем'
            else:
                patronymic = patronymic + 'ом'
        
        return f"{new_surname} {first_name} {patronymic}"

# ============================================================================
# КЛАСС ДЛЯ СБОРА ДАННЫХ
# ============================================================================

class DataCollector:
    def __init__(self, exceptions=None, log_callback=None):
        self.surname_groups = {}
        self.places = []
        self.exceptions = exceptions or set()
        self.log_callback = log_callback
        self.patient_count = 0
        self.doctor_count = 0
        self.other_count = 0
        self.entity_items = []
    
    def log(self, message):
        if self.log_callback:
            self.log_callback(message)
        print(message)
    
    def scan(self, text):
        self.log("\n" + "=" * 60)
        self.log("📊 СБОР ДАННЫХ")
        self.log("=" * 60)
        self._collect_all_surnames(text)
        self._collect_geography(text)
        self._determine_types(text)
        self._build_entity_items()
        
        self.log("\n" + "=" * 60)
        self.log("📊 ИТОГОВЫЙ ОТЧЁТ")
        self.log("=" * 60)
        self.log(f"👤 Найдено личностей: {len(self.surname_groups)}")
        self.log(f"  - Пациентов: {self.patient_count}")
        self.log(f"  - Врачей: {self.doctor_count}")
        self.log(f"  - Других лиц: {self.other_count}")
        self.log(f"🌍 Гео-названий: {len(self.places)}")
        self.log("=" * 60)
        
        return self.entity_items
    
    def _collect_all_surnames(self, text):
        """Собирает все фамилии (только проверенные форматы)"""
        patterns = [
            # Полные ФИО (3 слова)
            r'\b([А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+)\b',
            r'\b([А-ЯЁ]+\s+[А-ЯЁ]+\s+[А-ЯЁ]+)\b',
            
            # С инициалами (2 слова)
            r'\b([А-ЯЁ][а-яё]+\s+[А-ЯЁ]\.[А-ЯЁ]?\.?)\b',
            r'\b([А-ЯЁ]+\s+[А-ЯЁ]\.[А-ЯЁ]?\.?)\b',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                # Проверяем, не исключение ли это
                first_word = match.split()[0].lower()
                if first_word in self.exceptions:
                    continue
                
                # Проверяем, не географический ли это термин
                if is_geo_term(match):
                    continue
                
                surname_raw = match.split()[0]
                surname = surname_raw.capitalize()
                root = get_surname_root(surname)
                
                if root not in self.surname_groups:
                    self.surname_groups[root] = {
                        'surname': surname,
                        'variants': [],
                        'full_names': [],
                        'gender': get_gender_by_surname(surname),
                        'type': 'other',
                        'original_variants': [],
                    }
                
                if match not in self.surname_groups[root]['variants']:
                    self.surname_groups[root]['variants'].append(match)
                    self.surname_groups[root]['original_variants'].append(match)
                
                if len(match.split()) >= 3:
                    if match not in self.surname_groups[root]['full_names']:
                        self.surname_groups[root]['full_names'].append(match)
    
    def _collect_geography(self, text):
        """Собирает географические названия"""
        for geo_name, replacement in GEO_DICT.items():
            if geo_name in text:
                variants = []
                # Ищем все вхождения (с учётом регистра)
                occurrences = re.findall(rf'{re.escape(geo_name)}', text, re.IGNORECASE)
                for occ in set(occurrences):
                    variants.append(occ)
                if variants:
                    self.places.append({
                        'original': geo_name,
                        'replacement': replacement,
                        'variants': variants,
                        'type': 'geography'
                    })
    
    def _determine_types(self, text):
        for root, data in self.surname_groups.items():
            types_found = set()
            for variant in data['variants']:
                pos = text.find(variant)
                if pos == -1:
                    continue
                start = max(0, pos - 80)
                end = min(len(text), pos + len(variant) + 80)
                context = text[start:end]
                
                for kw in PATIENT_KEYWORDS:
                    if kw in context.lower():
                        types_found.add('patient')
                        break
                for kw in DOCTOR_KEYWORDS:
                    if kw in context.lower():
                        types_found.add('doctor')
                        break
                if 'председатель' in context.lower() or 'заместитель' in context.lower():
                    types_found.add('other')
                if 'секретарь' in context.lower() or 'член комиссии' in context.lower():
                    types_found.add('other')
                if '_' in context or '________________' in context:
                    types_found.add('other')
            
            if 'patient' in types_found:
                data['type'] = 'patient'
                self.patient_count += 1
            elif 'doctor' in types_found:
                data['type'] = 'doctor'
                self.doctor_count += 1
            else:
                data['type'] = 'other'
                self.other_count += 1
    
    def _build_entity_items(self):
        self.entity_items = []
        
        for root, data in self.surname_groups.items():
            gender = data['gender']
            new_full = generate_fake_name(gender)
            new_surname = new_full.split()[0]
            parts = new_full.split()
            if len(parts) >= 3:
                initials = f"{parts[1][0]}.{parts[2][0]}."
            else:
                initials = ""
            new_short = f"{new_surname} {initials}" if initials else new_full
            
            data['replacement_full'] = new_full
            data['replacement_short'] = new_short
            data['replacement_surname'] = new_surname
            
            type_label = {
                'patient': 'пациент',
                'doctor': 'врач',
                'other': 'другое'
            }.get(data['type'], 'другое')
            
            self.entity_items.append({
                'type': 'person',
                'category': type_label,
                'original': data['variants'][0],
                'replacement': new_full,
                'surname': data['surname'],
                'root': root,
                'data': data,
                'checked': True,
                'is_exception': False,
            })
        
        for place in self.places:
            self.entity_items.append({
                'type': 'geo',
                'category': 'география',
                'original': place['original'],
                'replacement': place['replacement'],
                'data': place,
                'checked': True,
                'is_exception': False,
            })

# ============================================================================
# КЛАСС ДЛЯ АНОНИМИЗАЦИИ
# ============================================================================

class DataAnonymizer:
    def __init__(self, entity_items, log_callback=None):
        self.entity_items = entity_items
        self.log_callback = log_callback
        self.mapping = []
    
    def log(self, message):
        if self.log_callback:
            self.log_callback(message)
        print(message)
    
    def generate_replacements(self):
        self.log("\n" + "=" * 60)
        self.log("🔄 ГЕНЕРАЦИЯ ЗАМЕН")
        self.log("=" * 60)
        
        for item in self.entity_items:
            if item['type'] == 'person':
                data = item['data']
                self.log(f"  {data['surname']} → {data['replacement_surname']}")
            elif item['type'] == 'geo':
                self.log(f"  {item['original']} → {item['replacement']}")
    
    def apply(self, text):
        """Применяет замены к тексту"""
        self.log("\n" + "=" * 60)
        self.log("🔄 ПРИМЕНЕНИЕ ЗАМЕН")
        self.log("=" * 60)
        
        # --- 1. Замена людей (по группам) ---
        for item in self.entity_items:
            if item['type'] != 'person' or not item.get('checked', True):
                continue
            
            data = item['data']
            old_surname = data['surname']
            new_full = data['replacement_full']
            new_short = data['replacement_short']
            
            self.log(f"  Замена: {old_surname} → {new_full.split()[0]}")
            
            # Ищем все вхождения фамилии + имя/отчество
            pattern = rf'{re.escape(old_surname)}\s+[А-ЯЁ][а-яё]+(?:\s+[А-ЯЁ][а-яё]+)?'
            matches = re.findall(pattern, text, re.IGNORECASE)
            
            for match in set(matches):
                surname_part = match.split()[0]
                case = RussianCase.detect_case(surname_part)
                
                if len(match.split()) >= 3:
                    new_text = RussianCase.decline_name(new_full, case)
                else:
                    new_parts = new_full.split()
                    if len(new_parts) >= 2:
                        new_surname_case = RussianCase.decline_surname(new_parts[0], case)
                        new_text = f"{new_parts[1]} {new_surname_case}"
                    else:
                        new_text = new_full
                
                text = text.replace(match, new_text)
                self.mapping.append((match, new_text))
                self.log(f"    {match} → {new_text}")
            
            # Дополнительно: заменяем варианты с инициалами
            for variant in data['variants']:
                if variant in text:
                    parts = variant.split()
                    if len(parts) >= 3:
                        case = RussianCase.detect_case(parts[0])
                        new_text = RussianCase.decline_name(new_full, case)
                    elif len(parts) == 2 and '.' in parts[1]:
                        case = RussianCase.detect_case(parts[0])
                        new_surname_case = RussianCase.decline_surname(new_full.split()[0], case)
                        initials = new_short.split()[1] if len(new_short.split()) >= 2 else ""
                        new_text = f"{new_surname_case} {initials}" if initials else new_surname_case
                    else:
                        case = RussianCase.detect_case(parts[0])
                        new_text = RussianCase.decline_surname(new_full.split()[0], case)
                    
                    text = text.replace(variant, new_text)
                    self.mapping.append((variant, new_text))
                    self.log(f"    {variant} → {new_text}")
        
        # --- 2. Удаление старых инициалов ---
        text = self._remove_old_initials(text)
        
        # --- 3. Замена географии ---
        for item in self.entity_items:
            if item['type'] != 'geo' or not item.get('checked', True):
                continue
            
            self.log(f"  Замена: {item['original']} → {item['replacement']}")
            for variant in item['data']['variants']:
                if variant in text:
                    text = text.replace(variant, item['replacement'])
                    self.mapping.append((variant, item['replacement']))
                    self.log(f"    {variant} → {item['replacement']}")
        
        return text
    
    def _remove_old_initials(self, text):
        pattern = r'([А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+)\s+[А-ЯЁ]\.[А-ЯЁ]?\.?'
        text = re.sub(pattern, r'\1', text)
        pattern2 = r'([А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+)\s+[А-ЯЁ]\.[А-ЯЁ]?\.?'
        text = re.sub(pattern2, r'\1', text)
        return text
    
    def get_mapping(self):
        return self.mapping

# ============================================================================
# GUI ПРИЛОЖЕНИЕ
# ============================================================================

class VKAnonymizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"🛡️ Анонимизатор протоколов ВК v18.4")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)
        
        self.exceptions = load_exceptions()
        
        self.current_file_path = None
        self.current_output_path = None
        self.original_content = ""
        self.anonymized_content = ""
        self.entity_items = []
        
        style = ttk.Style()
        style.theme_use('clam')
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_font = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        title_label = ttk.Label(top_frame, text=f"🛡️ Анонимизатор протоколов ВК v18.4", font=title_font)
        title_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.select_btn = ttk.Button(top_frame, text="📂 Выбрать файл", command=self.select_file, width=15)
        self.select_btn.pack(side=tk.LEFT, padx=2)
        
        self.scan_btn = ttk.Button(top_frame, text="🔄 Обезличить", command=self.scan_file, state=tk.DISABLED, width=15)
        self.scan_btn.pack(side=tk.LEFT, padx=2)
        
        self.apply_btn = ttk.Button(top_frame, text="✅ Применить замены", command=self.apply_replacements, state=tk.DISABLED, width=18)
        self.apply_btn.pack(side=tk.LEFT, padx=2)
        
        self.save_btn = ttk.Button(top_frame, text="💾 Сохранить результат", command=self.save_result, state=tk.DISABLED, width=18)
        self.save_btn.pack(side=tk.LEFT, padx=2)
        
        self.progress = ttk.Progressbar(top_frame, mode='indeterminate', length=150)
        self.progress.pack(side=tk.RIGHT, padx=10)
        
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.file_info_label = ttk.Label(info_frame, text="📄 Файл не выбран", font=("Segoe UI", 9), foreground="gray")
        self.file_info_label.pack(side=tk.LEFT)
        
        self.status_label = ttk.Label(info_frame, text="✅ Готов к работе", font=("Segoe UI", 9), foreground="green")
        self.status_label.pack(side=tk.RIGHT)
        
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(text_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 2))
        
        ttk.Label(left_frame, text="📋 Исходный текст:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        self.original_text = scrolledtext.ScrolledText(left_frame, height=20, wrap=tk.WORD, font=("Consolas", 9), bg="#f5f5f5")
        self.original_text.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
        
        middle_frame = ttk.Frame(text_frame, width=350)
        middle_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        middle_frame.pack_propagate(False)
        
        ttk.Label(middle_frame, text="📊 Предпросмотр замен:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        
        preview_container = ttk.Frame(middle_frame)
        preview_container.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
        
        self.preview_canvas = tk.Canvas(preview_container, bg="#fafafa", highlightthickness=0)
        scrollbar = ttk.Scrollbar(preview_container, orient="vertical", command=self.preview_canvas.yview)
        self.preview_frame = ttk.Frame(self.preview_canvas)
        
        self.preview_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.preview_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.preview_canvas_window = self.preview_canvas.create_window((0, 0), window=self.preview_frame, anchor="nw", width=330)
        
        self.preview_frame.bind("<Configure>", self._on_preview_configure)
        self.preview_canvas.bind("<Configure>", self._on_canvas_configure)
        
        self.preview_empty_label = ttk.Label(self.preview_frame, text="Нажмите 'Обезличить' для сканирования", foreground="gray")
        self.preview_empty_label.pack(pady=20)
        
        right_frame = ttk.Frame(text_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(2, 0))
        
        ttk.Label(right_frame, text="✅ Результат:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        self.result_text = scrolledtext.ScrolledText(right_frame, height=20, wrap=tk.WORD, font=("Consolas", 9), bg="#f0f7f0")
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
    
    def _on_preview_configure(self, event):
        self.preview_canvas.configure(scrollregion=self.preview_canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        self.preview_canvas.itemconfig(self.preview_canvas_window, width=event.width)
    
    def select_file(self):
        file_path = filedialog.askopenfilename(
            title="Выберите файл протокола ВК",
            initialdir=DATA_DIR,
            filetypes=[("Текстовые файлы", "*.txt"), ("Документы Word", "*.docx"), ("Все файлы", "*.*")]
        )
        if file_path:
            self.current_file_path = file_path
            self.file_info_label.config(
                text=f"📁 {os.path.basename(file_path)} ({os.path.getsize(file_path) / 1024:.1f} КБ)",
                foreground="black"
            )
            self.scan_btn.config(state=tk.NORMAL)
            self.apply_btn.config(state=tk.DISABLED)
            self.save_btn.config(state=tk.DISABLED)
            self.status_label.config(text="📄 Файл выбран. Нажмите 'Обезличить'", foreground="blue")
            self._show_file_content(file_path)
    
    def _show_file_content(self, file_path):
        try:
            content = read_file(file_path)
            self.original_text.delete(1.0, tk.END)
            self.original_text.insert(1.0, content)
            self.original_content = content
            self.result_text.delete(1.0, tk.END)
            self.anonymized_content = ""
            self._clear_preview()
        except Exception as e:
            self.original_text.delete(1.0, tk.END)
            self.original_text.insert(1.0, f"❌ Ошибка: {e}")
            self.status_label.config(text=f"❌ Ошибка: {e}", foreground="red")
    
    def _clear_preview(self):
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        self.entity_items = []
        label = ttk.Label(self.preview_frame, text="Нажмите 'Обезличить' для сканирования", foreground="gray")
        label.pack(pady=20)
    
    def scan_file(self):
        if not self.current_file_path:
            messagebox.showwarning("Предупреждение", "Сначала выберите файл!")
            return
        
        self.scan_btn.config(state=tk.DISABLED)
        self.apply_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.status_label.config(text="⏳ Сканирование...", foreground="orange")
        self.progress.start()
        
        thread = threading.Thread(target=self._scan_thread, daemon=True)
        thread.start()
    
    def _scan_thread(self):
        try:
            collector = DataCollector(exceptions=self.exceptions)
            self.entity_items = collector.scan(self.original_content)
            
            self.root.after(0, self._update_preview)
            self.root.after(0, lambda: self.status_label.config(
                text=f"✅ Найдено: {len([e for e in self.entity_items if e['checked']])} сущностей",
                foreground="green"
            ))
            self.root.after(0, lambda: self.apply_btn.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.progress.stop())
            
        except Exception as e:
            self.root.after(0, self._show_error, str(e))
    
    def _update_preview(self):
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        if not self.entity_items:
            label = ttk.Label(self.preview_frame, text="Ничего не найдено", foreground="gray")
            label.pack(pady=20)
            return
        
        for idx, item in enumerate(self.entity_items):
            frame = ttk.Frame(self.preview_frame)
            frame.pack(fill=tk.X, pady=1, padx=2)
            
            var = tk.BooleanVar(value=item.get('checked', True))
            item['var'] = var
            
            cb = ttk.Checkbutton(frame, variable=var, command=lambda i=idx: self._on_checkbox_change(i))
            cb.pack(side=tk.LEFT)
            
            icon = "👤" if item['type'] == 'person' else "🌍"
            
            original = item['original']
            replacement = item['replacement']
            
            if item['type'] == 'person':
                display_text = f"{icon} {original} → {replacement}"
            else:
                display_text = f"{icon} {original} → {replacement}"
            
            label = ttk.Label(frame, text=display_text, font=("Segoe UI", 8))
            label.pack(side=tk.LEFT, padx=2)
            
            if item.get('category'):
                cat_label = ttk.Label(frame, text=f"[{item['category']}]", font=("Segoe UI", 7), foreground="gray")
                cat_label.pack(side=tk.RIGHT, padx=2)
        
        self.preview_canvas.configure(scrollregion=self.preview_canvas.bbox("all"))
    
    def _on_checkbox_change(self, idx):
        if idx >= len(self.entity_items):
            return
        
        item = self.entity_items[idx]
        is_checked = item['var'].get()
        item['checked'] = is_checked
        
        if not is_checked:
            word = item['original'].split()[0].lower()
            if word not in self.exceptions:
                self.exceptions.add(word)
                save_exceptions(self.exceptions)
                self.status_label.config(
                    text=f"📌 Добавлено в исключения: '{word}'",
                    foreground="orange"
                )
                self._update_preview()
        else:
            word = item['original'].split()[0].lower()
            if word in self.exceptions:
                self.exceptions.discard(word)
                save_exceptions(self.exceptions)
                self.status_label.config(
                    text=f"📌 Убрано из исключений: '{word}'",
                    foreground="blue"
                )
                self._update_preview()
    
    def apply_replacements(self):
        if not self.entity_items:
            messagebox.showwarning("Предупреждение", "Сначала выполните сканирование!")
            return
        
        checked_items = [e for e in self.entity_items if e.get('checked', True)]
        if not checked_items:
            messagebox.showwarning("Предупреждение", "Нет отмеченных сущностей для замены!")
            return
        
        self.apply_btn.config(state=tk.DISABLED)
        self.scan_btn.config(state=tk.DISABLED)
        self.status_label.config(text="⏳ Применение замен...", foreground="orange")
        self.progress.start()
        
        thread = threading.Thread(target=self._apply_thread, daemon=True)
        thread.start()
    
    def _apply_thread(self):
        try:
            anonymizer = DataAnonymizer(self.entity_items)
            result = anonymizer.apply(self.original_content)
            self.anonymized_content = result
            self.mapping = anonymizer.get_mapping()
            
            self.root.after(0, self._update_result)
            self.root.after(0, lambda: self.save_btn.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.progress.stop())
            self.root.after(0, lambda: self.status_label.config(
                text=f"✅ Замены применены. Нажмите 'Сохранить результат'",
                foreground="green"
            ))
            
            self._save_mapping_file()
            
        except Exception as e:
            self.root.after(0, self._show_error, str(e))
    
    def _update_result(self):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, self.anonymized_content)
    
    def _save_mapping_file(self):
        if not self.current_file_path:
            return
        
        base_name = os.path.splitext(os.path.basename(self.current_file_path))[0]
        list_path = os.path.join(DATA_DIR, f"{base_name}_list.txt")
        
        try:
            with open(list_path, 'w', encoding='utf-8') as f:
                f.write(f"[{os.path.basename(self.current_file_path)}]\n")
                f.write(f"# Файл соответствий для восстановления\n")
                f.write(f"# Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Версия: 18.4\n\n")
                f.write("[ЗАМЕНЫ]\n")
                for original, replacement in self.mapping:
                    f.write(f"{original} → {replacement}\n")
                
                if self.exceptions:
                    f.write("\n[ИСКЛЮЧЕНИЯ]\n")
                    for exc in sorted(self.exceptions):
                        f.write(f"{exc}\n")
            
            self.status_label.config(
                text=f"✅ Сохранено: {os.path.basename(list_path)}",
                foreground="green"
            )
        except Exception as e:
            print(f"⚠️ Не удалось сохранить _list.txt: {e}")
    
    def save_result(self):
        if not self.anonymized_content:
            messagebox.showwarning("Предупреждение", "Нет данных для сохранения! Сначала примените замены.")
            return
        
        base_name = os.path.splitext(os.path.basename(self.current_file_path))[0]
        default_name = f"{base_name}_anonim.txt"
        
        file_path = filedialog.asksaveasfilename(
            title="Сохранить обезличенный файл",
            initialdir=DATA_DIR,
            initialfile=default_name,
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if file_path:
            try:
                write_file(file_path, self.anonymized_content)
                self.current_output_path = file_path
                self.status_label.config(
                    text=f"✅ Сохранен: {os.path.basename(file_path)}",
                    foreground="green"
                )
                messagebox.showinfo("Успех", f"Файл сохранен:\n{file_path}")
            except Exception as e:
                self.status_label.config(text=f"❌ Ошибка: {e}", foreground="red")
                messagebox.showerror("Ошибка", str(e))
    
    def _show_error(self, error_msg):
        self.scan_btn.config(state=tk.NORMAL)
        self.apply_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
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
    
    app = VKAnonymizerApp(root)
    
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()