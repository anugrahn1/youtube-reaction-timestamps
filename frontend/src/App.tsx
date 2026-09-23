import { useState } from "react";
import {
    BrowserRouter,
    Routes,
    Route,
} from "react-router-dom";

import Header from "./components/Header";
import Generator from "./components/Generator";
import AlbumResult from "./components/AlbumResult";
import HowItWorks from "./components/HowItWorks";

const API_URL =
    import.meta.env.VITE_API_URL ||
    "http://127.0.0.1:8000";

type Track = {
    track_number: number;
    track: string;
};

type TimestampTrack = Track & {
    timestamp: number;
};

type AlbumResultData = {
    video_id: string;
    video_title: string;
    artist: string;
    album: string;
    album_art_url: string | null;
    track_count: number;
    album_url: string | null;
    tracks: Track[];
};

type TimestampResult = {
    video_id: string;
    video_title: string;
    artist: string;
    album: string;
    album_art_url: string | null;
    timestamps: TimestampTrack[];
};

function Home() {
    const [album, setAlbum] =
        useState<AlbumResultData | null>(
            null
        );

    const [timestamps, setTimestamps] =
        useState<TimestampTrack[]>([]);

    const [processing, setProcessing] =
        useState(false);

    async function handleAlbum(
        data: AlbumResultData
    ) {
        setAlbum(data);
        setTimestamps([]);
    }

    async function generate(
        albumUrl: string | null
    ) {
        const youtubeUrl =
            localStorage.getItem(
                "youtube-url"
            );

        if (!youtubeUrl) {
            return;
        }

        setProcessing(true);

        try {
            const query = albumUrl
                ? `?url=${encodeURIComponent(
                      youtubeUrl
                  )}&album_url=${encodeURIComponent(
                      albumUrl
                  )}`
                : `?url=${encodeURIComponent(
                      youtubeUrl
                  )}`;

            const response = await fetch(
                `${API_URL}/timestamps${query}`,
                {
                    method: "POST",
                }
            );

            const data: TimestampResult =
                await response.json();

            setTimestamps(
                data.timestamps
            );

            localStorage.setItem(
                "timestamp-result",
                JSON.stringify(data)
            );
        } catch (error) {
            console.error(
                "Request failed:",
                error
            );
        } finally {
            setProcessing(false);
        }
    }

    async function handleChangeAlbum(
        albumUrl: string
    ) {
        const youtubeUrl =
            localStorage.getItem(
                "youtube-url"
            );

        if (!youtubeUrl) {
            return;
        }

        setProcessing(true);
        setTimestamps([]);

        try {
            const response = await fetch(
                `${API_URL}/album?url=${encodeURIComponent(
                    youtubeUrl
                )}&album_url=${encodeURIComponent(
                    albumUrl
                )}`,
                {
                    method: "POST",
                }
            );

            const data: AlbumResultData =
                await response.json();

            setAlbum(data);

            await generate(albumUrl);
        } catch (error) {
            console.error(
                "Request failed:",
                error
            );

            setProcessing(false);
        }
    }

    return (
        <>
            <Generator
                onAlbum={handleAlbum}
            />

            {album && (
                <AlbumResult
                    video_id={album.video_id}
                    video_title={
                        album.video_title
                    }
                    artist={album.artist}
                    album={album.album}
                    album_art_url={
                        album.album_art_url
                    }
                    track_count={
                        album.track_count
                    }
                    album_url={
                        album.album_url
                    }
                    tracks={album.tracks}
                    timestamps={timestamps}
                    onConfirmAlbum={generate}
                    onChangeAlbum={
                        handleChangeAlbum
                    }
                    processing={processing}
                />
            )}
        </>
    );
}

function App() {
    return (
        <BrowserRouter>
            <div className="page">
                <Header />

                <Routes>
                    <Route
                        path="/"
                        element={<Home />}
                    />

                    <Route
                        path="/how-it-works"
                        element={
                            <HowItWorks />
                        }
                    />
                </Routes>
            </div>
        </BrowserRouter>
    );
}

export default App;
