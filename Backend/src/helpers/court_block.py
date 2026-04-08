from rnet import BlockingClient


def _court_block(crawler: BlockingClient, url: str, headers: dict) -> str:  # {
    # blocked by court, keep refreshing
    while True:
        response = crawler.get(url, headers=headers, allow_redirects=True)
        html = response.text()
        if "airtel" not in html:
            break
    return html


# }
