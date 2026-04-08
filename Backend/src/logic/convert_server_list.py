from selectolax.lexbor import LexborHTMLParser


def servers(html: str) -> list:  # {
    """returns id number for the server"""
    # tag containing the data
    link_container = "a.nav-link.link-item"
    server_name_attr = "title"
    server_id_attr = "data-linkid"
    server_id_attr2 = "data-id"

    # create tree
    parser = LexborHTMLParser(html)

    servers_list = []

    for node in parser.css(link_container):
        server_name = node.attributes.get(server_name_attr, "").lower()
        sid = node.attributes.get(server_id_attr)

        if sid is None:
            sid = node.attributes.get(server_id_attr2)
            server_name = server_name.split()[-1]

        if sid:
            item = {"server_name": server_name, "sid": sid}
            servers_list.append(item)

    return servers_list


# }


def ep_servers(html: str) -> list:  # {
    """returns id nnumber for the server"""
    # tag containing the data
    link_container = "a.nav-link.link-item"
    # server_name_attr = "title"
    server_id_attr = "data-id"

    # create tree
    parser = LexborHTMLParser(html)

    servers_list = []

    for node in parser.css(link_container):
        server_name = node.text().strip()
        sid = node.attributes.get(server_id_attr)

        if sid:
            item = {"server_name": server_name, "sid": sid}
            servers_list.append(item)

    return servers_list


# }


if __name__ == "__main__":  # {
    filename = input("file_name: ").strip()

    with open(filename, "r", encoding="utf-8") as f:
        html_content = f.read()

    data = servers(html_content)

    if data:
        print("Data:", data)
    else:
        print("Data:", [])
# }
