# 🛡️ Medical Anonymizer — Medical Document Anonymizer

A tool for de-identification of medical documents with a graphical interface

**Python:** 3.8+ | **License:** MIT | **Version:** 18.4

🇷🇺 [Russian](README.md) | 🇬🇧 [English](README.en.md)

---

## 📖 About the Project

**Medical Anonymizer** is a desktop application for automatic de-identification of medical documents: protocols of medical commissions, medical histories, discharge summaries and other medical records.

The program replaces all personal data (full names, dates of birth, addresses, phone numbers, geographical names) with fictitious ones, while preserving **cases** and **semantic structure** of the text.

---

## 🚀 Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **Name Search** | Any formats (with initials, full, uppercase) |
| 📖 **Case Declension** | Nominative, genitive, dative, instrumental |
| 🗺️ **Geographic Anonymization** | Cities, regions, streets, organizations |
| 🖥️ **Three-column GUI** | Source → Preview → Result |
| ⚡ **Interactive Control** | Checkboxes to cancel replacements |
| 💾 **Mapping File** | `_list.txt` for recovery |
| 🔄 **Recovery** | Reverse transformation using mapping file |
| 🏠 **Works Locally** | Data never leaves your computer |

---

## 🚀 Quick Start

### System Requirements

| Component | Minimum Requirements |
|-----------|---------------------|
| **OS** | Windows 10/11, Linux, macOS |
| **Python** | 3.8 or higher |
| **RAM** | 256 MB (512 MB recommended) |
| **Disk Space** | 50 MB |

### Installation

```bash
# 1. Clone the repository
git clone https://gitverse.ru/your-username/medical-anonymizer.git
cd medical-anonymizer

# 2. Install dependencies
pip install chardet

# 3. Run the program
cd program
python anonymizer_v18_4.py

Project Structure
text

medical-anonymizer/
│
├── program/                          # Program folder
│   ├── anonymizer_v18_4.py           # Main anonymization script
│   ├── restorer_v2.py                # Recovery script
│   └── exceptions.txt                # Exceptions dictionary (auto-created)
│
├── data/                             # Data folder
│   ├── Protocol.txt                  # Source files (any name)
│   ├── Protocol_anonim.txt           # Anonymized files
│   └── Protocol_list.txt             # Mapping files (original → replacement)
│
├── README.md                         # This file
└── LICENSE                           # License

📸 Interface
Three-column mode
text

┌─────────────────────┬──────────────────────┬─────────────────────┐
│   📋 Source Text     │  📊 Preview          │  ✅ Result          │
│                      │                      │                     │
│  Ministry of         │  ☑ Ivanova V.I.      │  Ministry of        │
│  Health              │    → Petrova A.I.    │  Health             │
│  Tomsk Region     │  ☑ Tomsk          │  Novosibirsk        │
│                      │    → Novosibirsk     │  Region             │
│  patient             │  ☐ Result            │                     │
│  Ivanova V.I.        │    (skip)            │  patient            │
│                      │                      │  Petrova A.I.       │
│  ...                 │  📌 Exceptions:       │                     │
│                      │     indicator         │  ...                │
│                      │     result            │                     │
├─────────────────────┴──────────────────────┴─────────────────────┤
│  [📂 Select file]  [🔄 Anonymize]  [✅ Apply]  [💾 Save]        │
│  Status: ✅ Found: 3 persons, 2 exceptions                      │
└──────────────────────────────────────────────────────────────────┘

🧠 How It Works
Two-pass algorithm
text

┌─────────────────────────────────────────────────────────────┐
│                    PASS 1 (COLLECTION)                     │
├─────────────────────────────────────────────────────────────┤
│  1. Scan text                                              │
│  2. Find all names (3 formats + uppercase)                 │
│  3. Group by name root (first 4 letters)                   │
│  4. Determine type (patient/doctor/other)                  │
│  5. Find geographical names                                │
│  6. Check exceptions                                       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    PASS 2 (REPLACEMENT)                     │
├─────────────────────────────────────────────────────────────┤
│  1. Generate replacements for each group (one replacement) │
│  2. Replace all occurrences of the name                    │
│  3. Preserve case (Russian declension)                    │
│  4. Remove old initials                                    │
│  5. Replace geographical names                             │
└─────────────────────────────────────────────────────────────┘

Name Search Formats
Format	Example
Full Name	Ivanov Ivan Ivanovich
With Initials	Ivanov I.I.
Uppercase	IVANOV IVAN IVANOVICH
Case Declension
Ending	Case	Example
-a, -ya	Genitive	Ivanova
-e, -i	Dative	Ivanovu
-oy, -ey, -om, -em	Instrumental	Ivanovym
Otherwise	Nominative	Ivanov
📂 File Formats
Format	Support	Note
.txt	✅ Full	Any encoding (UTF-8, Windows-1251)
.docx	⚠️ Partial	Requires pip install python-docx
🔄 Document Recovery
Run
bash

cd program
python restorer_v2.py

How to recover

    Load _list.txt — mapping file

    Load _anonim.txt — anonymized file

    Click "Restore" — reverse replacements will be applied

    Save result — restored file with _restored.txt suffix

Example of _list.txt
ini

[Protocol.txt]
# Mapping file for recovery
# Date: 2026-06-20 12:19:20

[REPLACEMENTS]
Ivanova Valentina Ivanovna → Petrova Anna Ivanovna
Ivanova V.I. → Petrova A.I.
Murmansk → Novosibirsk
GOBUZ MOKMC → GOBUZ NOKMC

[EXCEPTIONS]
indicator
result
unit

⚙️ Exceptions Configuration

Exceptions are words that the program will not try to replace as names.
Adding a word to exceptions

    In the preview, find the word you don't want to replace

    Uncheck the box next to it

    The word will be automatically added to exceptions.txt

Exceptions file

exceptions.txt is located in the program folder. Each word on a new line:
txt

indicator
result
unit

🛠️ Technical Details
Replaceable Surnames (48 male + 48 female)
text

Ivanov, Petrov, Sidorov, Smirnov, Kuznetsov, Popov,
Sokolov, Lebedev, Kozlov, Novikov, Morozov, Volkov,
Alekseev, Andreev, Artemiev, Baranov, Belov, Borisov,
... and 30 more

Geographic Dictionary
Original	Replacement
Murmansk	Novosibirsk
Murmansk Region	Novosibirsk Region
Volodarskogo St.	Lenina St.
GOBUZ MOKMC	GOBUZ NOKMC
📌 Versions
Version	Date	Changes
v18.4	20.06.2026	Uppercase geographic terms support
v18.3	20.06.2026	Fixed "Name Surname" format replacement
v18.2	20.06.2026	Optimized name search
v18.1	20.06.2026	Added "Name Surname" format handling
v18	20.06.2026	Added "Name Surname" format search
v17	20.06.2026	Folder structure, geography
v16	20.06.2026	Three-column GUI, mapping file
📄 License

Distributed under the MIT License. See the LICENSE file for details.
📧 Contacts
Platform	Link
✉️ Email	skokovso@ya.ru
🖥️ GitVerse	gitverse.ru/skokovso/MedicalAnonymizer
🐙 GitHub	github.com/skokovso/MedicalAnonymizer
🏢 MosHub	hub.mos.ru/skokovso/medicalanonymizer
🐛 Report an Issue	GitVerse Issues
👨‍💻 Author

Skokov S.O. — transfusion medicine physician, developer
🙏 Acknowledgments

Thanks to everyone who participated in testing and improving the script!

© 2026 Medical Anonymizer. All rights reserved.