from transpack import NAME, AUTHOR
from transpack.gtrans4_mod import TransLate, LangDetect, CodeLang, LanguageList

def main():
    print(NAME)
    print(AUTHOR)
    txt = "Доброго дня. Як справи?"
    print("Text:", txt)
    print("Detect:", LangDetect(txt, "all"))
    print("Translate:", TransLate(txt, "auto", "en"))
    print("CodeLang('en'):", CodeLang("en"))
    print("CodeLang('English'):", CodeLang("English"))
    # приклад LanguageList
    # LanguageList("screen", "Добрий день")  # обережно: дуже багато рядків

if __name__ == "__main__":
    main()
