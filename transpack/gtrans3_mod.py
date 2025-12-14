import sys
from typing import Optional


def _py_version_blocked() -> bool:
    return sys.version_info >= (3, 13)


def _import_googletrans_3():
    """
    Працює, якщо у venv встановлено googletrans==3.1.0a0
    """
    try:
        from googletrans import Translator, LANGUAGES  # type: ignore
        return Translator, LANGUAGES
    except Exception:
        return None, None


def CodeLang(lang: str) -> str:
    if _py_version_blocked():
        return "Помилка: Python >= 3.13 не підтримується для цього модуля."

    Translator, LANGUAGES = _import_googletrans_3()
    if Translator is None:
        return "Помилка: встановіть googletrans==3.1.0a0 у цьому venv."

    if not isinstance(lang, str) or not lang.strip():
        return "Помилка: lang порожній."

    s = lang.strip().lower()
    if s in LANGUAGES:
        return LANGUAGES[s]

    for code, name in LANGUAGES.items():
        if name.lower() == s:
            return code

    return f"Помилка: мову '{lang}' не знайдено."


def LangDetect(text: str, set: str = "all") -> str:
    if _py_version_blocked():
        return "Помилка: Python >= 3.13 не підтримується для цього модуля."

    Translator, LANGUAGES = _import_googletrans_3()
    if Translator is None:
        return "Помилка: встановіть googletrans==3.1.0a0 у цьому venv."

    if not isinstance(text, str) or not text.strip():
        return "Помилка: text порожній."

    mode = (set or "all").strip().lower()
    if mode not in ("lang", "confidence", "all"):
        return "Помилка: set має бути 'lang', 'confidence' або 'all'."

    try:
        tr = Translator()
        d = tr.detect(text)
        if mode == "lang":
            return str(d.lang)
        if mode == "confidence":
            return str(d.confidence)
        return f"Detected(lang={d.lang}, confidence={d.confidence})"
    except Exception as e:
        return f"Помилка визначення мови: {e}"


def _norm_code_or_name(lang: str, LANGUAGES) -> Optional[str]:
    if not isinstance(lang, str) or not lang.strip():
        return None
    s = lang.strip().lower()
    if s in LANGUAGES:
        return s
    for code, name in LANGUAGES.items():
        if name.lower() == s:
            return code
    return None


def TransLate(text: str, scr: str, dest: str) -> str:
    if _py_version_blocked():
        return "Помилка: Python >= 3.13 не підтримується для цього модуля."

    Translator, LANGUAGES = _import_googletrans_3()
    if Translator is None:
        return "Помилка: встановіть googletrans==3.1.0a0 у цьому venv."

    if not isinstance(text, str) or not text.strip():
        return "Помилка: text порожній."

    src = (scr or "auto").strip().lower()
    if src != "auto":
        src_code = _norm_code_or_name(src, LANGUAGES)
        if src_code is None:
            return f"Помилка: невідома мова scr='{scr}'."
        src = src_code

    dest_code = _norm_code_or_name(dest, LANGUAGES)
    if dest_code is None:
        return f"Помилка: невідома мова dest='{dest}'."

    try:
        tr = Translator()
        if src == "auto":
            r = tr.translate(text, dest=dest_code)
        else:
            r = tr.translate(text, src=src, dest=dest_code)
        return r.text
    except Exception as e:
        return f"Помилка перекладу: {e}"


def LanguageList(out: str = "screen", text: Optional[str] = None) -> str:
    if _py_version_blocked():
        return "Помилка: Python >= 3.13 не підтримується для цього модуля."

    Translator, LANGUAGES = _import_googletrans_3()
    if Translator is None:
        return "Помилка: встановіть googletrans==3.1.0a0 у цьому venv."

    mode = (out or "screen").strip().lower()
    if mode not in ("screen", "file"):
        return "Помилка: out має бути 'screen' або 'file'."

    rows = [(c, n) for c, n in sorted(LANGUAGES.items(), key=lambda x: x[0])]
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

    filename = "languages_gtrans3.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return "Ok"
    except Exception as e:
        return f"Помилка запису у файл: {e}"
