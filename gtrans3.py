from transpack.gtrans3_mod import TransLate, LangDetect, CodeLang

def main():
    txt = "Доброго дня. Як справи?"
    print(txt)
    print(LangDetect(txt, "all"))
    print(TransLate(txt, "auto", "en"))
    print(CodeLang("en"))

if __name__ == "__main__":
    main()
