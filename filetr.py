import json
import os
import re

from transpack.gtrans4_mod import TransLate as g4_translate, LangDetect as g4_detect
from transpack.gtrans3_mod import TransLate as g3_translate, LangDetect as g3_detect
from transpack.deeptr_mod import TransLate as d_translate, LangDetect as d_detect


def count_sentences(text: str) -> int:
    parts = re.split(r"[.!?]+", text.strip())
    return len([p for p in parts if p.strip()])


def read_limited(path: str, max_chars: int, max_words: int, max_sentences: int) -> str:
    with open(path, "r", encoding="utf-8") as f:
        full = f.read()

    # читаємо поступово, щоб виконати умови 11.2
    result = ""
    words = 0
    sentences = 0

    # сплітимо на токени “слова + пробіли” для коректного нарощування
    tokens = re.findall(r"\S+|\s+", full)

    for tok in tokens:
        candidate = result + tok

        if len(candidate) > max_chars:
            break

        cand_words = len(re.findall(r"\b\w+\b", candidate, flags=re.UNICODE))
        if cand_words > max_words:
            break

        cand_sent = count_sentences(candidate)
        if cand_sent > max_sentences:
            break

        result = candidate
        words = cand_words
        sentences = cand_sent

    return result.strip()


def pick_module(name: str):
    m = (name or "").strip().lower()
    if m == "gtrans4":
        return g4_translate, g4_detect, "gtrans4"
    if m == "gtrans3":
        return g3_translate, g3_detect, "gtrans3"
    if m == "deeptr":
        return d_translate, d_detect, "deeptr"
    return None, None, None


def main():
    cfg_path = "config.json"
    if not os.path.exists(cfg_path):
        print("Помилка: відсутній config.json")
        return

    try:
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception as e:
        print("Помилка читання config:", e)
        return

    input_file = cfg.get("input_file")
    dest_lang = cfg.get("dest_lang")
    module_name = cfg.get("module")
    output = (cfg.get("output") or "screen").strip().lower()

    max_chars = int(cfg.get("max_chars", 10**9))
    max_words = int(cfg.get("max_words", 10**9))
    max_sentences = int(cfg.get("max_sentences", 10**9))

    if not input_file or not os.path.exists(input_file):
        print(f"Помилка: файл '{input_file}' не знайдено.")
        return

    size = os.path.getsize(input_file)

    # 11.1: статистика по всьому файлу
    with open(input_file, "r", encoding="utf-8") as f:
        full_text = f.read()

    total_chars = len(full_text)
    total_words = len(re.findall(r"\b\w+\b", full_text, flags=re.UNICODE))
    total_sent = count_sentences(full_text)

    translate_fn, detect_fn, used = pick_module(module_name)
    if translate_fn is None:
        print("Помилка: module має бути gtrans4 або gtrans3 або deeptr.")
        return

    detected = detect_fn(full_text, "all")

    print("Файл:", input_file)
    print("Розмір файлу (bytes):", size)
    print("К-сть символів:", total_chars)
    print("К-сть слів:", total_words)
    print("К-сть речень:", total_sent)
    print("Мова тексту:", detected)

    # 11.2: читаємо частину за лімітами
    limited_text = read_limited(input_file, max_chars, max_words, max_sentences)
    if not limited_text:
        print("Помилка: не вдалося зчитати текст по лімітам.")
        return

    # 11.3: переклад
    translated = translate_fn(limited_text, "auto", dest_lang)

    # 11.4/11.5: вивід
    if output == "screen":
        print("\n--- RESULT ---")
        print("Мова перекладу:", dest_lang)
        print("Модуль:", used)
        print(translated)
        return

    if output == "file":
        # додаємо код мови до назви
        base, ext = os.path.splitext(input_file)
        out_name = f"{base}_{dest_lang}{ext or '.txt'}"
        try:
            with open(out_name, "w", encoding="utf-8") as f:
                f.write(translated)
            print("Ok")
        except Exception as e:
            print("Помилка запису:", e)
        return

    print("Помилка: output має бути 'screen' або 'file'.")


if __name__ == "__main__":
    main()
