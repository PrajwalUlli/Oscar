import { useState, useEffect, useRef, useCallback } from "react";
import MtvCard from "./MtvCard";
import "../css/resultsview.css";
import { shareUpload } from "../services/api";
import copyIcon from "../assets/copy.svg";
import copiedIcon from "../assets/copied.svg";

function ResultsView({
  results,
  onCardClick,
  hasMore,
  pageLoading,
  onLoadMore,
  shareEnabled,
  isFavView,
}) {
  const [displayedResults, setDisplayedResults] = useState(results);
  const [gridKey, setGridKey] = useState(0);
  const [fading, setFading] = useState(false);
  const [isAtBottom, setIsAtBottom] = useState(false);

  const [checkedIds, setCheckedIds] = useState(new Set());
  const [sending, setSending] = useState(false);
  const [shareKey, setShareKey] = useState(null);
  const [copied, setCopied] = useState(false);

  const prevResults = useRef(results);
  const sentinelRef = useRef(null);

  // Clear selections when share mode is toggled off
  useEffect(() => {
    if (!shareEnabled) setCheckedIds(new Set());
  }, [shareEnabled]);

  // Clear selections when results change (new search)
  useEffect(() => {
    setCheckedIds(new Set());
  }, [results]);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => setIsAtBottom(entry.isIntersecting),
      { root: document.querySelector(".content-area"), threshold: 0.1 },
    );
    if (sentinelRef.current) observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [displayedResults]);

  useEffect(() => {
    const prev = prevResults.current;
    prevResults.current = results;

    if (prev === results) return;

    const prevLen = prev?.length ?? 0;
    const nextLen = results?.length ?? 0;

    // Append-only update (load more) — no fade needed
    if (
      prevLen > 0 &&
      nextLen > prevLen &&
      prev &&
      results &&
      results.slice(0, prevLen).every((item, i) => item === prev[i])
    ) {
      setDisplayedResults(results);
      return;
    }

    // Empty → something or something → empty — swap immediately
    if (prevLen === 0 || nextLen === 0) {
      setDisplayedResults(results);
      if (nextLen > 0) setGridKey((k) => k + 1);
      return;
    }

    // Full result swap — fade out, swap, fade in
    setFading(true);
    const t = setTimeout(() => {
      setDisplayedResults(results);
      setGridKey((k) => k + 1);
      setFading(false);
    }, 200);

    return () => clearTimeout(t);
  }, [results]);

  const handleToggleCheck = useCallback((id) => {
    setCheckedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }, []);

  const handleSend = async () => {
    if (sending || checkedIds.size === 0) return;
    setSending(true);
    try {
      const res = await shareUpload([...checkedIds].map(String));
      if (res?.key) {
        setShareKey(res.key);
        setCheckedIds(new Set());
      }
    } catch (err) {
      console.error("Share upload failed:", err);
    } finally {
      setSending(false);
    }
  };

  const handleCopy = useCallback(() => {
    navigator.clipboard.writeText(shareKey ?? "").then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  }, [shareKey]);

  const handleDismissPopup = useCallback(() => {
    setShareKey(null);
    setCopied(false);
  }, []);

  if (displayedResults === null) {
    return (
      <div className="no-results">Search for something to get started</div>
    );
  }

  if (displayedResults.length === 0) {
    return (
      <div className="no-results">
        {isFavView ? "No favourites yet" : "No results found"}
      </div>
    );
  }

  const hasChecked = checkedIds.size > 0;

  return (
    <>
      <div
        className={`results-grid${fading ? " grid-fading" : ""}`}
        key={gridKey}
      >
        {displayedResults.map((item, index) => (
          <MtvCard
            key={item.mtv_id}
            card={item}
            title={item.mtv_title}
            type={item.mtv_type}
            quality={item.mtv_quality}
            poster={item.mtv_poster}
            index={index}
            shareEnabled={shareEnabled}
            checked={checkedIds.has(item.mtv_id)}
            onToggleCheck={() => handleToggleCheck(item.mtv_id)}
            onClick={() => onCardClick?.(item)}
          />
        ))}
      </div>

      <div ref={sentinelRef} className="scroll-sentinel" />

      {(hasMore || pageLoading) && isAtBottom && (
        <div className="load-more-wrap">
          <button
            className="load-more-btn"
            onClick={onLoadMore}
            disabled={pageLoading}
          >
            <span className="load-more-text">more</span>
            <div className="load-more-spinner-wrap">
              <div className="results-spinner" />
            </div>
          </button>
        </div>
      )}

      {/* Send button — appears when share mode is on and at least one card is checked */}
      {shareEnabled && (
        <div className={`send-wrap${hasChecked ? " send-wrap--visible" : ""}`}>
          <button
            className="send-btn"
            onClick={handleSend}
            disabled={sending || !hasChecked}
          >
            <span className="send-btn-text">send</span>
            <div className="send-btn-spinner-wrap">
              <div className="results-spinner" />
            </div>
          </button>
        </div>
      )}

      {/* Share key popup */}
      {shareKey !== null && (
        <>
          <div className="share-popup-scrim" onClick={handleDismissPopup} />
          <div className="share-popup">
            <p className="share-popup-label">share key</p>
            <div className="share-popup-key-row">
              <span className="share-popup-key">{shareKey}</span>
              <button
                className="share-copy-btn"
                onClick={handleCopy}
                aria-label="Copy key"
              >
                <img src={copied ? copiedIcon : copyIcon} alt="" />
              </button>
            </div>
          </div>
        </>
      )}
    </>
  );
}

export default ResultsView;
