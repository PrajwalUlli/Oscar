import axios from "axios";

const api = axios.create({
  baseURL: "http://192.168.0.100:5678/mtv",
  timeout: 15000,
});

export const searchMovies = async ({ query, mode, cast = false, page = 1 }) => {
  if (!query) return { data: [] };

  if (mode === "scraper") {
    const response = await api.get("/search/scraper", {
      params: { q: query, cast, page },
    });
    return response.data;
  }

  if (mode === "database") {
    const response = await api.get("/search/db", {
      params: { q: query },
    });
    return response.data;
  }

  return { data: [] };
};

export const fetchCardDetails = async ({ card }) => {
  const response = await api.post("/save/details", card);
  return response.data;
};

export const fetchTvSeasons = async (mtvId) => {
  const response = await api.get("/save/tv", {
    params: { mtv_id: mtvId },
  });
  return response.data;
};

export const fetchFavDb = async () => {
  const response = await api.get("/search/db/fav");
  return response.data;
};

export const favIt = async (mtvId) => {
  const response = await api.post(`/edit/favit/${mtvId}`);
  return response.data;
};

export const shareUpload = async (ids) => {
  const response = await api.post("/share/upload", ids);
  return response.data;
};

export const searchRecomm = async (query) => {
  const response = await api.get("/search/db/recomm", { params: { q: query } });
  return response.data;
};

export const shareFetch = async (key) => {
  const response = await api.get(`/share/fetch/${key}`);
  return response.data;
};

export const downloadItem = async ({ mtv_id, mtv_title, mtv_type }) => {
  const response = await api.post("/download", { mtv_id, mtv_title, mtv_type });
  return response.data;
};

export const pollDownloadProgress = async (progressId) => {
  const response = await api.get(`/download/progress/${progressId}`);
  return response.data;
};

export const fetchEpisodes = async (seasonId) => {
  const response = await api.get("/save/episodes", {
    params: { ss_id: seasonId },
  });
  return response.data;
};
