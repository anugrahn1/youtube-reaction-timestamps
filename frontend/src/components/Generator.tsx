import { useState } from "react";

type Track = {
    track_number: number;
    track: string;
    timestamp: number;
};

type TimestampResult = {
    video_id: string;
    artist: string;
    album: string;
    timestamps: Track[];
};

type GeneratorProps = {
    onResult: (data: TimestampResult) => void;
};

function Generator({ onResult }: GeneratorProps) {
    const [url, setUrl] = useState(
        () => localStorage.getItem("youtube-url") || ""
    );
    const [message, setMessage] = useState("");
    const [loading, setLoading] = useState(false);

    async function handleSubmit() {
        if (!url.trim()) {
            setMessage("Please paste a YouTube URL.");
            return;
        }

        if (!url.includes("youtube.com") && !url.includes("youtu.be")) {
            setMessage("Please enter a valid YouTube URL.");
            return;
        }

        localStorage.setItem(
            "youtube-url",
            url
        );

        setLoading(true);
        setMessage("Finding timestamps...");

        try {
            const response = await fetch(
                `http://127.0.0.1:8000/timestamps?url=${encodeURIComponent(url)}`,
                {
                    method: "POST",
                }
            );

            const data = await response.json();

            console.log("Status:", response.status);
            console.log("Response:", data);

            onResult(data);

            setLoading(false);
            setMessage("Finished!");
        } catch (error) {
            console.error("Request failed:", error);

            setLoading(false);
            setMessage("Something went wrong.");
        }
    }

    return (
        <section className="generator-section">
            <div className="intro">
                <h1>Find the songs in a reaction.</h1>

                <p>
                    Paste a YouTube reaction video and get the timestamps.
                </p>
            </div>

            <div className="generator-form">
                <input
                    className="url-input"
                    type="text"
                    placeholder="Paste a YouTube URL..."
                    value={url}
                    onChange={(event) => setUrl(event.target.value)}
                />

                <button
                    className="generate-button"
                    onClick={handleSubmit}
                    disabled={loading}
                >
                    {loading ? "Finding..." : "Find timestamps"}
                </button>
            </div>

            {message && <div className="message">{message}</div>}

            <div className="example">
                Works best with full album reactions.
            </div>
        </section>
    );
}

export default Generator;
