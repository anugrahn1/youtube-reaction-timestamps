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

type Track = {
    track_number: number;
    track: string;
    timestamp: number;
};

type TimestampResult = {
    video_id: string;
    video_title: string;
    artist: string;
    album: string;
    album_art_url: string | null;
    timestamps: Track[];
};

function Home() {
    const [result, setResult] =
        useState<TimestampResult | null>(() => {
            const saved = localStorage.getItem(
                "timestamp-result"
            );

            if (!saved) {
                return null;
            }

            return JSON.parse(saved);
        });

    function handleResult(
        data: TimestampResult
    ) {
        localStorage.setItem(
            "timestamp-result",
            JSON.stringify(data)
        );

        setResult(data);
    }

    return (
        <>
            <Generator
                onResult={handleResult}
            />

            {result && (
                <AlbumResult
                    video_id={result.video_id}
                    video_title={result.video_title}
                    artist={result.artist}
                    album={result.album}
                    album_art_url={result.album_art_url}
                    timestamps={result.timestamps}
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
                        element={<HowItWorks />}
                    />
                </Routes>
            </div>
        </BrowserRouter>
    );
}

export default App;
