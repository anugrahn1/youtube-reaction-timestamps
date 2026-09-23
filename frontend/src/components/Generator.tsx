import { useState } from "react";

type Track = {
    track_number: number;
    track: string;
};

type AlbumResult = {
    video_id: string;
    video_title: string;
    artist: string;
    album: string;
    album_art_url: string | null;
    track_count: number;
    album_url: string | null;
    tracks: Track[];
};

type GeneratorProps = {
    onAlbum: (data: AlbumResult) => void;
};

function Generator({
    onAlbum,
}: GeneratorProps) {
    const [url, setUrl] = useState(
        () =>
            localStorage.getItem(
                "youtube-url"
            ) || ""
    );

    const [message, setMessage] =
        useState("");

    const [loading, setLoading] =
        useState(false);

    async function handleSubmit() {
        if (!url.trim()) {
            setMessage(
                "Please paste a YouTube URL."
            );
            return;
        }

        if (
            !url.includes("youtube.com") &&
            !url.includes("youtu.be")
        ) {
            setMessage(
                "Please enter a valid YouTube URL."
            );
            return;
        }

        localStorage.setItem(
            "youtube-url",
            url
        );

        setLoading(true);
        setMessage(
            "Identifying the album..."
        );

        try {
            const response = await fetch(
                `http://127.0.0.1:8000/album?url=${encodeURIComponent(
                    url
                )}`,
                {
                    method: "POST",
                }
            );

            const data =
                await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail ||
                        "Failed to identify album."
                );
            }

            onAlbum(data);

            setMessage(
                "Album identified. Confirm the album below."
            );
        } catch (error) {
            console.error(
                "Request failed:",
                error
            );

            setMessage(
                "Something went wrong."
            );
        } finally {
            setLoading(false);
        }
    }

    return (
        <section className="generator-section">
            <div className="intro">
                <h1>
                    Find the songs in a reaction.
                </h1>

                <p>
                    Paste a YouTube reaction
                    video and get the timestamps.
                </p>
            </div>

            <div className="generator-form">
                <input
                    className="url-input"
                    type="text"
                    placeholder="Paste a YouTube URL..."
                    value={url}
                    onChange={(event) =>
                        setUrl(
                            event.target.value
                        )
                    }
                />

                <button
                    className="generate-button"
                    onClick={handleSubmit}
                    disabled={loading}
                >
                    {loading
                        ? "Identifying..."
                        : "Find timestamps"}
                </button>
            </div>

            {message && (
                <div className="message">
                    {message}
                </div>
            )}

            <div className="example">
                Works best with full album
                reactions.
            </div>
        </section>
    );
}

export default Generator;
