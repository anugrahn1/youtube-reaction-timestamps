import { useState } from "react";

import Header from "./components/Header";
import Generator from "./components/Generator";
import AlbumResult from "./components/AlbumResult";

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

function App() {
    const [result, setResult] = useState<TimestampResult | null>(null);

    return (
        <div className="page">
            <Header />

            <Generator onResult={setResult} />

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
        </div>
    );
}

export default App;
