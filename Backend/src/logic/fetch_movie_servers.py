from os import getenv

from dotenv import load_dotenv
from rnet import BlockingClient, Impersonate
from selectolax.lexbor import LexborHTMLParser

from src.helpers import _court_block, _servers_list

load_dotenv()

BASE = getenv("BASE")
AJAX = getenv("AJAX")
MOVIE_SERVERS = getenv("MOVIE_SERVERS")
# MOVIE_SERVERS_HD2D = getenv("MOVIE_SERVERS_HD2D")


def movie_servers(crawler: BlockingClient, movie_id: str | int) -> str:  # {
    # tag containing the data
    list_container = "ul.nav"

    headers = {
        "Referer": BASE,
        "X-Requested-With": "XMLHttpRequest",
    }

    # if "hd" in BASE:
    # url = f"{BASE}{AJAX}{MOVIE_SERVERS_HD2D}{movie_id}"
    # else:
    url = f"{BASE}{AJAX}{MOVIE_SERVERS}{movie_id}"

    # blocked by court bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plug in the parser
    parser = LexborHTMLParser(html)

    # filter for list
    server_list = _servers_list(parser, list_container)

    return server_list


# }

if __name__ == "__main__":  # {
    # search term input
    # id = ""
    # _quit_term = "/q"
    # print(f"Quit using {_quit_term}")
    # while not id:
    #     id = input("movie_id: ").strip()
    #     if id == _quit_term:
    #         print("Bye")
    #         exit()

    id = 135073
    spider = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])
    html = movie_servers(spider, id)
    if html is not None:
        with open("filtered.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Success! Filtered content saved.")
    else:
        print("Could not find that specific div. Check if the class names are correct.")
# }
