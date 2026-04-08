from os import getenv
from re import search
from urllib.parse import urlparse

from dotenv import load_dotenv
from rnet import BlockingClient, Impersonate
from selectolax.lexbor import LexborHTMLParser

from src.helpers import _court_block

load_dotenv()

BASE = getenv("BASE")
MOVIE = getenv("WATCH_MOVIE")
TV = getenv("WATCH_TV")


def fetch_runtime(parser: LexborHTMLParser) -> int:  # {
    # tag containing data
    stats_container = "div.stats span.item"
    stats_container2 = "div.row-line"

    runtime = 0
    # spans list
    stats_spans = parser.css(stats_container)
    for span in stats_spans:
        if "min" in span.text():
            duration = int((span.text().strip()).split()[0])
            runtime = duration
    # h2D
    if runtime == 0:
        stats_spans = parser.css(stats_container2)
        for span in stats_spans:
            if "Duration" in span.text():
                duration = span.text().strip().split(":")[1]
                number = duration.strip().split()[0]
                runtime = number

    runtime = 0 if runtime == "N/A" else runtime

    return runtime


# }


def fetch_year(parser: LexborHTMLParser) -> int:  # {
    # tag containing data
    date_container = "div.elements div.row-line"
    date_element = "span.type"

    elements = parser.css(date_container)

    for element in elements:
        type_span = element.css_first(date_element)
        if type_span and "Released:" in type_span.text():
            year = int(element.text(deep=False).strip().split("-")[0])
            return year
    return 0


# }


def fetch_desc(
    parser: LexborHTMLParser, crawler: BlockingClient, url: str, headers: dict
) -> str:  # {
    # tag containing data
    desc_container = "div.description"

    desc = parser.css_first(desc_container)
    if desc is not None:
        desc = desc.text().strip()
    else:
        html = _court_block(crawler, url, headers)
        parser = LexborHTMLParser(html)
        desc = parser.css_first(desc_container).text().strip()

    return desc


# }


def fetch_title(parser: LexborHTMLParser) -> str:  # {
    # tag containing data
    title_container = "h2.heading-name a"

    title = parser.css_first(title_container).text().strip()

    return title


# }


def fetch_poster(parser: LexborHTMLParser) -> str:  # {
    # tag containing data
    poster_container = "img.film-poster-img"

    poster = parser.css_first(poster_container).attributes.get("src", "").strip()

    return poster


# }


def fetch_cover(parser: LexborHTMLParser) -> str:  # {
    selectors = ("div.w_b-cover", "div.cover_follow")

    cover_attr = ""
    for selector in selectors:
        tag = parser.css_first(selector)
        if tag:
            cover_attr = tag.attributes.get("style", "")

    cover = search(r"url\(['\"]?(.*?)['\"]?\)", cover_attr)

    return cover.group(1) if cover else ""


# }


def fetch_type(parser: LexborHTMLParser) -> str:  # {
    # tag containing data
    type_container = 'meta[property="og:url"]'

    url = parser.css_first(type_container).attributes.get("content", "")
    path = urlparse(url).path.strip("/")
    type = path.split("/")[0] if path else ""

    return type


# }


def fetch_quality(parser: LexborHTMLParser) -> str:  # {
    # tag containing data
    quality_container = "button.btn-quality"

    quality = parser.css_first(quality_container).text().strip()

    return quality


# }


def Details(crawler: BlockingClient, id: int, type: str = "movie") -> dict:  # {
    headers = {"Referer": BASE}

    # type based url build
    # if type.lower() == "movie":
    #     url = f"{BASE}{MOVIE}{id}"
    # elif type.lower() == "tv":
    #     url = f"{BASE}{TV}{id}"
    # else:
    #     return {}

    if type.lower() == "tv":
        url = f"{BASE}{TV}{id}"
    else:
        url = f"{BASE}{MOVIE}{id}"

    # court block bypass, keep refreshing
    html = _court_block(crawler, url, headers)

    # plugin the parser
    parser = LexborHTMLParser(html)

    return {
        "year": fetch_year(parser),
        "runtime": fetch_runtime(parser),
        "desc": fetch_desc(parser, crawler, url, headers),
        "title": fetch_title(parser),
        "quality": fetch_quality(parser),
        "cover": fetch_cover(parser),
        "poster": fetch_poster(parser),
        "type": fetch_type(parser),
    }


# }


if __name__ == "__main__":  # {
    spider = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])
    # mov = Details(spider, 16572, "movie")
    tv = Details(spider, 12492, "movie")

    print(tv)
# }
