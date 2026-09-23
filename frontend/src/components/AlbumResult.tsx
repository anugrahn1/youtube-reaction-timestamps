import { useState } from "react";
import YouTube from "react-youtube";
import type { YouTubeEvent } from "react-youtube";
import { SiYoutube } from "react-icons/si";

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

    const needsManualAlbum =
        artist.trim().toLowerCase() ===
            "unknown" ||
        album.trim().toLowerCase() ===
            "unknown";

    function handlePlayerReady(
        event: YouTubeEvent
    ) {
        setPlayer(event.target);
    }

    function jumpToTimestamp(
        timestamp: number
    ) {
        if (!player) {
            return;
        }

        player.seekTo(timestamp, true);
        player.playVideo();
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
        <section className="album-result">
            <div className="reaction-video">
                <div className="reaction-video-label">
                    Reaction video
                </div>

                <div className="reaction-video-player">
                    <YouTube
                        videoId={video_id}
                        title={video_title}
                        onReady={
                            handlePlayerReady
                        }
                        opts={{
                            playerVars: {
                                rel: 0,
                            },
                        }}
                    />
                </div>

                <div className="reaction-video-title">
                    {video_title}
                </div>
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
                    {needsManualAlbum ? (
                        <>
                            <div className="album-artist">
                                Album not identified
                            </div>

                            <h2>
                                Choose an album
                            </h2>

                            <div className="track-count">
                                We couldn't identify
                                the album from the
                                reaction video.
                            </div>
                        </>
                    ) : (
                        <>
                            <div className="album-artist">
                                {artist}
                            </div>

                            <h2>{album}</h2>

                            <div className="track-count">
                                {confirmed
                                    ? `${timestamps.length} tracks found`
                                    : `${track_count} tracks`}
                            </div>
                        </>
                    )}

                    {!needsManualAlbum &&
                        !confirmed &&
                        !processing && (
                            <button
                                className="confirm-album-button"
                                onClick={() =>
                                    onConfirmAlbum(
                                        album_url
                                    )
                                }
                            >
                                Use this album
                            </button>
                        )}

                    {processing && (
                        <div className="processing-message">
                            Finding timestamps...
                        </div>
                    )}

                    {!processing &&
                        !needsManualAlbum && (
                            <>
                                <button
                                    className="change-album-button"
                                    onClick={() =>
                                        setChangingAlbum(
                                            !changingAlbum
                                        )
                                    }
                                >
                                    Change album
                                </button>

                                {changingAlbum && (
                                    <div className="change-album-form">
                                        <input
                                            type="text"
                                            placeholder="Paste a YouTube Music album URL..."
                                            value={
                                                albumUrl
                                            }
                                            onChange={(
                                                event
                                            ) =>
                                                setAlbumUrl(
                                                    event
                                                        .target
                                                        .value
                                                )
                                            }
                                        />

                                        <button
                                            onClick={() => {
                                                if (
                                                    !albumUrl.trim()
                                                ) {
                                                    return;
                                                }

                                                onChangeAlbum(
                                                    albumUrl
                                                );

                                                setChangingAlbum(
                                                    false
                                                );
                                            }}
                                        >
                                            Use album
                                        </button>
                                    </div>
                                )}
                            </>
                        )}
                </div>
            </div>

            {needsManualAlbum &&
                !processing && (
                    <div className="album-confirmation">
                        <p>
                            Paste the YouTube
                            Music album URL
                            you want to use.
                        </p>

                        <div className="change-album-form">
                            <input
                                type="text"
                                placeholder="Paste a YouTube Music album URL..."
                                value={albumUrl}
                                onChange={(event) =>
                                    setAlbumUrl(
                                        event.target
                                            .value
                                    )
                                }
                            />

                            <button
                                onClick={() => {
                                    if (
                                        !albumUrl.trim()
                                    ) {
                                        return;
                                    }

                                    onChangeAlbum(
                                        albumUrl
                                    );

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
                    <div className="track-list">
                        {timestamps.map(
                            (track) => (
                                <button
                                    className="track"
                                    key={
                                        track.track_number
                                    }
                                    onClick={() =>
                                        jumpToTimestamp(
                                            track.timestamp
                                        )
                                    }
                                >
                                    <span className="track-number">
                                        {String(
                                            track.track_number
                                        ).padStart(
                                            2,
                                            "0"
                                        )}
                                    </span>

                                    <span className="track-time">
                                        {formatTimestamp(
                                            track.timestamp
                                        )}
                                    </span>

                                    <span className="track-name">
                                        {
                                            track.track
                                        }
                                    </span>
                                </button>
                            )
                        )}
                    </div>

                    <div className="result-note">
                        Click a song to jump to it
                        on YouTube.
                    </div>

                    <div className="result-actions">
                        <button
                            onClick={
                                handleCopy
                            }
                        >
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
                            <SiYoutube
                                size={15}
                            />

                            <span>
                                YouTube
                            </span>
                        </button>
                    </div>
                </>
            )}

            {!needsManualAlbum &&
                !confirmed &&
                !processing && (
                    <div className="album-confirmation">
                        <p>
                            Is this the album you
                            want to use?
                        </p>

                        <div className="album-track-preview">
                            {tracks
                                .map(
                                    (track) =>
                                        track.track
                                )
                                .join(" • ")}
                        </div>
                    </div>
                )}
        </section>
    );
}

export default AlbumResult;
