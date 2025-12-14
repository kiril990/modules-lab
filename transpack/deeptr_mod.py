from typing import Optional
import re

from deep_translator import GoogleTranslator
from langdetect import detect


def CodeLang(lang: str) -> str:
    if not isinstance(lang, str) or not lang.strip():
        return "Помилка: lang порожній."

    s = lang.strip().lower()

    # deep_translator працює з назвами мов (english) і кодами (en) залежно від API.
    # Ми зробимо універсально:
    # - якщо 2-3 літери: вважаємо кодом і повертаємо назву (якщо можемо)
    # - якщо слово: повертаємо як є (бо список мов у deep_translator може відрізнятися)

    if len(s) in (2, 3) and s.isalpha():
        # перетворимо код у "назву" приблизно: тут точного словника немає.
        # Повернемо сам код як валідний.
        return s

    return s


def LangDetect(text: str, set: str = "all") -> str:
    if not isinstance(text, str) or not text.strip():
        return "Помилка: text порожній."

    mode = (set or "all").strip().lower()
    if mode not in ("lang", "confidence", "all"):
        return "Помилка: set має бути 'lang', 'confidence' або 'all'."

    try:
        lang = detect(text)
        confidence = "N/A"  # langdetect не дає confidence
        if mode == "lang":
            return lang
        if mode == "confidence":
            return confidence
        return f"Detected(lang={lang}, confidence={confidence})"
    except Exception as e:
        return f"Помилка визначення мови: {e}"


def TransLate(text: str, scr: str, dest: str) -> str:
    if not isinstance(text, str) or not text.strip():
        return "Помилка: text порожній."

    src = (scr or "auto").strip().lower()
    dst = (dest or "").strip().lower()
    if not dst:
        return "Помилка: dest порожній."

    # deep_translator GoogleTranslator: source='auto' або назва/код, target='german'/'de' тощо
    try:
        tr = GoogleTranslator(source=src, target=dst)
        return tr.translate(text)
    except Exception as e:
        return f"Помилка перекладу: {e}"


def LanguageList(out: str = "screen", text: Optional[str] = None) -> str:
    mode = (out or "screen").strip().lower()
    if mode not in ("screen", "file"):
        return "Помилка: out має бути 'screen' або 'file'."

    try:
        langs = GoogleTranslator().get_supported_languages(as_dict=True)  # {'english':'en', ...}
    except Exception as e:
        return f"Помилка отримання списку мов: {e}"

    rows = sorted([(code, name) for name, code in langs.items()], key=lambda x: x[0])
    include_translation = isinstance(text, str) and text.strip()

    headers = ["Code", "Language"] + (["Translation"] if include_translation else [])
    table = [headers]

    if include_translation:
        for code, name in rows:
            table.append([code, name, TransLate(text, "auto", code)])
    else:
        for code, name in rows:
            table.append([code, name])

    col_widths = [0] * len(table[0])
    for r in table:
        for i, cell in enumerate(r):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    lines = []
    for idx, r in enumerate(table):
        line = "  ".join(str(r[i]).ljust(col_widths[i]) for i in range(len(r)))
        lines.append(line)
        if idx == 0:
            lines.append("  ".join("-" * col_widths[i] for i in range(len(r))))

    content = "\n".join(lines)

    if mode == "screen":
        print(content)
        return "Ok"

    filename = "languages_deeptr.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return "Ok"
    except Exception as e:
        return f"Помилка запису у файл: {e}"
