import { useState } from "react";
import { post } from "../api";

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
    needs_manual_album: boolean;
};

type GeneratorProps = {
    onAlbum: (data: AlbumResult, url: string) => void;
    disabled: boolean;
};

function Generator({
    onAlbum,
    disabled,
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
            const data = await post<AlbumResult>("album", url.trim());
            onAlbum(data, url.trim());
            setMessage("");
        } catch (error) {
            setMessage(error instanceof Error ? error.message : "Album lookup failed.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <section className="generator-section" aria-labelledby="generator-heading">
            <div className="intro">
                <h1 id="generator-heading">Song timestamps</h1>
                <p>Jump straight to songs in a YouTube album reaction</p>
            </div>

            <div className="generator-form">
                <label className="field-label" htmlFor="reaction-url">YouTube video URL</label>
                <div className="field-row">
                    <input
                        id="reaction-url"
                        className="text-input"
                        type="url"
                        placeholder="Paste a YouTube URL..."
                        value={url}
                        onChange={(event) => setUrl(event.target.value)}
                    />
                    <button
                        className="button button-primary generate-button"
                        onClick={handleSubmit}
                        disabled={loading || disabled}
                    >
                        {loading ? "Identifying..." : "Find timestamps"}
                    </button>
                </div>
            </div>

            <p className="example">Works best with full album reactions.</p>
            {message && <p className="message" role="status">{message}</p>}
        </section>
    );
}

export default Generator;
