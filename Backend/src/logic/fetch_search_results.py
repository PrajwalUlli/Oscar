from os import getenv

from dotenv import load_dotenv
from rnet import BlockingClient, Impersonate
from selectolax.lexbor import LexborHTMLParser

from src.helpers import _clean_html, _court_block

load_dotenv()

BASE = getenv("BASE")
SEARCH = getenv("SEARCH")
CAST = getenv("CAST")
PAGE = getenv("PAGE")


def films_list(parser: LexborHTMLParser) -> str:  # {
    # tag containing the data
    list_container = "div.film_list-wrap"

    # fetch list container
    film_list = parser.css_first(list_container)
    if film_list is None:
        print(f"Could not find {list_container}")
        return

    return film_list


# }


def page_count(parser: LexborHTMLParser) -> int:  # {
    # tag containing the data
    pages_container = "ul.pagination a"

    # fetch list container
    pages_list = parser.css(pages_container)

    # if no pagination links, there's only 1 page
    if not pages_list:
        return 1

    # select the last link, and number attached to it
    href = pages_list[-1].attributes.get("href")
    if href:
        max_pages = int(href.split("page=")[-1])
        return max_pages

    # <a class="page-link">6</a>
    # this is how it looks when on last page, and also when you keep going
    last_page_text = pages_list[-1].text().strip()
    if last_page_text.isdigit():
        return int(last_page_text)

    return -1


# }


def filter_search(html: LexborHTMLParser, search_term: str) -> None:  # {
    # tag containing data
    filmData_container = "div.flw-item"
    a_tag = ".film-name a"
    title_attr = "title"

    query = search_term.lower()

    # collect matches
    loose_matches = []
    strict_matches = []
    is_single_word = len(query.split()) == 1

    for film in html.css(filmData_container):
        link = film.css_first(a_tag)
        if not link:
            continue

        title = link.attributes.get(title_attr, "").strip().lower()

        if query in title:  # {
            loose_matches.append(film)

            if is_single_word and title == query:
                strict_matches.append(film)
        # }

    # decide which group to keep
    keep = strict_matches if strict_matches else loose_matches

    # remove everything not in chosen group
    for film in html.css(filmData_container):
        if film not in keep:
            film.decompose()


# }


def Search(
    crawler: BlockingClient, query: str, page: int = 1, cast: bool = False
) -> tuple:  # {
    # fetch html
    headers = {"Referer": BASE}
    query = query.strip().replace(" ", "-")

    if cast:
        url = f"{BASE}{CAST}{query}{PAGE}{page}"
    else:
        url = f"{BASE}{SEARCH}{query}{PAGE}{page}"

    # court block bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plugin the parser
    parser = LexborHTMLParser(html)

    # filter film list
    results = films_list(parser)

    # strict searching, considering the term as a single word
    # if strict:
    #     search_term = query.replace("-", " ")
    #     filter_search(results, search_term)

    # removes all tabs, spaces etc for better token management
    results = _clean_html(results)

    # filter pagination data
    max_pages = page_count(parser)

    return max_pages, results


# }

if __name__ == "__main__":  # {
    # search term input
    query = ""
    _quit_term = "/q"
    print(f"Quit using {_quit_term}")
    while not query:
        query = input("Search: ").strip().replace(" ", "-")
        if query == _quit_term:
            print("Bye")
            exit()

    spider = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])
    maxpages, results = Search(spider, query, cast=True)

    if results is not None:
        print(f"max_pages: {maxpages}")
        with open("index.html", "w", encoding="utf-8") as f:
            f.write(results)
        print("Success! Filtered content saved.")
    else:
        print("Could not find that specific div. Check if the class names are correct.")
# }
