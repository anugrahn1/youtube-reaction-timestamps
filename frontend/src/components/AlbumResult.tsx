import { useRef, useState } from "react";
import type { MouseEvent } from "react";
import YouTube from "react-youtube";
import type { YouTubeEvent } from "react-youtube";
import { LuArrowUpRight, LuCheck, LuChevronRight, LuCopy, LuDisc3 } from "react-icons/lu";

type Track = {
    track_number: number;
    track: string;
};

type TimestampTrack = Track & {
    timestamp: number;
};

type AlbumResultProps = {
    video_id: string;
    video_title: string;
    artist: string;
    album: string;
    album_art_url: string | null;
    track_count: number;
    album_url: string | null;
    tracks: Track[];
    timestamps: TimestampTrack[];
    onConfirmAlbum: (
        albumUrl: string | null
    ) => void;
    onChangeAlbum: (
        albumUrl: string
    ) => void;
    processing: boolean;
};

function formatTimestamp(
    seconds: number
) {
    const hours = Math.floor(
        seconds / 3600
    );

    const minutes = Math.floor(
        (seconds % 3600) / 60
    );

    const remainingSeconds = Math.floor(
        seconds % 60
    );

    if (hours > 0) {
        return `${hours}:${String(
            minutes
        ).padStart(2, "0")}:${String(
            remainingSeconds
        ).padStart(2, "0")}`;
    }

    return `${minutes}:${String(
        remainingSeconds
    ).padStart(2, "0")}`;
}

function getTimestampText(
    timestamps: TimestampTrack[]
) {
    return timestamps
        .map(
            (track) =>
                `${formatTimestamp(
                    track.timestamp
                )} ${track.track}`
        )
        .join("\n");
}

function AlbumResult({
    video_id,
    video_title,
    artist,
    album,
    album_art_url,
    track_count,
    album_url,
    tracks,
    timestamps,
    onConfirmAlbum,
    onChangeAlbum,
    processing,
}: AlbumResultProps) {
    const [copied, setCopied] =
        useState(false);

    const [changingAlbum, setChangingAlbum] =
        useState(false);

    const [albumUrl, setAlbumUrl] =
        useState("");

    const [player, setPlayer] =
        useState<
            YouTubeEvent["target"] | null
        >(null);

    const needsManualAlbum = track_count === 0;
    const [playerError, setPlayerError] = useState<number | null>(null);
    const [jumpedTrack, setJumpedTrack] = useState<TimestampTrack | null>(null);
    const reactionPanel = useRef<HTMLElement>(null);
    const currentJump = jumpedTrack && timestamps.includes(jumpedTrack) ? jumpedTrack : null;
    const watchUrl = `https://www.youtube.com/watch?v=${video_id}`;

    function handlePlayerReady(
        event: YouTubeEvent
    ) {
        setPlayer(event.target);
    }

    function jumpToTimestamp(track: TimestampTrack, event: MouseEvent<HTMLButtonElement>) {
        if (!player || playerError !== null) {
            window.open(`${watchUrl}&t=${Math.floor(track.timestamp)}`, "_blank");
            return;
        }

        player.seekTo(track.timestamp, true);
        player.playVideo();
        setJumpedTrack(track);

        const panel = reactionPanel.current;
        if (panel) {
            const bounds = panel.getBoundingClientRect();
            const row = event.currentTarget.getBoundingClientRect();
            if (bounds.top >= row.bottom && bounds.bottom > window.innerHeight) {
                if (event.detail === 0) panel.focus({ preventScroll: true });
                panel.scrollIntoView({ block: "nearest" });
            }
        }
    }

    async function handleCopy() {
        const text = getTimestampText(
            timestamps
        );

        await navigator.clipboard.writeText(
            text
        );

        setCopied(true);

        setTimeout(() => {
            setCopied(false);
        }, 2000);
    }

    const confirmed =
        timestamps.length > 0;

    return (
        <div className="album-result">
            <section className="workspace-panel album-panel" aria-labelledby="album-panel-heading">
                <div className="panel-header">
                    <h2 id="album-panel-heading">
                        {confirmed ? "Song timestamps" : "Album"}
                    </h2>
                    {confirmed && (
                        <button className="button button-secondary" onClick={handleCopy}>
                            {copied ? <LuCheck aria-hidden="true" /> : <LuCopy aria-hidden="true" />}
                            {copied ? "Copied!" : "Copy timestamps"}
                        </button>
                    )}
                </div>

                <div className="album-header">
                    {album_art_url ? (
                        <img
                            className="album-cover"
                            src={album_art_url}
                            alt={`${album} album cover`}
                        />
                    ) : (
                        <div className="album-cover album-cover-empty" aria-hidden="true">
                            <LuDisc3 />
                        </div>
                    )}

                    <div className="album-info">
                        {needsManualAlbum ? (
                            <>
                                <h3>Choose an album</h3>
                                <p>We couldn't identify the album from the reaction video.</p>
                            </>
                        ) : (
                            <>
                                <h3>{album}</h3>
                                <p>{artist} <span aria-hidden="true">·</span> {confirmed
                                    ? `${timestamps.length} tracks found`
                                    : `${track_count} tracks`}</p>
                            </>
                        )}
                    </div>
                </div>

                {processing && (
                    <p className="panel-body processing-message" role="status">
                        Finding timestamps...
                    </p>
                )}

                {!processing && needsManualAlbum && (
                    <div className="panel-body">
                        <label className="field-label" htmlFor="album-url">YouTube Music album URL</label>
                        <div className="field-row">
                            <input
                                id="album-url"
                                className="text-input"
                                type="url"
                                placeholder="Paste a YouTube Music album URL..."
                                value={albumUrl}
                                onChange={(event) => setAlbumUrl(event.target.value)}
                            />
                            <button
                                className="button button-primary"
                                onClick={() => {
                                    if (!albumUrl.trim()) {
                                        return;
                                    }

                                    onChangeAlbum(albumUrl);
                                    setAlbumUrl("");
                                }}
                            >
                                Use album
                            </button>
                        </div>
                    </div>
                )}

                {confirmed && (
                    <>
                        <ol className="track-list" aria-label="Song timestamps">
                            {timestamps.map((track) => (
                                <li key={track.track_number}>
                                    <button
                                        className={track === currentJump ? "track track-jumped" : "track"}
                                        onClick={(event) => jumpToTimestamp(track, event)}
                                    >
                                        <span className="track-number">
                                            {String(track.track_number).padStart(2, "0")}
                                        </span>
                                        <time className="track-time" dateTime={`PT${Math.floor(track.timestamp)}S`}>
                                            {formatTimestamp(track.timestamp)}
                                        </time>
                                        <span className="track-name">{track.track}</span>
                                        <LuChevronRight className="track-arrow" aria-hidden="true" />
                                    </button>
                                </li>
                            ))}
                        </ol>
                        <p className="result-note">
                            {playerError === null
                                ? "Click a song to jump to it on YouTube."
                                : "Choose a song to open YouTube at its timestamp."}
                        </p>
                        <span className="visually-hidden" role="status">
                            {copied ? "Timestamps copied." : ""}
                        </span>
                        <span className="visually-hidden" role="status">
                            {currentJump ? `Jumped to ${currentJump.track}.` : ""}
                        </span>
                    </>
                )}

                {!processing && !needsManualAlbum && (
                    <div className="panel-body album-controls">
                        {!confirmed && (
                            <p className="album-track-preview">
                                {tracks.map((track) => track.track).join(" • ")}
                            </p>
                        )}

                        <div className="album-actions">
                            {!confirmed && (
                                <button
                                    className="button button-primary"
                                    onClick={() => onConfirmAlbum(album_url)}
                                >
                                    Use this album
                                </button>
                            )}
                            <button
                                className="button button-secondary"
                                aria-expanded={changingAlbum}
                                onClick={() => setChangingAlbum(!changingAlbum)}
                            >
                                Change album
                            </button>
                        </div>

                        {changingAlbum && (
                            <div className="change-album-form">
                                <label className="field-label" htmlFor="album-url">YouTube Music album URL</label>
                                <div className="field-row">
                                    <input
                                        id="album-url"
                                        className="text-input"
                                        type="url"
                                        placeholder="Paste a YouTube Music album URL..."
                                        value={albumUrl}
                                        onChange={(event) => setAlbumUrl(event.target.value)}
                                    />
                                    <button
                                        className="button button-primary"
                                        onClick={() => {
                                            if (!albumUrl.trim()) {
                                                return;
                                            }

                                            onChangeAlbum(albumUrl);
                                            setChangingAlbum(false);
                                        }}
                                    >
                                        Use album
                                    </button>
                                </div>
                            </div>
                        )}
                    </div>
                )}
            </section>

            <section
                ref={reactionPanel}
                className="workspace-panel reaction-video"
                aria-labelledby="reaction-heading"
                tabIndex={-1}
            >
                <div className="panel-header">
                    <h2 id="reaction-heading">Reaction video</h2>
                    {confirmed && playerError === null && (
                        <button
                            className="button button-secondary"
                            onClick={() => window.open(watchUrl, "_blank")}
                        >
                            YouTube
                            <LuArrowUpRight aria-hidden="true" />
                        </button>
                    )}
                </div>

                <div className="reaction-video-player">
                    {playerError === null ? (
                        <YouTube
                            videoId={video_id}
                            onError={(event) => setPlayerError(event.data)}
                            title={video_title}
                            onReady={handlePlayerReady}
                            opts={{
                                host: "https://www.youtube-nocookie.com",
                                playerVars: { rel: 0 },
                            }}
                        />
                    ) : (
                        <a
                            className="reaction-video-preview"
                            href={currentJump ? `${watchUrl}&t=${Math.floor(currentJump.timestamp)}` : watchUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                        >
                            <img
                                src={`https://i.ytimg.com/vi/${video_id}/hqdefault.jpg`}
                                alt=""
                                onError={(event) => { event.currentTarget.hidden = true; }}
                            />
                            <span className="button button-secondary">
                                Watch on YouTube <LuArrowUpRight aria-hidden="true" />
                            </span>
                        </a>
                    )}
                </div>

                <p className="reaction-video-title">{video_title}</p>
                {playerError !== null && (
                    <p className="reaction-video-unavailable" role="status">
                        {playerError === 101 || playerError === 150
                            ? "YouTube restricts embedded playback for this video."
                            : "YouTube couldn’t load this video in the miniplayer."}
                    </p>
                )}
            </section>
        </div>
    );
}

export default AlbumResult;
