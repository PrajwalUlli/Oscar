import re
from urllib.parse import urljoin

import requests


def get_qualities_dict(m3u8_url):
    headers = {"User-Agent": "Mozilla/5.0", "referer": "https://streameeeeee.site/"}

    response = requests.get(m3u8_url, headers=headers)
    # response.raise_for_status()
    if not response.text:
        return {}

    lines = response.text.splitlines()

    qualities = {}
    current_height = None
    is_variant = False

    for line in lines:
        line = line.strip()

        if line.startswith("#EXT-X-STREAM-INF:"):
            is_variant = True
            current_height = None

            # Extract resolution height
            res_match = re.search(r"RESOLUTION=(\d+)x(\d+)", line)
            if res_match:
                current_height = int(res_match.group(2))

            continue

        if line.startswith("#"):
            continue

        if is_variant and line:
            is_variant = False
            resolved_url = urljoin(m3u8_url, line)

            # Only add if resolution found
            if current_height:
                qualities[current_height] = resolved_url

    # Sort dictionary by height descending
    return dict(sorted(qualities.items(), reverse=True))


if __name__ == "__main__":
    m3u8_link = input("Enter m3u8 URL: ").strip()

    qualities = get_qualities_dict(m3u8_link)

    if not qualities:
        print("No variant qualities found (may be single stream).")
    else:
        print("\nAvailable qualities dictionary:\n")
        print(qualities)

        best_quality = max(qualities)
        print("\nBest quality selected:")
        print(f"{best_quality}p -> {qualities[best_quality]}")
