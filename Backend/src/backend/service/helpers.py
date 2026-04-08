from typing import List

from rnet import BlockingClient

from src.backend.models import EpObj, MTVObj, TVObj
from src.logic import Details, episodes_list, seasons_list, tv_episodes, tv_seasons


def _validate_MTVObj(item) -> MTVObj:  # {
    if isinstance(item, dict):
        return MTVObj(**item)
    # ORM
    return MTVObj.model_validate(item)


# }


def _validate_TVObj(item) -> TVObj:  # {
    if isinstance(item, dict):
        return TVObj(**item)
    # ORM
    return TVObj.model_validate(item)


# }


def _validate_EpObj(item) -> EpObj:  # {
    if isinstance(item, dict):
        return EpObj(**item)
    # ORM
    return EpObj.model_validate(item)


# }


def _add_details(crawler: BlockingClient, data: MTVObj) -> MTVObj:  # {
    details = Details(crawler, data.mtv_id, data.mtv_type)
    updated_data = data.model_copy(
        update={
            "mtv_year": details.get("year", 0),
            "mtv_runtime": details.get("runtime", 0),
            "mtv_description": details.get("desc", ""),
            "mtv_cover": details.get("cover", ""),
        }
    )
    return updated_data


# }


def _fetch_details(
    crawler: BlockingClient, mtv_id: str | int, username: str
) -> MTVObj:  # {
    details = Details(crawler, mtv_id)
    return MTVObj(
        mtv_id=int(mtv_id),
        mtv_title=details.get("title", ""),
        mtv_type=details.get("type", ""),
        mtv_quality=details.get("quality", ""),
        mtv_poster=details.get("poster", ""),
        mtv_cover=details.get("cover", ""),
        mtv_year=int(details.get("year", 0)),
        mtv_runtime=int(details.get("runtime", 0)),
        mtv_description=details.get("desc", ""),
        mtv_recommended=username,
    )


# }


def _get_seasons(crawler: BlockingClient, tv_id: int) -> List:  # {
    html = None
    max_retries = 5
    attempt = 0

    while html is None and attempt < max_retries:
        html = tv_seasons(crawler, tv_id)
        attempt += 1
    seasons = seasons_list(html)

    return seasons


# }


def _get_episodes(crawler: BlockingClient, ss_id: int) -> List:  # {
    html = None
    max_retries = 5
    attempt = 0

    while html is None and attempt < max_retries:
        html = tv_episodes(crawler, ss_id)
        attempt += 1
    episodes = episodes_list(html)

    return episodes


# }
