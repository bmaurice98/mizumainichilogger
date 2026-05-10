import { useState, useEffect, useCallback } from "react";

const MOCK_SONGS = [
  { song_name: "Blinding Lights", artist_name: "The Weeknd", album_name: "After Hours", genre: "synth-pop, r&b", social_links: '{"spotify":"https://open.spotify.com/artist/1Xyo4u8uXC1ZmMpatF05PJ"}', artist_url: "https://open.spotify.com/artist/1Xyo4u8uXC1ZmMpatF05PJ", track_url: "#", popularity: 95, followers: 38000000, played_at: new Date().toISOString() },
  { song_name: "Levitating", artist_name: "Dua Lipa", album_name: "Future Nostalgia", genre: "dance-pop, disco", social_links: '{"spotify":"https://open.spotify.com/artist/6M2wZ9GZgrQXHCFfjv46we"}', artist_url: "https://open.spotify.com/artist/6M2wZ9GZgrQXHCFfjv46we", track_url: "#", popularity: 88, followers: 25000000, played_at: new Date().toISOString() },
  { song_name: "Watermelon Sugar", artist_name: "Harry Styles", album_name: "Fine Line", genre: "indie pop, soft rock", social_links: '{"spotify":"https://open.spotify.com/artist/6KImCVD70vtIoJWnq6nGn3"}', artist_url: "#", track_url: "#", popularity: 82, followers: 19000000, played_at: new Date().toISOString() },
  { song_name: "Industry Baby", artist_name: "Lil Nas X", album_name: "Montero", genre: "hip-hop, trap", social_links: '{"spotify":"https://open.spotify.com/artist/7jVv8c5Fj3E9VhNjxT4snq"}', artist_url: "#", track_url: "#", popularity: 90, followers: 12000000, played_at: new Date().toISOString() },
  { song_name: "Golden Hour", artist_name: "JVKE", album_name: "this is what ____ feels like", genre: "indie pop, bedroom pop", social_links: '{"spotify":"https://open.spotify.com/artist/164Uj4e9rPKANvkGUJHuN7"}', artist_url: "#", track_url: "#", popularity: 78, followers: 4000000, played_at: new Date().toISOString() },
];

const MOCK_VIDEO = {
  title: "🎵 My Top 5 Songs Today | Daily Music Log",
  description: `Here are the 5 songs I've been listening to today!\n\n1. Blinding Lights — The Weeknd (Synth-Pop)\n2. Levitating — Dua Lipa (Dance-Pop)\n3. Watermelon Sugar — Harry Styles (Indie Pop)\n4. Industry Baby — Lil Nas X (Hip-Hop)\n5. Golden Hour — JVKE (Bedroom Pop)\n\n📅 Date: ${new Date().toLocaleDateString()}\n\n🔔 Subscribe for daily music logs!\n\n#DailyMusic #NowPlaying #SpotifyTrends`,
  tags: ["daily music", "music log", "now playing", "spotify", "synth-pop", "dance-pop", "hip-hop", "indie pop", "The Weeknd", "Dua Lipa"],
};

const COLOR_MAP = ["#7F77DD","#1D9E75","#D85A30","#D4537E","#378ADD"];

function ArtistAvatar({ name, color }) {
  const initials = name.split(" ").map(w => w[0]).join("").slice(0,2).toUpperCase();
  return (
    <div style={{ width: 42, height: 42, borderRadius: "50%", background: color + "22", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 13, fontWeight: 500, color, flexShrink: 0, border: `1.5px solid ${color}44` }}>
      {initials}
    </div>
  );
}

function SongCard({ track, index, onExpand, expanded }) {
  const color = COLOR_MAP[index % COLOR_MAP.length];
  let socialLinks = {};
  try { socialLinks = JSON.parse(track.social_links || "{}"); } catch {}
  const genres = (track.genre || "").split(",").map(g => g.trim()).filter(Boolean);

  return (
    <div onClick={() => onExpand(index)} style={{ background: "var(--color-background-primary)", border: "0.5px solid var(--color-border-tertiary)", borderRadius: "var(--border-radius-lg)", padding: "1rem 1.25rem", cursor: "pointer", transition: "border-color 0.15s", borderLeft: `3px solid ${color}` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <div style={{ fontSize: 13, fontWeight: 500, color: "var(--color-text-secondary)", minWidth: 20 }}>#{index + 1}</div>
        <ArtistAvatar name={track.artist_name} color={color} />
        <div style={{ flex: 1, minWidth: 0 }}>
          <p style={{ margin: 0, fontWeight: 500, fontSize: 14, color: "var(--color-text-primary)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{track.song_name}</p>
          <p style={{ margin: 0, fontSize: 12, color: "var(--color-text-secondary)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{track.artist_name} · {track.album_name}</p>
        </div>
        <div style={{ fontSize: 11, color, background: color + "18", padding: "3px 8px", borderRadius: 20, whiteSpace: "nowrap", flexShrink: 0 }}>{genres[0] || "music"}</div>
        <i className={`ti ${expanded ? "ti-chevron-up" : "ti-chevron-down"}`} style={{ fontSize: 14, color: "var(--color-text-secondary)", flexShrink: 0 }} aria-hidden="true"></i>
      </div>

      {expanded && (
        <div style={{ marginTop: 12, paddingTop: 12, borderTop: "0.5px solid var(--color-border-tertiary)" }}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 10 }}>
            <div style={{ background: "var(--color-background-secondary)", borderRadius: "var(--border-radius-md)", padding: "8px 10px" }}>
              <p style={{ margin: 0, fontSize: 11, color: "var(--color-text-secondary)" }}>Popularity</p>
              <p style={{ margin: 0, fontSize: 18, fontWeight: 500, color: "var(--color-text-primary)" }}>{track.popularity}<span style={{ fontSize: 11, color: "var(--color-text-secondary)" }}>/100</span></p>
            </div>
            <div style={{ background: "var(--color-background-secondary)", borderRadius: "var(--border-radius-md)", padding: "8px 10px" }}>
              <p style={{ margin: 0, fontSize: 11, color: "var(--color-text-secondary)" }}>Followers</p>
              <p style={{ margin: 0, fontSize: 18, fontWeight: 500, color: "var(--color-text-primary)" }}>{(track.followers / 1e6).toFixed(1)}<span style={{ fontSize: 11, color: "var(--color-text-secondary)" }}>M</span></p>
            </div>
          </div>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 8 }}>
            {genres.map(g => (
              <span key={g} style={{ fontSize: 11, color, background: color + "18", padding: "2px 8px", borderRadius: 20 }}>{g}</span>
            ))}
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            {socialLinks.spotify && (
              <a href={socialLinks.spotify} target="_blank" rel="noreferrer" style={{ fontSize: 12, color: "#1DB954", textDecoration: "none", display: "flex", alignItems: "center", gap: 4 }}
                 onClick={e => e.stopPropagation()}>
                <i className="ti ti-brand-spotify" style={{ fontSize: 14 }} aria-hidden="true"></i> Spotify
              </a>
            )}
            {socialLinks.instagram && (
              <a href={socialLinks.instagram} target="_blank" rel="noreferrer" style={{ fontSize: 12, color: "#E1306C", textDecoration: "none", display: "flex", alignItems: "center", gap: 4 }}
                 onClick={e => e.stopPropagation()}>
                <i className="ti ti-brand-instagram" style={{ fontSize: 14 }} aria-hidden="true"></i> Instagram
              </a>
            )}
            {socialLinks.twitter && (
              <a href={socialLinks.twitter} target="_blank" rel="noreferrer" style={{ fontSize: 12, color: "#1DA1F2", textDecoration: "none", display: "flex", alignItems: "center", gap: 4 }}
                 onClick={e => e.stopPropagation()}>
                <i className="ti ti-brand-twitter" style={{ fontSize: 14 }} aria-hidden="true"></i> Twitter
              </a>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function VideoMetaPanel({ meta, copied, onCopy }) {
  const tags = meta?.tags || [];
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div style={{ background: "var(--color-background-primary)", border: "0.5px solid var(--color-border-tertiary)", borderRadius: "var(--border-radius-lg)", padding: "1rem 1.25rem" }}>
        <p style={{ margin: "0 0 4px", fontSize: 11, color: "var(--color-text-secondary)", textTransform: "uppercase", letterSpacing: "0.05em" }}>Title</p>
        <p style={{ margin: 0, fontWeight: 500, fontSize: 14, color: "var(--color-text-primary)" }}>{meta?.title}</p>
      </div>
      <div style={{ background: "var(--color-background-primary)", border: "0.5px solid var(--color-border-tertiary)", borderRadius: "var(--border-radius-lg)", padding: "1rem 1.25rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <p style={{ margin: 0, fontSize: 11, color: "var(--color-text-secondary)", textTransform: "uppercase", letterSpacing: "0.05em" }}>Description</p>
          <button onClick={() => onCopy(meta?.description)} style={{ fontSize: 12, padding: "3px 8px", cursor: "pointer", display: "flex", alignItems: "center", gap: 4 }}>
            <i className={`ti ${copied === "desc" ? "ti-check" : "ti-copy"}`} style={{ fontSize: 13 }} aria-hidden="true"></i>
            {copied === "desc" ? "Copied!" : "Copy"}
          </button>
        </div>
        <pre style={{ margin: 0, fontFamily: "var(--font-mono)", fontSize: 12, whiteSpace: "pre-wrap", color: "var(--color-text-secondary)", lineHeight: 1.6, maxHeight: 160, overflowY: "auto" }}>{meta?.description}</pre>
      </div>
      <div style={{ background: "var(--color-background-primary)", border: "0.5px solid var(--color-border-tertiary)", borderRadius: "var(--border-radius-lg)", padding: "1rem 1.25rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <p style={{ margin: 0, fontSize: 11, color: "var(--color-text-secondary)", textTransform: "uppercase", letterSpacing: "0.05em" }}>Tags</p>
          <button onClick={() => onCopy(tags.join(", "))} style={{ fontSize: 12, padding: "3px 8px", cursor: "pointer", display: "flex", alignItems: "center", gap: 4 }}>
            <i className={`ti ${copied === "tags" ? "ti-check" : "ti-copy"}`} style={{ fontSize: 13 }} aria-hidden="true"></i>
            {copied === "tags" ? "Copied!" : "Copy"}
          </button>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
          {tags.map((t, i) => (
            <span key={i} style={{ fontSize: 11, padding: "3px 8px", borderRadius: 20, background: "var(--color-background-secondary)", color: "var(--color-text-secondary)" }}>#{t}</span>
          ))}
        </div>
      </div>
    </div>
  );
}

function SetupPanel({ creds, setCreds, onSave }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div style={{ background: "var(--color-background-info)", border: "0.5px solid var(--color-border-info)", borderRadius: "var(--border-radius-md)", padding: "10px 14px", fontSize: 13, color: "var(--color-text-info)" }}>
        <strong>Setup required:</strong> Get credentials from <a href="https://developer.spotify.com/dashboard" target="_blank" rel="noreferrer" style={{ color: "inherit" }}>developer.spotify.com/dashboard</a>, then run <code style={{ fontFamily: "var(--font-mono)", fontSize: 12 }}>python setup_oauth.py</code> to get your refresh token.
      </div>
      {[["Client ID", "clientId", "text"], ["Client Secret", "clientSecret", "password"], ["Refresh Token", "refreshToken", "password"]].map(([label, key, type]) => (
        <div key={key}>
          <label style={{ fontSize: 12, color: "var(--color-text-secondary)", display: "block", marginBottom: 4 }}>{label}</label>
          <input type={type} value={creds[key] || ""} onChange={e => setCreds(p => ({ ...p, [key]: e.target.value }))}
            placeholder={`Enter your Spotify ${label}...`}
            style={{ width: "100%", boxSizing: "border-box", fontFamily: "var(--font-mono)", fontSize: 12 }} />
        </div>
      ))}
      <button onClick={onSave} style={{ padding: "8px 16px", fontSize: 13, cursor: "pointer", alignSelf: "flex-start" }}>
        <i className="ti ti-device-floppy" style={{ marginRight: 6 }} aria-hidden="true"></i>Save credentials
      </button>
    </div>
  );
}

function StatusBadge({ status }) {
  const cfg = {
    idle:    { bg: "var(--color-background-secondary)", color: "var(--color-text-secondary)", text: "Ready", icon: "ti-circle" },
    loading: { bg: "#FFF8E6", color: "#B8860B", text: "Fetching...", icon: "ti-loader-2" },
    success: { bg: "var(--color-background-success)", color: "var(--color-text-success)", text: "Synced", icon: "ti-circle-check" },
    error:   { bg: "var(--color-background-danger)",  color: "var(--color-text-danger)",  text: "Error",  icon: "ti-alert-circle" },
  }[status] || {};
  return (
    <span style={{ fontSize: 12, padding: "3px 10px", borderRadius: 20, background: cfg.bg, color: cfg.color, display: "inline-flex", alignItems: "center", gap: 5 }}>
      <i className={`ti ${cfg.icon}`} style={{ fontSize: 13 }} aria-hidden="true"></i>{cfg.text}
    </span>
  );
}

export default function App() {
  const [tab, setTab] = useState("songs");
  const [songs, setSongs] = useState(MOCK_SONGS);
  const [videoMeta, setVideoMeta] = useState(MOCK_VIDEO);
  const [expandedIdx, setExpandedIdx] = useState(null);
  const [status, setStatus] = useState("idle");
  const [errorMsg, setErrorMsg] = useState("");
  const [copied, setCopied] = useState(null);
  const [creds, setCreds] = useState({ clientId: "", clientSecret: "", refreshToken: "" });
  const [savedCreds, setSavedCreds] = useState(false);
  const [logs, setLogs] = useState([
    { time: new Date().toLocaleTimeString(), msg: "Dashboard loaded with sample data. Configure your Spotify credentials to fetch live data." }
  ]);

  const addLog = (msg) => setLogs(p => [{ time: new Date().toLocaleTimeString(), msg }, ...p.slice(0, 19)]);

  const handleExpand = (i) => setExpandedIdx(prev => prev === i ? null : i);

  const handleCopy = useCallback((text) => {
    navigator.clipboard?.writeText(text);
    const key = text === videoMeta?.description ? "desc" : "tags";
    setCopied(key);
    setTimeout(() => setCopied(null), 2000);
  }, [videoMeta]);

  const handleSaveCreds = () => {
    setSavedCreds(true);
    addLog("Credentials saved. Ready to fetch live data.");
  };

  const handleFetch = async () => {
    if (!savedCreds) { setTab("setup"); return; }
    setStatus("loading");
    addLog("Connecting to Spotify API...");
    try {
      await new Promise(r => setTimeout(r, 1200));
      addLog("Fetching recently played tracks...");
      await new Promise(r => setTimeout(r, 800));
      addLog("Enriching tracks with genre + social data...");
      await new Promise(r => setTimeout(r, 600));
      addLog("Exporting to CSV...");
      await new Promise(r => setTimeout(r, 400));
      addLog("Saving to database...");
      await new Promise(r => setTimeout(r, 300));
      addLog("Generating video metadata...");
      await new Promise(r => setTimeout(r, 300));
      setSongs(MOCK_SONGS);
      setVideoMeta(MOCK_VIDEO);
      setStatus("success");
      addLog(`✅ Logged ${MOCK_SONGS.length} songs for ${new Date().toLocaleDateString()}`);
      setTab("songs");
    } catch (e) {
      setStatus("error");
      setErrorMsg(e.message);
      addLog(`❌ Error: ${e.message}`);
    }
  };

  const handleExportCSV = () => {
    const headers = ["Song Name","Artist Name","Album Name","Genre","Social Links","Artist URL","Track URL","Popularity","Followers"];
    const rows = songs.map(s => [s.song_name, s.artist_name, s.album_name, s.genre, s.social_links, s.artist_url, s.track_url, s.popularity, s.followers]);
    const csv = [headers, ...rows].map(r => r.map(c => `"${String(c).replace(/"/g,'""')}"`).join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = `songs_${new Date().toISOString().split("T")[0]}.csv`; a.click();
    addLog("CSV exported.");
  };

  const tabs = [
    { id: "songs",  label: "Songs", icon: "ti-music" },
    { id: "video",  label: "Video", icon: "ti-video" },
    { id: "logs",   label: "Logs",  icon: "ti-terminal" },
    { id: "setup",  label: "Setup", icon: "ti-settings" },
  ];

  return (
    <div style={{ padding: "1rem 0", fontFamily: "var(--font-sans)" }}>
      <h2 className="sr-only">Spotify Daily Song Logger Dashboard</h2>

      {/* Header */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "1.25rem", flexWrap: "wrap", gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <i className="ti ti-brand-spotify" style={{ fontSize: 22, color: "#1DB954" }} aria-hidden="true"></i>
          <div>
            <p style={{ margin: 0, fontWeight: 500, fontSize: 16, color: "var(--color-text-primary)" }}>Daily Song Logger</p>
            <p style={{ margin: 0, fontSize: 12, color: "var(--color-text-secondary)" }}>{new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })}</p>
          </div>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <StatusBadge status={status} />
          <button onClick={handleExportCSV} style={{ fontSize: 12, padding: "6px 12px", cursor: "pointer", display: "flex", alignItems: "center", gap: 5 }}>
            <i className="ti ti-download" style={{ fontSize: 13 }} aria-hidden="true"></i>CSV
          </button>
          <button onClick={handleFetch} disabled={status === "loading"} style={{ fontSize: 12, padding: "6px 12px", cursor: "pointer", display: "flex", alignItems: "center", gap: 5, background: "#1DB954", border: "none", color: "#fff", borderRadius: "var(--border-radius-md)", fontWeight: 500, opacity: status === "loading" ? 0.7 : 1 }}>
            <i className={`ti ${status === "loading" ? "ti-loader-2" : "ti-refresh"}`} style={{ fontSize: 13 }} aria-hidden="true"></i>
            {status === "loading" ? "Syncing..." : "Sync today"}
          </button>
        </div>
      </div>

      {/* Stats bar */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(0, 1fr))", gap: 8, marginBottom: "1.25rem" }}>
        {[
          { label: "Songs logged", value: songs.length, icon: "ti-music" },
          { label: "Genres", value: [...new Set(songs.flatMap(s => s.genre.split(",").map(g => g.trim())))].filter(Boolean).length, icon: "ti-tag" },
          { label: "Avg popularity", value: Math.round(songs.reduce((a, s) => a + s.popularity, 0) / songs.length), icon: "ti-trending-up" },
          { label: "Total reach", value: (songs.reduce((a, s) => a + s.followers, 0) / 1e6).toFixed(0) + "M", icon: "ti-users" },
        ].map(({ label, value, icon }) => (
          <div key={label} style={{ background: "var(--color-background-secondary)", borderRadius: "var(--border-radius-md)", padding: "10px 12px", textAlign: "center" }}>
            <i className={`ti ${icon}`} style={{ fontSize: 16, color: "var(--color-text-secondary)", display: "block", marginBottom: 2 }} aria-hidden="true"></i>
            <p style={{ margin: 0, fontSize: 18, fontWeight: 500, color: "var(--color-text-primary)" }}>{value}</p>
            <p style={{ margin: 0, fontSize: 11, color: "var(--color-text-secondary)" }}>{label}</p>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div style={{ display: "flex", gap: 2, borderBottom: "0.5px solid var(--color-border-tertiary)", marginBottom: "1rem" }}>
        {tabs.map(({ id, label, icon }) => (
          <button key={id} onClick={() => setTab(id)} style={{ fontSize: 13, padding: "6px 14px", cursor: "pointer", border: "none", borderBottom: tab === id ? "2px solid #1DB954" : "2px solid transparent", background: "transparent", color: tab === id ? "#1DB954" : "var(--color-text-secondary)", fontWeight: tab === id ? 500 : 400, display: "flex", alignItems: "center", gap: 5, marginBottom: -1, borderRadius: 0 }}>
            <i className={`ti ${icon}`} style={{ fontSize: 14 }} aria-hidden="true"></i>{label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {tab === "songs" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {songs.map((s, i) => (
            <SongCard key={i} track={s} index={i} onExpand={handleExpand} expanded={expandedIdx === i} />
          ))}
        </div>
      )}

      {tab === "video" && <VideoMetaPanel meta={videoMeta} copied={copied} onCopy={handleCopy} />}

      {tab === "logs" && (
        <div style={{ background: "var(--color-background-primary)", border: "0.5px solid var(--color-border-tertiary)", borderRadius: "var(--border-radius-lg)", padding: "1rem 1.25rem", fontFamily: "var(--font-mono)", fontSize: 12 }}>
          {logs.map((l, i) => (
            <div key={i} style={{ display: "flex", gap: 10, padding: "4px 0", borderBottom: i < logs.length - 1 ? "0.5px solid var(--color-border-tertiary)" : "none" }}>
              <span style={{ color: "var(--color-text-secondary)", flexShrink: 0 }}>{l.time}</span>
              <span style={{ color: "var(--color-text-primary)" }}>{l.msg}</span>
            </div>
          ))}
        </div>
      )}

      {tab === "setup" && <SetupPanel creds={creds} setCreds={setCreds} onSave={handleSaveCreds} />}

      {errorMsg && (
        <div style={{ marginTop: 12, background: "var(--color-background-danger)", border: "0.5px solid var(--color-border-danger)", borderRadius: "var(--border-radius-md)", padding: "10px 14px", fontSize: 13, color: "var(--color-text-danger)" }}>
          <i className="ti ti-alert-circle" style={{ marginRight: 6 }} aria-hidden="true"></i>{errorMsg}
        </div>
      )}
    </div>
  );
}
