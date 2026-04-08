from selectolax.lexbor import LexborHTMLParser


def search_results_json(html: str) -> list:  # {
    """returns a list of search results with {id, quality, type, title, poster}"""
    # tag containing the data
    mtv_container = "div.flw-item"

    vid_quality_container = "div.pick.film-poster-quality"

    poster_container = "img.film-poster-img"  # for title & poster_img
    poster_image_attr = "data-src"
    mtv_name_attr = "title"

    mtv_id_container = "a.film-poster-ahref"
    mtv_id_attr = "href"

    mtv_type_container = "span.fdi-type"

    # create tree
    parser = LexborHTMLParser(html)

    search_results = []

    for mtv in parser.css(mtv_container):
        # quality
        mtv_quality_node = mtv.css_first(vid_quality_container)
        mtv_quality = ""
        if mtv_quality_node:
            mtv_quality = mtv_quality_node.text().strip()

        # poster
        mtv_poster_node = mtv.css_first(poster_container)
        missing_poster = "https://theposterdb.com/images/defaults/missing_poster.jpg"
        mtv_poster = mtv_poster_node.attributes.get(poster_image_attr, missing_poster)

        # name
        mtv_name = mtv_poster_node.attributes.get(mtv_name_attr, "")

        # type
        mtv_type_node = mtv.css_first(mtv_type_container)
        mtv_type = mtv_type_node.text().strip()

        # id
        mtv_id_node = mtv.css_first(mtv_id_container)
        mtv_id = mtv_id_node.attributes.get(mtv_id_attr).split("-")[-1]

        if mtv_id:
            item = {
                "mtv_id": mtv_id,
                "mtv_quality": mtv_quality,
                "mtv_type": mtv_type,
                "mtv_title": mtv_name,
                "mtv_poster": mtv_poster,
            }
            search_results.append(item)

    return search_results


# }

if __name__ == "__main__":  # {
    filename = input("file_name: ").strip()

    with open(filename, "r", encoding="utf-8") as f:
        html_content = f.read()

    data = search_results_json(html_content)

    if data:
        print("Data:", data)
    else:
        print("Data:", {})
# }
