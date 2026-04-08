import "../css/navbar.css";
import logo from "../assets/nav-logo.png";
import Searchbar from "./Searchbar";

function Navbar({
  mode,
  setMode,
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
  hideSearch,
}) {
  return (
    <nav className="navbar">
      <div className="nav-left">
        <img src={logo} alt="Logo" className="logo" />
      </div>

      <Searchbar
        mode={mode}
        onSearch={onSearch}
        onStrictToggle={onStrictToggle}
        onQueryChange={onQueryChange}
        onFetchResults={onFetchResults}
        castEnabled={castEnabled}
        setCastEnabled={setCastEnabled}
        strictEnabled={strictEnabled}
        setStrictEnabled={setStrictEnabled}
        shareEnabled={shareEnabled}
        setShareEnabled={setShareEnabled}
        hidden={hideSearch}
      />

      <div className="nav-right">
        <div className="toggle-container">
          <span
            className={`label${!mode ? " active" : ""}`}
            onClick={() => setMode(false)}
          >
            Scraper
          </span>

          <label className="switch">
            <input
              type="checkbox"
              checked={mode}
              onChange={(e) => setMode(e.target.checked)}
            />
            <span className="slider" />
          </label>

          <span
            className={`label${mode ? " active" : ""}`}
            onClick={() => setMode(true)}
          >
            Database
          </span>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
