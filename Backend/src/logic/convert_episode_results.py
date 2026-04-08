from selectolax.lexbor import LexborHTMLParser


def episodes_list(html: str) -> list:  # {
    """returns a list of episodes with {id, title, ep_num}"""
    # tag containing the data
    episode_container = "a.eps-item"
    episode_id_attr = "data-id"
    episode_title_attr = "title"

    # create tree
    parser = LexborHTMLParser(html)

    episodes_list = []

    for episode in parser.css(episode_container):
        ep_id = episode.attributes.get(episode_id_attr, -1)
        ep_title = episode.attributes.get(episode_title_attr, "").split(":", 1)

        # filter for name, and number
        ep_name = ep_title[-1].strip() or "Empty"
        ep_no = ep_title[0].strip().split()[1]

        if ep_id:
            item = {"ep_id": ep_id, "ep_no": ep_no, "ep_name": ep_name}
            episodes_list.append(item)

    return episodes_list


# }

if __name__ == "__main__":  # {
    filename = input("file_name: ").strip()

    with open(filename, "r", encoding="utf-8") as f:
        html_content = f.read()

    data = episodes_list(html_content)

    if data:
        print("Data:", data)
    else:
        print("Data:", {})
# }
