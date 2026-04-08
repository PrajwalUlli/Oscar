import { useState, useRef, useCallback } from "react";
import "../css/mtvcard.css";
import noPoster from "../assets/noposter.jpg";
import favIcon from "../assets/fav.svg";
import noFavIcon from "../assets/nofav.svg";
import { favIt, fetchCardDetails } from "../services/api";

function MtvCard({
  card,
  title,
  type,
  quality,
  poster,
  index = 0,
  shareEnabled = false,
  checked = false,
  onToggleCheck,
  onClick,
}) {
  const delay = `${Math.min(index * 40, 600)}ms`;
  const [faved, setFaved] = useState(!!card?.mtv_isfav);
  const [heartPop, setHeartPop] = useState(false);
  const [heartWasFaved, setHeartWasFaved] = useState(false);
  const holdTimer = useRef(null);
  const isFaving = useRef(false);

  const triggerFav = useCallback(
    async (e) => {
      e?.stopPropagation();
      if (isFaving.current) return;
      isFaving.current = true;
      setFaved(true);
      try {
        await fetchCardDetails({ card });
        const res = await favIt(card?.mtv_id);
        setFaved(!!res?.data?.[0]?.mtv_isfav);
      } catch {
        // keep optimistic state
      }
      isFaving.current = false;
    },
    [card],
  );

  const handleTouchStart = useCallback(() => {
    holdTimer.current = setTimeout(() => {
      if (navigator.vibrate) navigator.vibrate(40);
      setHeartWasFaved(faved);
      setHeartPop(true);
      triggerFav();
      setTimeout(() => setHeartPop(false), 1200);
    }, 150);
  }, [faved, triggerFav]);

  const handleTouchEnd = useCallback(() => {
    clearTimeout(holdTimer.current);
  }, []);

  const handleContextMenu = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
  }, []);

  const handleImgError = useCallback((e) => {
    e.currentTarget.src = noPoster;
  }, []);

  const handleClick = useCallback(
    (e) => {
      if (shareEnabled) {
        e.stopPropagation();
        onToggleCheck?.();
        return;
      }
      onClick?.();
    },
    [shareEnabled, onToggleCheck, onClick],
  );

  return (
    <div
      className={`mtv-card${shareEnabled && checked ? " card-checked" : ""}`}
      style={{ animationDelay: delay }}
      onClick={handleClick}
      onTouchStart={handleTouchStart}
      onTouchEnd={handleTouchEnd}
      onTouchMove={handleTouchEnd}
      onContextMenu={handleContextMenu}
    >
      <img
        src={poster || noPoster}
        alt={title || ""}
        className="mtv-poster"
        draggable="false"
        onContextMenu={handleContextMenu}
        onError={handleImgError}
      />

      {type && <div className="mtv-badge type">{type}</div>}
      {quality && <div className="mtv-badge quality">{quality}</div>}

      {title && (
        <div className="mtv-title-row">
          <span className="mtv-title-text">{title}</span>
          <button
            className={`mtv-fav-btn${faved ? " faved" : ""}`}
            onClick={triggerFav}
            aria-label="Favourite"
          >
            <img src={favIcon} alt="" />
          </button>
        </div>
      )}

      {shareEnabled && (
        <div className={`mtv-select-check${checked ? " checked" : ""}`}>
          <div className="mtv-select-check-inner" />
        </div>
      )}

      {heartPop && (
        <div className="mtv-heart-burst">
          <img src={heartWasFaved ? noFavIcon : favIcon} alt="" />
        </div>
      )}
    </div>
  );
}

export default MtvCard;
