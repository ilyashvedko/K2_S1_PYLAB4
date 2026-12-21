import re


def get_length(match):
    word = match.group()
    return str(len(word))


def replace_words_with_length(text):
    return re.sub(r"\b\w+\b", get_length, text)


def main():
    text = input("Введите текст: ")
    result = replace_words_with_length(text)
    print("Результат:", result)


if __name__ == "__main__":
    main()
