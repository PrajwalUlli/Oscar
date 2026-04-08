from selectolax.lexbor import LexborHTMLParser


def server_id(html: str, server_name: str) -> str:  # {
    """returns id nnumber for the server"""
    # tag containing the data
    link_container = "a.nav-link.link-item"
    server_name_attr = "title"
    server_id_attr = "data-linkid"

    # create tree
    parser = LexborHTMLParser(html)

    # fetch id
    for node in parser.css(link_container):
        filter_server = node.attributes.get(server_name_attr, "")
        if filter_server.lower() == server_name.lower():
            return node.attributes.get(server_id_attr)

    return "Oops! sever not found."


# }


def server_id(html: str, server_name: str) -> str:  # {
    """returns id nnumber for the server"""
    # tag containing the data
    link_container = "a.nav-link.link-item"
    server_name_attr = "title"
    server_id_attr = "data-linkid"

    # create tree
    parser = LexborHTMLParser(html)

    # fetch id
    for node in parser.css(link_container):
        filter_server = node.attributes.get(server_name_attr, "")
        if filter_server.lower() == server_name.lower():
            return node.attributes.get(server_id_attr)

    return "Oops! sever not found."


if __name__ == "__main__":  # {
    filename = input("file_name: ").strip()

    with open(filename, "r", encoding="utf-8") as f:
        html_content = f.read()

    server = input("server_name: ").strip()

    dataid = server_id(html_content, server)

    if dataid:
        print("Data ID:", dataid)
    else:
        print("Server not found")
# }
