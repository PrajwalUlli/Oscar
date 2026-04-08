import { useEffect, useRef } from "react";
import "../css/sprinkles.css";

const ICONS = [
  // Popcorn
  `<path d="M18 8a2 2 0 0 0 0-4 2 2 0 0 0-4 0 2 2 0 0 0-4 0 2 2 0 0 0-4 0 2 2 0 0 0 0 4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6 8l1 13h10l1-13" fill="none" stroke="currentColor" stroke-width="2"/>`,
  // Clapboard
  `<path d="M2 3h20v18H2zM2 8h20M7 3v5M12 3v5M17 3v5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`,
  // Play button
  `<circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><polygon points="10 8 16 12 10 16" fill="currentColor"/>`,
  // Pause button
  `<circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><line x1="10" y1="8" x2="10" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="14" y1="8" x2="14" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>`,
  // Film reel
  `<circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="5" r="1.5" fill="currentColor"/><circle cx="12" cy="19" r="1.5" fill="currentColor"/><circle cx="5" cy="12" r="1.5" fill="currentColor"/><circle cx="19" cy="12" r="1.5" fill="currentColor"/><circle cx="7.05" cy="7.05" r="1.5" fill="currentColor"/><circle cx="16.95" cy="16.95" r="1.5" fill="currentColor"/><circle cx="16.95" cy="7.05" r="1.5" fill="currentColor"/><circle cx="7.05" cy="16.95" r="1.5" fill="currentColor"/>`,
  // Filmstrip
  `<rect x="4" y="2" width="16" height="20" rx="2" fill="none" stroke="currentColor" stroke-width="2"></rect><path d="M4 6h4M4 10h4M4 14h4M4 18h4M16 6h4M16 10h4M16 14h4M16 18h4" stroke="currentColor" stroke-width="2"></path>`,
  // Bookmark
  `<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`,
  // Heart
  `<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>`,
  // Headphones
  `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3z"/><path d="M3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></g>`,
  // Camera (photo)
  `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></g>`,
  // Camera (video)
  `<path d="M23 7l-7 5 7 5V7z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><rect x="1" y="5" width="15" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/>`,
  // TV
  `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="2" y="7" width="20" height="15" rx="2"/><polyline points="17,2 12,7 7,2"/></g>`,
  // Ticket
  `<path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2z" fill="none" stroke="currentColor" stroke-width="2"/><line x1="9" y1="9" x2="9" y2="15" stroke="currentColor" stroke-width="2" stroke-dasharray="2 2"/>`,
  // Laptop
  `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9m16 0H4m16 0l1.28 2.55a1 1 0 0 1-.9 1.45H3.62a1 1 0 0 1-.9-1.45L4 16"/></g>`,
  // Monitor
  `<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></g>`,
];

const ICON_SIZE = 17;
const GAP = 60;
const ANGLE = 20;

function Sprinkles() {
  const svgRef = useRef(null);

  useEffect(() => {
    const svg = svgRef.current;
    const W = window.innerWidth * 2 + GAP * 2;
    const H = window.innerHeight * 2 + GAP * 2;
    const cols = Math.ceil(W / GAP);
    const rows = Math.ceil(H / GAP);

    const parts = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const x = c * GAP;
        const y = r * GAP;
        const icon = ICONS[Math.floor(Math.random() * ICONS.length)];
        parts.push(
          `<g transform="translate(${x}, ${y})" color="inherit">` +
            `<svg width="${ICON_SIZE}" height="${ICON_SIZE}" viewBox="0 0 24 24">` +
            `<g transform="rotate(${ANGLE}, 12, 12)">${icon}</g>` +
            `</svg></g>`,
        );
      }
    }

    svg.innerHTML = parts.join("");
  }, []);

  return (
    <div className="bg-container">
      <svg
        ref={svgRef}
        className="tile-layer"
        xmlns="http://www.w3.org/2000/svg"
      />
    </div>
  );
}

export default Sprinkles;
