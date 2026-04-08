from rnet import BlockingClient
from sqlalchemy.orm import Session

from src.backend.repos import EpisodesRepository, MovieRepository
from src.logic import (
    ep_servers,
    episode_servers,
    get_media_link,
    movie_servers,
    servers,
)

from .save_service import SaveService


class MediaService:  # {
    def __init__(self, session: Session):
        self.session = session

    def _get_servers(self, crawler: BlockingClient, mtv_id: int):
        # fetch html of movie servers
        html = movie_servers(crawler, mtv_id)

        # servers
        servers_list = servers(html)

        return servers_list

    def _get_ep_servers(self, crawler: BlockingClient, ep_id: int):
        # fetch html of episode servers
        html = episode_servers(crawler, ep_id)

        # servers
        servers_list = ep_servers(html)

        return servers_list

    def get_movie_media(self, crawler: BlockingClient, mtv_id: int):
        # if exists use it to fetch link
        servers_list = MovieRepository(self.session).get_by_id(mtv_id)
        if servers_list:
            for target in ["upcloud", "vidcloud"]:
                data = None
                for server in servers_list:
                    if server.split(".")[0].lower() == target:
                        data = get_media_link(crawler, server.split(".")[1])
                        break
                if data[0]:
                    return target, data
            return "", ["", [], ""]

        # get list of available servers
        servers_list = self._get_servers(crawler, mtv_id)

        # save to movies table
        SaveService(self.session).add_movie_servers(mtv_id, servers_list)

        for target in ["upcloud", "vidcloud"]:
            data = None
            for server in servers_list:
                if server.get("server_name", "").lower() == target:
                    sid = server.get("sid", -1)
                    data = get_media_link(crawler, sid)
                    break
            if data[0]:
                return target, data
        return "", ["", [], ""]

    def get_episode_media(self, crawler: BlockingClient, ep_id: int):
        # if exists use it to fetch link
        existing_record = EpisodesRepository(self.session).get_by_epid(ep_id)
        servers_list = [
            existing_record.server1,
            existing_record.server2,
            existing_record.server3,
        ]
        if any(servers_list):
            for target in ["upcloud", "vidcloud"]:
                data = None
                for server in servers_list:
                    if server.split(".")[0].lower() == target:
                        sid = server.split(".")[1]
                        data = get_media_link(crawler, sid)
                        break
                if data[0]:
                    return target, data
            return "", ["", [], ""]

        # get list of available servers
        servers_list = self._get_ep_servers(crawler, ep_id)

        # save to movies table
        SaveService(self.session).add_episode_servers(ep_id, servers_list)

        for target in ["upcloud", "vidcloud"]:
            data = None
            for server in servers_list:
                if server.get("server_name", "").lower() == target:
                    sid = server.get("sid", -1)
                    if sid:
                        data = get_media_link(crawler, sid)
                        break
            if data[0]:
                return target, data
        return "", ["", [], ""]


# }

# def get_movie_media(self, crawler: BlockingClient, mtv_id: int, server_name: str):
#     # if exists use it to fetch link
#     servers_list = MovieRepository(self.session).get_by_id(mtv_id)
#     if servers_list:
#         for server in servers_list:
#             if server.split(".")[0].lower() == server_name:
#                 link = get_media_link(crawler, server.split(".")[1])
#                 return link
#         return ["", [], ""]

#     # get list of available servers
#     servers_list = self._get_servers(crawler, mtv_id)

#     # save to movies table
#     SaveService(self.session).add_movie_servers(mtv_id, servers_list)

#     for server in servers_list:
#         if server.get("server_name", "").lower() == server_name:
#             sid = server.get("sid", -1)

#     # get media link
#     data = get_media_link(crawler, sid)

#     return data
#
# -----------------------------------------------------------------------------------
#
# def get_episode_media(self, crawler: BlockingClient, ep_id: int, server_name: str):
#     # if exists use it to fetch link
#     existing_record = EpisodesRepository(self.session).get_by_epid(ep_id)
#     servers_list = [
#         existing_record.server1,
#         existing_record.server2,
#         existing_record.server3,
#     ]
#     if any(servers_list):
#         for server in servers_list:
#             if server.split(".")[0].lower() == server_name:
#                 sid = server.split(".")[1]
#                 link = get_media_link(crawler, sid)
#                 return link
#         return ["", [], ""]

#     # get list of available servers
#     servers_list = self._get_ep_servers(crawler, ep_id)

#     # save to movies table
#     SaveService(self.session).add_episode_servers(ep_id, servers_list)

#     for server in servers_list:
#         if server.get("server_name", "").lower() == server_name:
#             sid = server.get("sid", -1)

#     # get media link
#     if sid:
#         data = get_media_link(crawler, sid)
#         return data

#     return {"data": {"stream": "", "subs": [], "referer": ""}}
