import { useState, useCallback, useRef, useEffect } from "react";
import Navbar from "./components/Navbar";
import Sprinkles from "./components/Sprinkles";
import ResultsView from "./components/ResultsView";
import MtvView from "./components/MtvView";
import {
  searchMovies,
  fetchCardDetails,
  fetchTvSeasons,
  fetchEpisodes,
  fetchFavDb,
  shareFetch,
  searchRecomm,
  downloadItem,
  pollDownloadProgress,
} from "./services/api";
import backArrow from "./assets/backarrow.svg";
import downloadIcon from "./assets/download.svg";

function applyStrictFilter(items, query) {
  const q = query.toLowerCase();
  const isSingleWord = !q.includes(" ");
  const looseMatches = [];
  const strictMatches = [];

  for (const item of items) {
    const title = (item.mtv_title ?? "").toLowerCase();
    if (title.includes(q)) {
      looseMatches.push(item);
      if (isSingleWord && title === q) strictMatches.push(item);
    }
  }

  return strictMatches.length > 0 ? strictMatches : looseMatches;
}

function App() {
  const [mode, setMode] = useState(false); // false = Scraper, true = Database
  const [castEnabled, setCastEnabled] = useState(false);
  const [strictEnabled, setStrictEnabled] = useState(false);
  const [shareEnabled, setShareEnabled] = useState(false);

  const [rawResults, setRawResults] = useState(null);
  const [results, setResults] = useState(null);
  const [lastQuery, setLastQuery] = useState("");
  const [liveQuery, setLiveQuery] = useState("");
  const [searchError, setSearchError] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [maxPages, setMaxPages] = useState(1);
  const [pageLoading, setPageLoading] = useState(false);
  const [modeLoading, setModeLoading] = useState(false);

  const [selectedDetails, setSelectedDetails] = useState(null);
  const [selectedSeasons, setSelectedSeasons] = useState(null);
  const [episodesBySeason, setEpisodesBySeason] = useState({});
  const [detailsLoading, setDetailsLoading] = useState(false);
  const [detailsError, setDetailsError] = useState(null);

  const tvDownloadTriggerRef = useRef(null);
  const currentModeRef = useRef(false);
  const lastCastRef = useRef(false);
  const detailRequestId = useRef(0);
  const searchRequestId = useRef(0);
  const paginationToken = useRef(0);
  const resultsCache = useRef({ scraper: {}, database: {} });
  const liveSearchTimer = useRef(null);
  const prevLiveQuery = useRef(liveQuery);

  // ── Persistent download queues (survive refresh) ──────────
  const loadQueue = (key) => {
    try {
      return JSON.parse(localStorage.getItem(key)) ?? {};
    } catch {
      return {};
    }
  };

  // Download queue: mtv_id → { progressId, progress, status }
  const [downloadQueue, setDownloadQueue] = useState(() =>
    loadQueue("mtv_downloadQueue"),
  );
  // Episode download queue: ep_id → { progressId, progress, status }
  const [episodeDownloadQueue, setEpisodeDownloadQueue] = useState(() =>
    loadQueue("mtv_episodeDownloadQueue"),
  );

  useEffect(() => {
    localStorage.setItem("mtv_downloadQueue", JSON.stringify(downloadQueue));
  }, [downloadQueue]);

  useEffect(() => {
    localStorage.setItem(
      "mtv_episodeDownloadQueue",
      JSON.stringify(episodeDownloadQueue),
    );
  }, [episodeDownloadQueue]);

  const pollIntervalRef = useRef(null);
  const epPollIntervalRef = useRef(null);

  // Poll active movie/show downloads every 3s
  useEffect(() => {
    const activeIds = Object.values(downloadQueue).filter(
      (d) => d.status !== "completed",
    );
    if (activeIds.length === 0) {
      clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = null;
      return;
    }
    if (pollIntervalRef.current) return;

    pollIntervalRef.current = setInterval(async () => {
      const updates = await Promise.allSettled(
        activeIds.map((d) => pollDownloadProgress(d.progressId)),
      );
      setDownloadQueue((prev) => {
        const next = { ...prev };
        activeIds.forEach((d, i) => {
          const result = updates[i];
          if (result.status === "fulfilled") {
            const { data } = result.value;
            next[d.mtvId] = {
              ...next[d.mtvId],
              progress: data?.progress ?? next[d.mtvId].progress,
              status: data?.status ?? next[d.mtvId].status,
            };
            if (data?.status === "completed") delete next[d.mtvId];
          }
        });
        return next;
      });
    }, 3000);

    return () => {
      clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = null;
    };
  }, [downloadQueue]);

  // Poll active episode downloads every 3s
  useEffect(() => {
    const activeEps = Object.values(episodeDownloadQueue).filter(
      (d) => d.status !== "completed",
    );
    if (activeEps.length === 0) {
      clearInterval(epPollIntervalRef.current);
      epPollIntervalRef.current = null;
      return;
    }
    if (epPollIntervalRef.current) return;

    epPollIntervalRef.current = setInterval(async () => {
      const updates = await Promise.allSettled(
        activeEps.map((d) => pollDownloadProgress(d.progressId)),
      );
      setEpisodeDownloadQueue((prev) => {
        const next = { ...prev };
        activeEps.forEach((d, i) => {
          const result = updates[i];
          if (result.status === "fulfilled") {
            const { data } = result.value;
            next[d.epId] = {
              ...next[d.epId],
              progress: data?.progress ?? next[d.epId].progress,
              status: data?.status ?? next[d.epId].status,
            };
            if (data?.status === "completed") delete next[d.epId];
          }
        });
        return next;
      });
    }, 3000);

    return () => {
      clearInterval(epPollIntervalRef.current);
      epPollIntervalRef.current = null;
    };
  }, [episodeDownloadQueue]);

  const handleDownload = useCallback(
    async (card) => {
      const { mtv_id, mtv_title, mtv_type } = card;
      if (downloadQueue[mtv_id]) return;
      try {
        const res = await downloadItem({ mtv_id, mtv_title, mtv_type });
        setDownloadQueue((prev) => ({
          ...prev,
          [mtv_id]: {
            mtvId: mtv_id,
            progressId: res.progress_id,
            progress: 0,
            status: "queued",
          },
        }));
      } catch (err) {
        console.error("Download failed:", err);
      }
    },
    [downloadQueue],
  );

  // episodes: array of ep objects, ssNo: season number string, details: the show card
  const handleEpisodeDownload = useCallback(
    async (episodes, ssNo, details) => {
      const { mtv_title } = details;
      const toQueue = episodes.filter((ep) => !episodeDownloadQueue[ep.ep_id]);
      if (toQueue.length === 0) return;

      // Fire one at a time — wait for each response before the next call
      for (const ep of toQueue) {
        try {
          const res = await downloadItem({
            mtv_id: ep.ep_id,
            mtv_title: `${mtv_title}--s${ssNo}e${ep.ep_no}`,
            mtv_type: "tv",
          });
          setEpisodeDownloadQueue((prev) => ({
            ...prev,
            [ep.ep_id]: {
              epId: ep.ep_id,
              progressId: res.progress_id,
              progress: 0,
              status: "queued",
            },
          }));
        } catch (err) {
          console.error(`Episode download failed (ep ${ep.ep_id}):`, err);
        }
      }
    },
    [episodeDownloadQueue],
  );

  const resetDetailView = useCallback(() => {
    detailRequestId.current += 1;
    paginationToken.current += 1;
    setSelectedDetails(null);
    setSelectedSeasons(null);
    setEpisodesBySeason({});
    setDetailsError(null);
    setDetailsLoading(false);
  }, []);

  const isDetailView = detailsLoading || selectedDetails !== null;

  // ArrowLeft keyboard shortcut to go back from detail view
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (!isDetailView || e.key !== "ArrowLeft") return;
      const tag = document.activeElement.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      resetDetailView();
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isDetailView, resetDetailView]);

  // Fetch initial favourites when in Database mode on mount
  useEffect(() => {
    if (mode === true) handleModeChange(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Debounced live search — only active in Database mode
  useEffect(() => {
    if (liveQuery === prevLiveQuery.current) return;
    prevLiveQuery.current = liveQuery;
    if (!currentModeRef.current) return;

    clearTimeout(liveSearchTimer.current);
    liveSearchTimer.current = setTimeout(async () => {
      const trimmed = liveQuery.trim();
      try {
        setSearchError(null);
        let data = [];
        if (trimmed) {
          if (castEnabled) {
            const response = await searchRecomm(trimmed);
            if (!currentModeRef.current) return;
            data = response?.data ?? [];
          } else {
            const response = await searchMovies({
              query: trimmed,
              mode: "database",
            });
            if (!currentModeRef.current) return;
            data = response?.data ?? [];
          }
          setLastQuery(trimmed);
        } else {
          const response = await fetchFavDb();
          if (!currentModeRef.current) return;
          data = response?.data ?? [];
          setLastQuery("*");
        }
        setRawResults(data);
        setResults(data);
      } catch (err) {
        console.error("Live search failed:", err);
      }
    }, 300);

    return () => clearTimeout(liveSearchTimer.current);
  }, [liveQuery, castEnabled]);

  // When castEnabled toggles in DB mode with an active query, re-fetch with the new mode
  useEffect(() => {
    if (!currentModeRef.current) return;
    const trimmed = liveQuery.trim();
    if (!trimmed) return;

    const run = async () => {
      try {
        setSearchError(null);
        const response = castEnabled
          ? await searchRecomm(trimmed)
          : await searchMovies({ query: trimmed, mode: "database" });
        if (!currentModeRef.current) return;
        const data = response?.data ?? [];
        setRawResults(data);
        setResults(data);
        setLastQuery(trimmed);
      } catch (err) {
        console.error("Live search (cast toggle) failed:", err);
      }
    };
    run();
  }, [castEnabled]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleLoadMore = async () => {
    const nextPage = currentPage + 1;
    if (nextPage > maxPages || pageLoading) return;

    const token = paginationToken.current;
    setPageLoading(true);

    const container = document.querySelector(".content-area");

    try {
      const response = await searchMovies({
        query: lastQuery,
        mode: currentModeRef.current ? "database" : "scraper",
        cast: castEnabled,
        page: nextPage,
      });
      if (paginationToken.current !== token) return;

      const pageData = response?.data ?? [];
      if (pageData.length) {
        setRawResults((prev) => [...(prev ?? []), ...pageData]);
        const filteredPage = strictEnabled
          ? applyStrictFilter(pageData, lastQuery)
          : pageData;
        setResults((prev) =>
          prev === null ? filteredPage : [...prev, ...filteredPage],
        );

        setTimeout(() => {
          container?.scrollBy({ top: 150, behavior: "smooth" });
        }, 100);
      }
      setCurrentPage(nextPage);
    } catch (err) {
      console.error("Load more failed:", err);
    } finally {
      if (paginationToken.current === token) setPageLoading(false);
    }
  };

  const handleSearch = async ({ query, strict, cast }) => {
    const trimmed = query?.trim();
    if (!trimmed) return;

    const modeKey = currentModeRef.current ? "database" : "scraper";
    const castVal = cast ?? false;

    if (
      trimmed === lastQuery &&
      (modeKey === "database" || castVal === lastCastRef.current) &&
      rawResults !== null
    ) {
      if (modeKey !== "database") {
        setResults(
          strict ? applyStrictFilter(rawResults, trimmed) : rawResults,
        );
      }
      return;
    }

    const requestMode = currentModeRef.current;
    searchRequestId.current += 1;
    const mySearchId = searchRequestId.current;
    paginationToken.current += 1;
    const myToken = paginationToken.current;

    try {
      setSearchError(null);
      resetDetailView();
      paginationToken.current = myToken;

      const response = await searchMovies({
        query: trimmed,
        mode: modeKey,
        cast: castVal,
        page: 1,
      });

      if (searchRequestId.current !== mySearchId) return;
      if (currentModeRef.current !== requestMode) return;

      const data = response?.data ?? [];
      const pages = response?.meta?.max_pages ?? 1;

      if (modeKey === "scraper") {
        resultsCache.current.scraper[`${trimmed}:${castVal}`] = data;
        lastCastRef.current = castVal;
      }

      setRawResults(data);
      setLastQuery(trimmed);
      setCurrentPage(1);
      setMaxPages(pages);
      setResults(
        modeKey === "scraper" && strict
          ? applyStrictFilter(data, trimmed)
          : data,
      );
    } catch (err) {
      if (searchRequestId.current !== mySearchId) return;
      console.error("Search failed:", err);
      setSearchError("Something went wrong. Please try again.");
    }
  };

  const handleStrictToggle = useCallback(
    (strict) => {
      setStrictEnabled(strict);
      if (mode || rawResults === null) return;
      setResults(
        strict ? applyStrictFilter(rawResults, lastQuery) : rawResults,
      );
    },
    [mode, rawResults, lastQuery],
  );

  const handleFetchResults = useCallback(async (key) => {
    try {
      setSearchError(null);
      const res = await shareFetch(key);
      const data = res?.data ?? [];
      setRawResults(data);
      setResults(data);
      setLastQuery("*");
      // Clear the live query so the debounced search doesn't overwrite the fetched results
      setLiveQuery("");
      prevLiveQuery.current = "";
    } catch (err) {
      console.error("Share fetch failed:", err);
      setSearchError("Could not fetch shared list. Please check the key.");
      return false;
    }
  }, []);

  const handleCardClick = async (card) => {
    detailRequestId.current += 1;
    const myRequestId = detailRequestId.current;

    setDetailsLoading(true);
    setDetailsError(null);
    setSelectedDetails(null);
    setSelectedSeasons(null);
    setEpisodesBySeason({});

    try {
      const detailsRes = await fetchCardDetails({ card });
      if (detailRequestId.current !== myRequestId) return;

      // Show details immediately — MtvView handles its own seasons/episodes loader
      const details = detailsRes.data?.[0] ?? null;
      setSelectedDetails(details);
      setDetailsLoading(false);

      if (card.mtv_type?.toLowerCase() !== "tv") return;

      // Fetch seasons, then first season's episodes before revealing either
      const seasonsRes = await fetchTvSeasons(card.mtv_id);
      if (detailRequestId.current !== myRequestId) return;

      const seasons = seasonsRes.data ?? [];

      if (seasons.length > 0) {
        const firstEpisodesRes = await fetchEpisodes(seasons[0].ss_id);
        if (detailRequestId.current !== myRequestId) return;
        setEpisodesBySeason({
          [seasons[0].ss_id]: firstEpisodesRes.data ?? [],
        });
      }

      // Reveal seasons (clears the internal loader in MtvView)
      setSelectedSeasons(seasons);

      // Fetch remaining seasons' episodes in the background
      seasons.slice(1).forEach((s) => {
        fetchEpisodes(s.ss_id)
          .then((r) => {
            if (detailRequestId.current !== myRequestId) return;
            setEpisodesBySeason((prev) => ({
              ...prev,
              [s.ss_id]: r.data ?? [],
            }));
          })
          .catch(() => {});
      });
    } catch (err) {
      if (detailRequestId.current !== myRequestId) return;
      console.error("Details fetch failed:", err);
      setDetailsError("Could not load details. Please try again.");
      setDetailsLoading(false);
    }
  };

  const handleModeChange = async (newMode) => {
    setMode(newMode);
    setShareEnabled(false);
    currentModeRef.current = newMode;
    searchRequestId.current += 1;
    paginationToken.current += 1;
    const activeQuery = liveQuery.trim();

    if (newMode === true) {
      setSearchError(null);
      setModeLoading(true);
      resetDetailView();
      try {
        let data = [];
        if (activeQuery) {
          const response = await searchMovies({
            query: activeQuery,
            mode: "database",
          });
          if (currentModeRef.current !== newMode) return;
          data = response?.data ?? [];
          setLastQuery(activeQuery);
        } else {
          const response = await fetchFavDb();
          if (currentModeRef.current !== newMode) return;
          data = response?.data ?? [];
          setLastQuery("*");
        }
        setRawResults(data);
        setResults(data);
      } catch (err) {
        if (currentModeRef.current !== newMode) return;
        console.error("DB fetch failed:", err);
        setSearchError("Could not load database. Please try again.");
      }
      if (currentModeRef.current === newMode) setModeLoading(false);
    } else {
      const cacheKey = `${activeQuery}:${castEnabled}`;
      if (activeQuery) {
        if (resultsCache.current.scraper[cacheKey]) {
          const data = resultsCache.current.scraper[cacheKey];
          setRawResults(data);
          setLastQuery(activeQuery);
          setResults(
            strictEnabled ? applyStrictFilter(data, activeQuery) : data,
          );
        } else {
          setSearchError(null);
          setModeLoading(true);
          resetDetailView();
          try {
            const response = await searchMovies({
              query: activeQuery,
              mode: "scraper",
              cast: castEnabled,
            });
            if (currentModeRef.current !== newMode) return;
            const data = response?.data ?? [];
            resultsCache.current.scraper[cacheKey] = data;
            setRawResults(data);
            setLastQuery(activeQuery);
            setResults(
              strictEnabled ? applyStrictFilter(data, activeQuery) : data,
            );
          } catch (err) {
            if (currentModeRef.current !== newMode) return;
            console.error("Scraper fetch failed:", err);
            setSearchError("Something went wrong. Please try again.");
          }
          if (currentModeRef.current === newMode) setModeLoading(false);
        }
      }
    }
  };

  return (
    <div className="app-wrapper" onContextMenu={(e) => e.preventDefault()}>
      <Sprinkles />
      <Navbar
        mode={mode}
        setMode={handleModeChange}
        onSearch={handleSearch}
        onStrictToggle={handleStrictToggle}
        onQueryChange={setLiveQuery}
        onFetchResults={handleFetchResults}
        castEnabled={castEnabled}
        setCastEnabled={setCastEnabled}
        strictEnabled={strictEnabled}
        setStrictEnabled={setStrictEnabled}
        shareEnabled={shareEnabled}
        setShareEnabled={setShareEnabled}
        hideSearch={isDetailView}
      />

      <main className={`content-area${isDetailView ? " detail-view" : ""}`}>
        {isDetailView && (
          <MtvView
            details={selectedDetails}
            seasons={selectedSeasons}
            episodesBySeason={episodesBySeason}
            loading={detailsLoading}
            error={detailsError}
            onBack={resetDetailView}
            onDownload={handleDownload}
            downloadInfo={
              selectedDetails ? downloadQueue[selectedDetails.mtv_id] : null
            }
            episodeDownloads={episodeDownloadQueue}
            onEpisodeDownload={handleEpisodeDownload}
            tvDownloadTriggerRef={tvDownloadTriggerRef}
          />
        )}
        <div style={{ display: isDetailView ? "none" : "block" }}>
          {searchError ? (
            <div className="no-results">{searchError}</div>
          ) : modeLoading ? (
            <div className="no-results">
              <div className="results-spinner" />
            </div>
          ) : (
            <ResultsView
              results={results}
              onCardClick={handleCardClick}
              hasMore={!mode && currentPage < maxPages}
              pageLoading={pageLoading}
              onLoadMore={handleLoadMore}
              shareEnabled={shareEnabled}
              isFavView={mode && lastQuery === "*"}
            />
          )}
        </div>
      </main>

      {isDetailView && (
        <button
          className="global-back-btn"
          onClick={resetDetailView}
          aria-label="Go back"
        >
          <img src={backArrow} alt="Back" />
        </button>
      )}

      {isDetailView && (
        <button
          className="global-download-btn"
          aria-label="Download"
          onClick={() => {
            if (!selectedDetails) return;
            if (selectedDetails.mtv_type?.toLowerCase() === "tv") {
              tvDownloadTriggerRef.current?.();
            } else {
              handleDownload(selectedDetails);
            }
          }}
          disabled={
            !!(selectedDetails && downloadQueue[selectedDetails.mtv_id])
          }
        >
          {selectedDetails && downloadQueue[selectedDetails.mtv_id] ? (
            <svg className="download-progress-ring" viewBox="0 0 36 36">
              <circle
                className="download-progress-ring-bg"
                cx="18"
                cy="18"
                r="15"
              />
              <circle
                className="download-progress-ring-fill"
                cx="18"
                cy="18"
                r="15"
                strokeDasharray={`${(downloadQueue[selectedDetails.mtv_id].progress / 100) * 94.25} 94.25`}
              />
            </svg>
          ) : (
            <img src={downloadIcon} alt="" />
          )}
        </button>
      )}
    </div>
  );
}

export default App;
