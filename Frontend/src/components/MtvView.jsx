import { useState, useEffect, useCallback } from "react";
import { createPortal } from "react-dom";
import "../css/mtvview.css";
import noPoster from "../assets/noposter.jpg";
import favIcon from "../assets/fav.svg";
import downloadIcon from "../assets/download.svg";
import { favIt } from "../services/api";

// ── Sub-components ────────────────────────────────────────

function EpisodeList({
  episodes,
  checkedEpisodes,
  onToggle,
  episodeDownloads = {},
}) {
  return (
    <div className="mtvview-episodes-wrap">
      <div className="mtvview-episodes">
        {episodes.map((ep) => {
          const dl = episodeDownloads[ep.ep_id];
          const isDownloading = !!dl;
          const epDasharray = dl
            ? `${(dl.progress / 100) * 94.25} 94.25`
            : "0 94.25";
          return (
            <div
              key={ep.ep_id}
              className={`mtvview-episode-row${checkedEpisodes[ep.ep_id] ? " checked" : ""}${isDownloading ? " downloading" : ""}`}
              onClick={() => !isDownloading && onToggle(ep.ep_id)}
            >
              <span className="mtvview-episode-no">{ep.ep_no}</span>
              <span className="mtvview-episode-title">{ep.ep_title}</span>
              {isDownloading ? (
                <svg
                  className="download-progress-ring ep-ring"
                  viewBox="0 0 36 36"
                >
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
                    strokeDasharray={epDasharray}
                  />
                </svg>
              ) : (
                <div className="mtvview-episode-check" />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function SeasonButtonList({ seasons, selectedSeason, onSelect }) {
  return (
    <div className="mtvview-seasons--desktop">
      <div className="mtvview-seasons-list">
        {seasons.map((s, i) => (
          <button
            key={s.ss_id}
            className={`mtvview-season-btn${i === selectedSeason ? " active" : ""}`}
            onClick={() => onSelect(i)}
          >
            {s.ss_no}
          </button>
        ))}
      </div>
    </div>
  );
}

function InfoRows({ runtime, year, seasonCount }) {
  const runtimeDisplay = runtime
    ? `${Math.floor(runtime / 60)}h ${runtime % 60}m`
    : "—";

  return (
    <>
      <div className="mtvview-info-row">
        <span className="mtvview-info-label">Runtime</span>
        <span className="mtvview-info-value">{runtimeDisplay}</span>
      </div>
      <div className="mtvview-info-row">
        <span className="mtvview-info-label">Year</span>
        <span className="mtvview-info-value">{year || "0000"}</span>
      </div>
      {seasonCount != null && (
        <div className="mtvview-info-row">
          <span className="mtvview-info-label">Seasons</span>
          <span className="mtvview-info-value">{seasonCount}</span>
        </div>
      )}
    </>
  );
}

// ── Main component ────────────────────────────────────────

function MtvView({
  details,
  seasons,
  episodesBySeason = {},
  loading,
  error,
  onDownload,
  downloadInfo,
  episodeDownloads = {},
  onEpisodeDownload,
  tvDownloadTriggerRef,
  // onBack is intentionally unused in JSX — back is handled by global-back-btn and Navbar
}) {
  const [showMore, setShowMore] = useState(false);
  const [selectedSeason, setSelectedSeason] = useState(0);
  const [checkedEpisodes, setCheckedEpisodes] = useState({});
  const [faved, setFaved] = useState(!!details?.mtv_isfav);

  useEffect(() => {
    setFaved(!!details?.mtv_isfav);
  }, [details?.mtv_id]);

  const triggerFav = useCallback(
    async (e) => {
      e?.stopPropagation();
      setFaved(true); // optimistic
      try {
        const res = await favIt(details?.mtv_id);
        setFaved(!!res?.data?.[0]?.mtv_isfav);
      } catch {
        // keep optimistic state
      }
    },
    [details?.mtv_id],
  );

  const toggleEpisode = useCallback(
    (ep_id) => {
      if (episodeDownloads[ep_id]) return; // can't toggle while downloading
      setCheckedEpisodes((prev) => ({ ...prev, [ep_id]: !prev[ep_id] }));
    },
    [episodeDownloads],
  );

  const handleTvDownload = useCallback(() => {
    const currentSeason = seasons?.[selectedSeason];
    if (!currentSeason) return;
    const eps = episodesBySeason[currentSeason.ss_id] ?? [];
    const checkedEps = eps.filter(
      (ep) => checkedEpisodes[ep.ep_id] && !episodeDownloads[ep.ep_id],
    );
    if (checkedEps.length === 0) return;
    onEpisodeDownload?.(checkedEps, currentSeason.ss_no, details);
    // Uncheck after queuing
    setCheckedEpisodes((prev) => {
      const next = { ...prev };
      checkedEps.forEach((ep) => {
        next[ep.ep_id] = false;
      });
      return next;
    });
  }, [
    seasons,
    selectedSeason,
    episodesBySeason,
    checkedEpisodes,
    episodeDownloads,
    onEpisodeDownload,
    details,
  ]);

  // Expose handleTvDownload to parent for mobile button
  useEffect(() => {
    if (tvDownloadTriggerRef) tvDownloadTriggerRef.current = handleTvDownload;
  }, [handleTvDownload, tvDownloadTriggerRef]);

  if (loading) {
    return (
      <div className="mtvview">
        <div className="mtvview-loading">
          <div className="mtvview-spinner" />
        </div>
      </div>
    );
  }

  if (error) return <div className="no-results">{error}</div>;
  if (!details) return null;

  const {
    mtv_poster,
    mtv_cover,
    mtv_title,
    mtv_type,
    mtv_quality,
    mtv_year,
    mtv_runtime,
    mtv_description,
  } = details;

  // Use cover art in the detail view; fall back to poster, then placeholder
  const viewImage = mtv_cover || mtv_poster || noPoster;

  const handleViewImgError = (e) => {
    const img = e.currentTarget;
    if (img.src !== mtv_poster && mtv_poster) {
      img.src = mtv_poster;
    } else {
      img.src = noPoster;
    }
  };

  const currentSeason = seasons?.[selectedSeason];
  const episodes = currentSeason
    ? (episodesBySeason[currentSeason.ss_id] ?? [])
    : [];
  const isMovie = mtv_type?.toLowerCase() !== "tv";
  const seasonsLoading = !isMovie && seasons === null;
  const allChecked =
    episodes.length > 0 && episodes.every((ep) => checkedEpisodes[ep.ep_id]);
  const hasCheckedEpisodes = episodes.some(
    (ep) => checkedEpisodes[ep.ep_id] && !episodeDownloads[ep.ep_id],
  );
  const movieDasharray = `${((downloadInfo?.progress ?? 0) / 100) * 94.25} 94.25`;

  const toggleSelectAll = () => {
    const next = !allChecked;
    setCheckedEpisodes((prev) => {
      const updated = { ...prev };
      episodes.forEach((ep) => {
        updated[ep.ep_id] = next;
      });
      return updated;
    });
  };

  const handleImgError = (e) => {
    e.currentTarget.src = noPoster;
  };

  const prevSeason = () => setSelectedSeason((i) => Math.max(i - 1, 0));
  const nextSeason = () =>
    setSelectedSeason((i) => Math.min(i + 1, seasons.length - 1));

  const descriptionBlock = (
    <div className="mtvview-description-wrap">
      <p className={`mtvview-description${showMore ? " expanded" : ""}`}>
        {mtv_description || "No description."}
      </p>
      {!showMore && mtv_description && (
        <button className="mtvview-showmore" onClick={() => setShowMore(true)}>
          more
        </button>
      )}
    </div>
  );

  const episodesBlock = episodes.length > 0 && (
    <EpisodeList
      episodes={episodes}
      checkedEpisodes={checkedEpisodes}
      onToggle={toggleEpisode}
      episodeDownloads={episodeDownloads}
    />
  );

  return (
    <div className="mtvview">
      <div className="mtvview-inner">
        {/* ── DESKTOP ─────────────────────────── */}
        <div className="mtvview-desktop">
          {isMovie ? (
            <>
              <div className="mtvview-desktop-poster mtvview-desktop-poster--movie">
                <img
                  src={mtv_poster || noPoster}
                  alt={mtv_title || ""}
                  onError={handleImgError}
                />
              </div>
              <div className="mtvview-desktop-right">
                <div className="mtvview-desktop-details">
                  <div className="mtvview-meta">
                    {mtv_quality && (
                      <span className="mtvview-tag quality">{mtv_quality}</span>
                    )}
                    {mtv_type && (
                      <span className="mtvview-tag type-badge">{mtv_type}</span>
                    )}
                  </div>
                  <div className="mtvview-title">{mtv_title}</div>
                  {descriptionBlock}
                  <div className="mtvview-info">
                    <InfoRows runtime={mtv_runtime} year={mtv_year} />
                  </div>
                </div>
                <button
                  className="mtvview-desktop-download-btn"
                  aria-label="Download"
                  onClick={() => onDownload?.(details)}
                  disabled={!!downloadInfo}
                >
                  {downloadInfo ? (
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
                        strokeDasharray={movieDasharray}
                      />
                    </svg>
                  ) : (
                    <img src={downloadIcon} alt="" />
                  )}
                </button>
              </div>
            </>
          ) : (
            <>
              <div className="mtvview-desktop-left">
                <div className="mtvview-desktop-poster">
                  <img
                    src={mtv_poster || noPoster}
                    alt={mtv_title || ""}
                    onError={handleImgError}
                  />
                  <div className="mtvview-desktop-poster-overlay">
                    <div className="mtvview-meta">
                      {mtv_quality && (
                        <span className="mtvview-tag quality">
                          {mtv_quality}
                        </span>
                      )}
                      {mtv_type && (
                        <span className="mtvview-tag type-badge">
                          {mtv_type}
                        </span>
                      )}
                    </div>
                    <div className="mtvview-title">{mtv_title}</div>
                    {descriptionBlock}
                  </div>
                </div>
                <div className="mtvview-desktop-details">
                  <div className="mtvview-info">
                    <InfoRows
                      runtime={mtv_runtime}
                      year={mtv_year}
                      seasonCount={seasons?.length}
                    />
                  </div>
                </div>
                <button
                  className="mtvview-desktop-download-btn"
                  aria-label="Download episodes"
                  onClick={handleTvDownload}
                  disabled={!hasCheckedEpisodes}
                >
                  <img src={downloadIcon} alt="" />
                </button>
              </div>
              <div className="mtvview-desktop-right mtvview-desktop-right--tv">
                {seasonsLoading ? (
                  <div className="mtvview-seasons-loading">
                    <div className="mtvview-spinner" />
                  </div>
                ) : (
                  <>
                    {seasons?.length > 0 && (
                      <SeasonButtonList
                        seasons={seasons}
                        selectedSeason={selectedSeason}
                        onSelect={setSelectedSeason}
                      />
                    )}
                    {episodes.length > 0 && (
                      <button
                        className="mtvview-selectall"
                        onClick={toggleSelectAll}
                      >
                        {allChecked ? "deselect all" : "select all"}
                      </button>
                    )}
                    <div className="mtvview-episodes--desktop">
                      {episodesBlock}
                    </div>
                  </>
                )}
              </div>
            </>
          )}
        </div>

        {/* ── MOBILE ──────────────────────────── */}
        <div className="mtvview-mobile">
          <div className="mtvview-poster-wrap">
            <img
              src={viewImage}
              alt={mtv_title || ""}
              className="mtvview-poster"
              onError={handleViewImgError}
            />
            <button
              className={`mtvview-poster-fav${faved ? " faved" : ""}`}
              onClick={triggerFav}
              aria-label="Favourite"
            >
              <img src={favIcon} alt="" />
            </button>
            <div className="mtvview-poster-overlay">
              <div className="mtvview-meta">
                {mtv_quality && (
                  <span className="mtvview-tag quality">{mtv_quality}</span>
                )}
                {mtv_type && (
                  <>
                    <span className="mtvview-dot">·</span>
                    <span className="mtvview-tag type">{mtv_type}</span>
                  </>
                )}
              </div>
              <div className="mtvview-title">{mtv_title}</div>
            </div>
          </div>

          <div className="mtvview-body">
            {descriptionBlock}

            <div className="mtvview-info">
              <InfoRows runtime={mtv_runtime} year={mtv_year} />
              {seasons?.length > 0 && (
                <div className="mtvview-info-row">
                  <span className="mtvview-info-label">Seasons</span>
                  {seasons.length === 1 ? (
                    <span className="mtvview-info-value">
                      {seasons[0].ss_no}
                    </span>
                  ) : (
                    <span className="mtvview-season-swipe">
                      <button
                        className="mtvview-season-arrow"
                        onClick={prevSeason}
                        disabled={selectedSeason === 0}
                      >
                        ‹
                      </button>
                      <span className="mtvview-season-adj">
                        {selectedSeason > 0
                          ? seasons[selectedSeason - 1]?.ss_no
                          : ""}
                      </span>
                      <span className="mtvview-season-current">
                        {seasons[selectedSeason]?.ss_no}
                      </span>
                      <span className="mtvview-season-adj">
                        {selectedSeason < seasons.length - 1
                          ? seasons[selectedSeason + 1]?.ss_no
                          : ""}
                      </span>
                      <button
                        className="mtvview-season-arrow"
                        onClick={nextSeason}
                        disabled={selectedSeason === seasons.length - 1}
                      >
                        ›
                      </button>
                    </span>
                  )}
                </div>
              )}
            </div>

            {seasonsLoading ? (
              <div className="mtvview-seasons-loading">
                <div className="mtvview-spinner" />
              </div>
            ) : (
              episodesBlock
            )}
          </div>
        </div>
      </div>

      {/* Floating select-all — mobile only, portal to escape stacking context */}
      {episodes.length > 0 &&
        createPortal(
          <button
            className={`mobile-selectall-btn${allChecked ? " checked" : ""}`}
            onClick={toggleSelectAll}
            aria-label="Select all episodes"
          >
            <div className="mobile-selectall-check" />
          </button>,
          document.body,
        )}
    </div>
  );
}

export default MtvView;
