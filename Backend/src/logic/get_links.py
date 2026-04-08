from json import loads
from os import getenv
from typing import List

from dotenv import load_dotenv
from rnet import BlockingClient, Impersonate
from selectolax.lexbor import LexborHTMLParser

from src.helpers import _court_block

from .get_m3u8 import decrypt_stream
from .get_qualities import get_qualities_dict

load_dotenv()

BASE = getenv("BASE")
AJAX = getenv("AJAX")
E_LINK = getenv("ENCRYPTED_LINK")
DE_LINK = getenv("DECRYPTED_LINK")


def _fetch_link(data) -> str:
    return (data.get("sources"))[0].get("file")


def decrypted_link(crawler: BlockingClient, stream_link: str) -> str:  # {
    """returns a json structure with decrypted stream url and subtitle files links"""
    headers = {"User-Agent": "Mozilla/5.0", "referer": BASE}

    url = f"{DE_LINK}{stream_link}"
    # print(f">>>>>>>>>>>>>>>>> {url}")

    json = crawler.get(url, headers=headers).json()

    # return only decrypted link
    return _fetch_link(json)


# }


def encrypted_link(crawler: BlockingClient, server_id: str | int) -> str:  # {
    """returns the encrypted link"""
    # tag containing the data
    json_container = "body"

    headers = {
        "Referer": BASE,
        "X-Requested-With": "XMLHttpRequest",
    }
    url = f"{BASE}{AJAX}{E_LINK}{server_id}"

    # blocked by court bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plug in the parser
    parser = LexborHTMLParser(html)

    json_data = parser.css_first(json_container).text()
    json_data = loads(json_data)

    return json_data.get("link")


# }


def get_media_link(crawler: BlockingClient, server_id: int) -> List:  # {
    e_link = encrypted_link(crawler, server_id)
    m3u8_url, subs, referer, err = decrypt_stream(e_link)
    if err:
        return ["", [], ""]
    else:
        link = m3u8_url
        qualities = get_qualities_dict(m3u8_url)
        if qualities:
            best_quality = max(qualities)
            link = qualities[best_quality]
        data = [link, subs, referer]
        return data


# }

if __name__ == "__main__":  # {
    # search term input
    id = ""
    _quit_term = "/q"
    print(f"Quit using {_quit_term}")
    while not id:
        id = input("server_id: ").strip()
        if id == _quit_term:
            print("Bye")
            exit()

    id = "12233608"
    spider = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])

    de_link = get_media_link(spider, id)
    # e_link = encrypted_link(spider, id)
    # de_link = decrypted_link(spider, e_link)

    print(de_link)
    # if de_link is not None:
    #     print(de_link)
    # else:
    #     print("Could not find that specific div. Check if the class names are correct.")
# }
