from re import sub


def _clean_html(content: str) -> str:  # {
    if content:
        # cleaning html format
        clean_html = sub(r"\s+", " ", content.html).strip()
        return clean_html
    return ""


# }
