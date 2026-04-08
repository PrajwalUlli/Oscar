from typing import Dict, List

from rnet import BlockingClient
from sqlalchemy.orm import Session

from src.backend.models import MTVObj
from src.backend.repos import (
    EpisodesRepository,
    MovieRepository,
    MTVRepository,
    TVRepository,
)

from .helpers import (
    _add_details,
    _get_episodes,
    _get_seasons,
    _validate_EpObj,
    _validate_MTVObj,
    _validate_TVObj,
)


class SaveService:  # {
    def __init__(self, session: Session):
        self.session = session

    def add_record(self, crawler: BlockingClient, data: MTVObj, isFetch: bool) -> List:
        mtv_repo = MTVRepository(self.session)

        # verify if already exists
        existing_record = mtv_repo.get_by_id(data.mtv_id)
        if existing_record:
            return [_validate_MTVObj(existing_record)]

        if isFetch:
            # add missing details data to the data_obj
            updated_data = _add_details(crawler, data)
            data = updated_data

        # save to table
        new_item = mtv_repo.add_mtv_record(data)

        return [_validate_MTVObj(new_item)]

    def add_seasons(self, crawler: BlockingClient, mtv_id: int) -> List:
        tv_repo = TVRepository(self.session)

        # get seasons List
        seasons_list = _get_seasons(crawler, mtv_id)

        table_seasons_list = []
        for season in seasons_list:
            existing_record = tv_repo.get_by_id(mtv_id, season.get("ss_id", ""))
            if existing_record:
                table_seasons_list.append(_validate_TVObj(existing_record))
                continue

            new_item = tv_repo.add_season_record(
                mtv_id, season.get("ss_id", ""), season.get("ss_no", "")
            )

            table_seasons_list.append(_validate_TVObj(new_item))

        return table_seasons_list

    def add_episodes(self, crawler: BlockingClient, ss_id: int) -> List:
        ep_repo = EpisodesRepository(self.session)

        # get episodes List
        episodes_list = _get_episodes(crawler, ss_id)

        table_episodes_list = []
        for episode in episodes_list:
            existing_record = ep_repo.get_by_id(ss_id, episode.get("ep_id", ""))
            if existing_record:
                table_episodes_list.append(_validate_EpObj(existing_record))
                continue

            new_item = ep_repo.add_episode_record(
                ss_id,
                episode.get("ep_id", -1),
                episode.get("ep_no", ""),
                episode.get("ep_name", ""),
            )

            table_episodes_list.append(_validate_EpObj(new_item))

        return table_episodes_list

    def add_movie_servers(self, mtv_id: int, servers: List[Dict]) -> None:
        movie_repo = MovieRepository(self.session)

        server1 = f"{servers[0].get('server_name', '')}.{servers[0].get('sid', -1)}"
        server2 = f"{servers[1].get('server_name', '')}.{servers[1].get('sid', -1)}"
        # server3 = f"{servers[2].get('server_name', '')}.{servers[2].get('sid', -1)}"
        server3 = ""

        movie_repo.add_movie_record(mtv_id, server1, server2, server3)

    def add_episode_servers(self, ep_id: int, servers: List[Dict]) -> None:
        movie_repo = EpisodesRepository(self.session)

        server1 = f"{servers[0].get('server_name', '')}.{servers[0].get('sid', -1)}"
        server2 = f"{servers[1].get('server_name', '')}.{servers[1].get('sid', -1)}"
        # server3 = f"{servers[2].get('server_name', '')}.{servers[2].get('sid', -1)}"
        server3 = ""

        movie_repo.add_episode_servers(ep_id, server1, server2, server3)


# }
