from os import getenv

from dotenv import load_dotenv
from rnet import BlockingClient, Impersonate
from selectolax.lexbor import LexborHTMLParser

from src.helpers import _clean_html, _court_block, _servers_list

load_dotenv()

BASE = getenv("BASE")
AJAX = getenv("AJAX")
SEASONS = getenv("TV_SEASONS")
EPISODES = getenv("TV_EPISODES")
SERVERS = getenv("EPISODE_SERVERS")


def episode_servers(crawler: BlockingClient, episode_id: str | int) -> str:  # {
    # tag containing the data
    list_container = "ul.nav"

    headers = {
        "Referer": BASE,
        "X-Requested-With": "XMLHttpRequest",
    }
    url = f"{BASE}{AJAX}{SERVERS}{episode_id}"

    # blocked by court bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plug in the parser
    parser = LexborHTMLParser(html)

    # filter for list
    server_list = _servers_list(parser, list_container)

    return server_list


# }


def tv_episodes(crawler: BlockingClient, season_id: str | int) -> str:  # {
    # tag containing the data
    list_container = "ul.nav"

    headers = {
        "Referer": BASE,
        "X-Requested-With": "XMLHttpRequest",
    }
    url = f"{BASE}{AJAX}{EPISODES}{season_id}"

    # blocked by court bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plug in the parser
    parser = LexborHTMLParser(html)

    # filter for list
    episodes_list = parser.css_first(list_container)
    if episodes_list is None:
        print(f"Could not find {list_container}")
        return

    cleaned = _clean_html(episodes_list)

    return cleaned


# }


def tv_seasons(crawler: BlockingClient, tv_id: str | int) -> str:  # {
    # tag containing the data
    list_container = "div.dropdown-menu.dropdown-menu-new"

    headers = {
        "Referer": BASE,
        "X-Requested-With": "XMLHttpRequest",
    }
    url = f"{BASE}{AJAX}{SEASONS}{tv_id}"

    # blocked by court bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plug in the parser
    parser = LexborHTMLParser(html)

    # filter for list
    seasons_list = parser.css_first(list_container)
    if seasons_list is None:
        print(f"Could not find {list_container}")
        return

    cleaned = _clean_html(seasons_list)

    return cleaned


# }


if __name__ == "__main__":  # {
    # search term input
    # id = ""
    # _quit_term = "/q"
    # print(f"Quit using {_quit_term}")
    # while not id:
    #     id = input("tv_id: ").strip()
    #     if id == _quit_term:
    #         print("Bye")
    #         exit()
    id = 67949  # mtvid
    id = 87304  # seasonid
    id = 1503598  # epid

    spider = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])

    # html = tv_seasons(spider, id)
    # html = tv_episodes(spider, id)
    html = episode_servers(spider, id)

    if html is not None:
        with open("filtered.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Success! Filtered content saved.")
    else:
        print("Could not find that specific div. Check if the class names are correct.")
# }
