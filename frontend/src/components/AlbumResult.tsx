import { useState } from "react";

type Track = {
    track_number: number;
    track: string;
    timestamp: number;
};

type AlbumResultProps = {
    video_id: string;
    video_title: string;
    artist: string;
    album: string;
    album_art_url: string | null;
    timestamps: Track[];
};

function formatTimestamp(seconds: number) {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);

    return `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;
}

function getYouTubeUrl(
    videoId: string,
    timestamp: number
) {
    return `https://www.youtube.com/watch?v=${videoId}&t=${Math.floor(timestamp)}s`;
}

function getTimestampText(
    timestamps: Track[]
) {
    return timestamps
        .map(
            (track) =>
                `${formatTimestamp(track.timestamp)} ${track.track}`
        )
        .join("\n");
}

function AlbumResult({
    video_id,
    video_title,
    artist,
    album,
    album_art_url,
    timestamps,
}: AlbumResultProps) {
    const [copied, setCopied] = useState(false);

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

    return (
        <section className="album-result">
            <div className="reaction-video">
                <div className="reaction-video-label">
                    Reaction video
                </div>

                <a
                    className="reaction-video-link"
                    href={`https://www.youtube.com/watch?v=${video_id}`}
                    target="_blank"
                    rel="noreferrer"
                >
                    <img
                        className="reaction-video-thumbnail"
                        src={`https://i.ytimg.com/vi/${video_id}/hqdefault.jpg`}
                        alt=""
                    />

                    <div className="reaction-video-info">
                        <div className="reaction-video-title">
                            {video_title}
                        </div>

                        <div className="reaction-video-source">
                            YouTube ↗
                        </div>
                    </div>
                </a>
            </div>

            <div className="album-header">
                {album_art_url ? (
                    <img
                        className="album-cover"
                        src={album_art_url}
                        alt={`${album} album cover`}
                    />
                ) : (
                    <div className="album-cover"></div>
                )}

                <div className="album-info">
                    <div className="album-artist">
                        {artist}
                    </div>

                    <h2>{album}</h2>

                    <div className="track-count">
                        {timestamps.length} tracks found
                    </div>
                </div>
            </div>

            <div className="track-list">
                {timestamps.map((track) => (
                    <a
                        className="track"
                        key={track.track_number}
                        href={getYouTubeUrl(
                            video_id,
                            track.timestamp
                        )}
                        target="_blank"
                        rel="noreferrer"
                    >
                        <span className="track-number">
                            {String(
                                track.track_number
                            ).padStart(2, "0")}
                        </span>

                        <span className="track-time">
                            {formatTimestamp(
                                track.timestamp
                            )}
                        </span>

                        <span className="track-name">
                            {track.track}
                        </span>
                    </a>
                ))}
            </div>

            <div className="result-note">
                Click a song to jump to it.
            </div>

            <div className="result-actions">
                <button onClick={handleCopy}>
                    {copied
                        ? "Copied!"
                        : "Copy timestamps"}
                </button>

                <button
                    onClick={() =>
                        window.open(
                            `https://www.youtube.com/watch?v=${video_id}`,
                            "_blank"
                        )
                    }
                >
                    YouTube ↗
                </button>
            </div>
        </section>
    );
}

export default AlbumResult;
