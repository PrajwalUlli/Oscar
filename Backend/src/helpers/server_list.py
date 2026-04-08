from selectolax.lexbor import LexborHTMLParser

from src.helpers.clean_html import _clean_html


def _servers_list(parser: LexborHTMLParser, container: str) -> str:  # {
    # fetch list container
    film_list = parser.css_first(container)
    if film_list is None:
        print(f"Could not find {container}")
        return

    all_results = _clean_html(film_list)

    return all_results


# }
