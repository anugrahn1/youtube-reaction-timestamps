import { useEffect, useState } from "react";
import {
    HashRouter,
    Routes,
    Route,
} from "react-router-dom";

import Header from "./components/Header";
import Generator from "./components/Generator";
import AlbumResult from "./components/AlbumResult";
import HowItWorks from "./components/HowItWorks";
import Settings from "./components/Settings";

import { post } from "./api";
import { applyTheme, saveTheme } from "./theme";
import type { Theme } from "./theme";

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

    const [message, setMessage] = useState("");
    const [youtubeUrl, setYoutubeUrl] = useState("");

    function handleAlbum(
        data: AlbumResultData, url: string
    ) {
        setAlbum(data);
        setYoutubeUrl(url);
        setMessage("");
        setTimestamps([]);
    }

    async function generate(
        albumUrl: string | null
    ) {
        if (!youtubeUrl) {
            return;
        }

        setProcessing(true);

        setMessage("");
        try {
            const data = await post<TimestampResult>("timestamps", youtubeUrl, albumUrl);
            setTimestamps(data.timestamps);
            if (!data.timestamps.length) setMessage("No matching tracks were found.");
        } catch (error) {
            setMessage(error instanceof Error ? error.message : "Timestamp generation failed.");
        } finally {
            setProcessing(false);
        }
    }

    async function handleChangeAlbum(
        albumUrl: string
    ) {
        if (!youtubeUrl) {
            return;
        }

        setProcessing(true);
        setTimestamps([]);

        setMessage("");
        try {
            setAlbum(await post<AlbumResultData>("album", youtubeUrl, albumUrl));
            await generate(albumUrl);
        } catch (error) {
            setMessage(error instanceof Error ? error.message : "Album lookup failed.");
            setProcessing(false);
        }
    }

    return (
        <main className="main-workspace">
            <Generator
                onAlbum={handleAlbum}
                disabled={processing}
            />

            {message && <div className="message" role="status">{message}</div>}

            {album && (
                <AlbumResult
                    key={album.video_id}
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
        </main>
    );
}

function App({ initialTheme }: { initialTheme: Theme }) {
    const [theme, setTheme] = useState(initialTheme);
    const bridge = window.reactionSettings;
    const [settingsOpen, setSettingsOpen] = useState(() => Boolean(
        bridge && new URLSearchParams(window.location.search).has("settings")
    ));

    useEffect(() => {
        if (!bridge) return;

        const url = new URL(window.location.href);
        if (url.searchParams.has("settings")) {
            url.searchParams.delete("settings");
            window.history.replaceState(window.history.state, "", url);
        }

        return bridge.onOpen(() => setSettingsOpen(true));
    }, [bridge]);

    function toggleTheme() {
        const nextTheme = theme === "dark" ? "light" : "dark";
        applyTheme(nextTheme);
        setTheme(nextTheme);
        saveTheme(nextTheme);
    }

    return (
        <HashRouter>
            <div className="page">
                <Header
                    darkMode={theme === "dark"}
                    onToggleTheme={toggleTheme}
                    onOpenSettings={bridge ? () => setSettingsOpen(true) : undefined}
                />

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

                {bridge && settingsOpen && <Settings bridge={bridge} onClose={() => setSettingsOpen(false)} />}
            </div>
        </HashRouter>
    );
}

export default App;
