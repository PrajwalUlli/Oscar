from selectolax.lexbor import LexborHTMLParser


def seasons_list(html: str) -> list:  # {
    """returns a list of seasons with {id, ss_num}"""
    # tag containing the data
    season_container = "a.ss-item"
    season_id_attr = "data-id"

    # create tree
    parser = LexborHTMLParser(html)

    seasons_list = []

    # assuming we will have seasons laid out serially
    for season in parser.css(season_container):
        season_id = season.attributes.get(season_id_attr, -1)
        season_no = season.text().strip().split()[-1]

        if season_id:
            item = {"ss_id": season_id, "ss_no": season_no}
            seasons_list.append(item)

    return seasons_list


# }

if __name__ == "__main__":  # {
    filename = input("file_name: ").strip()

    with open(filename, "r", encoding="utf-8") as f:
        html_content = f.read()

    data = seasons_json(html_content)

    if data:
        print("Data:", data)
    else:
        print("Data:", {})
# }
