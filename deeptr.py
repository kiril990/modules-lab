from transpack.deeptr_mod import TransLate, LangDetect, CodeLang

def main():
    txt = "Доброго дня. Як справи?"
    print(txt)
    print(LangDetect(txt, "all"))
    print(TransLate(txt, "auto", "german"))
    print(CodeLang("german"))

if __name__ == "__main__":
    main()
