import csv
import re
import time

import requests
from bs4 import BeautifulSoup

START_URL = "https://kino.mail.ru/cinema/top/"
OUTPUT_FILE = "movies.csv"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36"
    ),
}

FIELDS = ["Название", "Год", "Жанр", "Рейтинг"]

def download_page(url):
    page = requests.get(url, headers=HEADERS, timeout=15)
    page.raise_for_status() 
    page.encoding = "utf-8"
    return page.text

def is_movie_link(link):
    return re.search(r"/cinema/movies/\d+", link.get("href", "")) is not None

def count_posters(element):
    count = 0
    for link in element.find_all("a", href=True):
        if is_movie_link(link) and link.find("img") is not None:
            count += 1
    return count

def find_card(poster):
    card = poster
    while card.parent is not None and count_posters(card.parent) == 1:
        card = card.parent
    return card

def parse_card(card):
    title = ""
    year = ""
    genres = []
    for link in card.find_all("a", href=True):
        href = link["href"]`
        text = link.get_text(strip=True)

        if title == "" and is_movie_link(link) and text != "" and link.find("img") is None:
            title = text
            continue

        year_match = re.search(r"/cinema/all/(\d{4})/?$", href)
        if year_match:
            year = year_match.group(1)
            continue


        if title == "" and text != "" and re.search(r"/cinema/all/[a-z\-]+/?$", href):
            genres.append(text)

    card_text = card.get_text(" ", strip=True)
    numbers = re.findall(r"\d+\.\d+", card_text)
    rating = ""
    if len(numbers) > 0:
        rating = numbers[-1]  

    return {
        "Название": title,
        "Год": year,
        "Жанр": ", ".join(genres),
        "Рейтинг": rating,
    }

def parse_page(page_html):
    soup = BeautifulSoup(page_html, "html.parser")
    movies = []

    for link in soup.find_all("a", href=True):
        if is_movie_link(link) and link.find("img") is not None:
            card = find_card(link)
            movie = parse_card(card)
            if movie["Название"] != "":
                movies.append(movie)

    return movies


def save_to_csv(movies, filename):
    with open(filename, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, delimiter=";")
        writer.writeheader()
        writer.writerows(movies)

def main():
    try:
        print(f"Загружаю страницу : {START_URL}")
        first_page_html = download_page(START_URL)
    except requests.exceptions.HTTPError as error:
        print(f"Сайт ответил ошибкой: {error}")
    movies = parse_page(first_page_html)
    if len(movies) == 0:
        print("Фильмы на странице не найдены.")
        return

    save_to_csv(movies, OUTPUT_FILE)
    print(f"\nНайдено фильмов: {len(movies)}. Результат сохранён в {OUTPUT_FILE}")


if __name__ == "__main__":
    main()