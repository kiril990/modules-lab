import asyncio
import time
from typing import Optional

from googletrans import Translator, LANGUAGES


def _norm_code_or_name(lang: str) -> Optional[str]:
    if not isinstance(lang, str) or not lang.strip():
        return None
    s = lang.strip().lower()
    # якщо це код
    if s in LANGUAGES:
        return s
    # якщо це назва
    for code, name in LANGUAGES.items():
        if name.lower() == s:
            return code
    return None


def CodeLang(lang: str) -> str:
    if not isinstance(lang, str) or not lang.strip():
        return "Помилка: lang порожній."

    s = lang.strip().lower()
    if s in LANGUAGES:
        return LANGUAGES[s]  # назва

    for code, name in LANGUAGES.items():
        if name.lower() == s:
            return code  # код

    return f"Помилка: мову '{lang}' не знайдено."


def LangDetect(text: str, set: str = "all") -> str:
    if not isinstance(text, str) or not text.strip():
        return "Помилка: text порожній."

    mode = (set or "all").strip().lower()
    if mode not in ("lang", "confidence", "all"):
        return "Помилка: set має бути 'lang', 'confidence' або 'all'."

    async def _detect_async(t: str):
        async with Translator() as tr:
            return await tr.detect(t)

    last_err = None
    for _ in range(3):
        try:
            d = asyncio.run(_detect_async(text))
            if mode == "lang":
                return str(d.lang)
            if mode == "confidence":
                return str(d.confidence)
            return f"Detected(lang={d.lang}, confidence={d.confidence})"
        except Exception as e:
            last_err = e
            time.sleep(1)

    return f"Помилка визначення мови: {last_err}"


def TransLate(text: str, scr: str, dest: str) -> str:
    if not isinstance(text, str) or not text.strip():
        return "Помилка: text порожній."

    src = (scr or "auto").strip().lower()
    if src != "auto":
        src_code = _norm_code_or_name(src)
        if src_code is None:
            return f"Помилка: невідома мова scr='{scr}'."
        src = src_code

    dest_code = _norm_code_or_name(dest)
    if dest_code is None:
        return f"Помилка: невідома мова dest='{dest}'."

    async def _translate_async(t: str, src_code: str, dst_code: str):
        async with Translator() as tr:
            if src_code == "auto":
                return await tr.translate(t, dest=dst_code)
            return await tr.translate(t, src=src_code, dest=dst_code)

    last_err = None
    for _ in range(3):
        try:
            r = asyncio.run(_translate_async(text, src, dest_code))
            return r.text
        except Exception as e:
            last_err = e
            time.sleep(1)

    return f"Помилка перекладу: {last_err}"


def LanguageList(out: str = "screen", text: Optional[str] = None) -> str:
    mode = (out or "screen").strip().lower()
    if mode not in ("screen", "file"):
        return "Помилка: out має бути 'screen' або 'file'."

    rows = []
    for code, name in sorted(LANGUAGES.items(), key=lambda x: x[0]):
        rows.append((code, name))

    include_translation = isinstance(text, str) and text.strip()
    table = []

    headers = ["Code", "Language"] + (["Translation"] if include_translation else [])
    table.append(headers)

    if include_translation:
        for code, name in rows:
            tr_text = TransLate(text, "auto", code)
            table.append([code, name, tr_text])
    else:
        for code, name in rows:
            table.append([code, name])

    # форматування в колонки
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

    # file
    filename = "languages_gtrans4.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return "Ok"
    except Exception as e:
        return f"Помилка запису у файл: {e}"
