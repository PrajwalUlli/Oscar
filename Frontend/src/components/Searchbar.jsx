import { useEffect, useRef, useState, useCallback } from "react";
import "../css/searchbar.css";

import searchIcon from "../assets/search.svg";
import clearIcon from "../assets/clear.svg";
import strictEnable from "../assets/strictsearch-enable.svg";
import strictDisable from "../assets/strictsearch-disable.svg";
import castEnable from "../assets/cast.svg";
import castDisable from "../assets/nocast.svg";
import shareEnable from "../assets/share.svg";
import shareDisable from "../assets/noshare.svg";
import downloadIcon from "../assets/download.svg";

function Searchbar({
  mode,
  onSearch,
  onStrictToggle,
  onQueryChange,
  onFetchResults,
  castEnabled,
  setCastEnabled,
  strictEnabled,
  setStrictEnabled,
  shareEnabled,
  setShareEnabled,
  hidden,
}) {
  const searchInputRef = useRef(null);
  const [searchValue, setSearchValue] = useState("");
  const [loading, setLoading] = useState(false);

  const isDbMode = mode === true;
  // In DB share mode with a value typed — submit fetches by key instead of searching
  const isFetchMode = isDbMode && shareEnabled && searchValue.trim().length > 0;

  const handleStrictToggle = useCallback(() => {
    const next = !strictEnabled;
    setStrictEnabled(next);
    if (next) setCastEnabled(false);
    onStrictToggle?.(next);
  }, [strictEnabled, setStrictEnabled, setCastEnabled, onStrictToggle]);

  const handleShareToggle = useCallback(() => {
    const next = !shareEnabled;
    setShareEnabled(next);
    if (next) setCastEnabled(false);
  }, [shareEnabled, setShareEnabled, setCastEnabled]);

  const handleCastToggle = useCallback(() => {
    const next = !castEnabled;
    setCastEnabled(next);
    if (next) {
      setStrictEnabled(false);
      setShareEnabled(false);
    }
  }, [castEnabled, setCastEnabled, setStrictEnabled, setShareEnabled]);

  const handleClear = useCallback(() => {
    setSearchValue("");
    onQueryChange?.("");
    searchInputRef.current?.focus();
  }, [onQueryChange]);

  const handleChange = useCallback(
    (e) => {
      setSearchValue(e.target.value);
      onQueryChange?.(e.target.value);
    },
    [onQueryChange],
  );

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!searchValue.trim() || loading) return;
    setLoading(true);
    try {
      if (isFetchMode) {
        const res = await onFetchResults?.(searchValue.trim());
        if (res !== false) setSearchValue("");
      } else {
        await onSearch?.({
          query: searchValue.trim(),
          strict: strictEnabled,
          cast: castEnabled,
        });
      }
    } finally {
      setLoading(false);
      searchInputRef.current?.blur();
    }
  };

  useEffect(() => {
    const handleGlobalKeyDown = (e) => {
      if (
        e.key === "/" &&
        document.activeElement.tagName !== "INPUT" &&
        document.activeElement.tagName !== "TEXTAREA"
      ) {
        e.preventDefault();
        const input = searchInputRef.current;
        if (!input) return;
        input.focus();
        const isDesktop = window.matchMedia("(min-width: 501px)").matches;
        if (isDesktop && input.value) input.select();
      }
    };

    window.addEventListener("keydown", handleGlobalKeyDown);
    return () => window.removeEventListener("keydown", handleGlobalKeyDown);
  }, []);

  return (
    <>
      <div className={`mobile-scrim${hidden ? " mobile-scrim--hidden" : ""}`} />
      <div
        className={`search-wrapper${hidden ? " search-wrapper--hidden" : ""}`}
      >
        {isDbMode ? (
          <button
            type="button"
            className={`icon-btn${shareEnabled ? " active" : ""}`}
            onClick={handleShareToggle}
            onMouseDown={(e) => e.preventDefault()}
            onPointerDown={(e) => e.preventDefault()}
            disabled={loading}
            aria-label="Toggle share"
          >
            <img src={shareEnabled ? shareEnable : shareDisable} alt="" />
          </button>
        ) : (
          <button
            type="button"
            className={`icon-btn${strictEnabled ? " active" : ""}`}
            onClick={handleStrictToggle}
            onMouseDown={(e) => e.preventDefault()}
            onPointerDown={(e) => e.preventDefault()}
            disabled={loading}
            aria-label="Toggle strict search"
          >
            <img src={strictEnabled ? strictEnable : strictDisable} alt="" />
          </button>
        )}

        <button
          type="button"
          className={`icon-btn${castEnabled ? " active" : ""}`}
          onClick={handleCastToggle}
          onMouseDown={(e) => e.preventDefault()}
          onPointerDown={(e) => e.preventDefault()}
          disabled={loading}
          aria-label="Toggle cast search"
        >
          <img src={castEnabled ? castEnable : castDisable} alt="" />
        </button>

        <form className="search-container" onSubmit={handleSubmit}>
          <kbd>/</kbd>

          <button
            type="button"
            className="search-clear-btn"
            onClick={handleClear}
            aria-label="Clear search"
            tabIndex={-1}
          >
            <img src={clearIcon} alt="" />
          </button>

          <input
            ref={searchInputRef}
            type="text"
            className="search-input"
            placeholder={
              isFetchMode ? "enter key..." : "Search movies & shows..."
            }
            value={searchValue}
            onChange={handleChange}
            disabled={loading}
            aria-label="Search"
          />

          <button
            type="submit"
            className="search-icon-btn"
            disabled={loading}
            aria-label={isFetchMode ? "Fetch by key" : "Submit search"}
          >
            {loading ? (
              <div className="loader" />
            ) : (
              <img src={isFetchMode ? downloadIcon : searchIcon} alt="" />
            )}
          </button>
        </form>
      </div>
    </>
  );
}

export default Searchbar;
