function HowItWorks() {
    return (
        <main className="how-it-works">
            <section className="how-hero">
                <h1>
                    Finding songs in a reaction
                </h1>

                <p>
                    Paste a reaction video and we figure out where
                    the songs from the album show up.
                </p>
            </section>

            <ol className="how-steps">
                <li>
                    <h2>
                        Figure out the album
                    </h2>

                    <p>
                        We look at the video's title and description
                        to figure out which artist and album the
                        reactor is listening to.
                    </p>
                </li>

                <li>
                    <h2>
                        Get the songs
                    </h2>

                    <p>
                        We find the album on YouTube Music and grab
                        its tracklist. We also use those recordings
                        as the songs we'll look for in the reaction.
                    </p>
                </li>

                <li>
                    <h2>
                        Make fingerprints
                    </h2>

                    <p>
                        Each song is turned into an audio fingerprint
                        and added to a database. This gives us something
                        to compare the reaction against.
                    </p>
                </li>

                <li>
                    <h2>
                        Go through the reaction
                    </h2>

                    <p>
                        The reaction is broken into overlapping pieces
                        of audio. Each piece is checked against the
                        fingerprint database to see if it contains one
                        of the album's songs.
                    </p>
                </li>

                <li>
                    <h2>
                        Work out where the song starts
                    </h2>

                    <p>
                        A match tells us where that part of the song
                        appears in both the reaction and the original
                        recording. From those two positions, we can
                        work backwards to estimate the song's start time.
                    </p>

                    <div className="formula">
                        <span>
                            reaction position
                        </span>

                        <span className="formula-symbol">
                            −
                        </span>

                        <span>
                            reference position
                        </span>

                        <span className="formula-symbol">
                            =
                        </span>

                        <strong>
                            song start
                        </strong>
                    </div>
                </li>

                <li>
                    <h2>
                        Throw out bad matches
                    </h2>

                    <p>
                        Some matches are too short to use, and some
                        would put the song before the beginning of the
                        reaction. Those matches are ignored.
                    </p>
                </li>

                <li>
                    <h2>
                        Put it all together
                    </h2>

                    <p>
                        The remaining matches are lined up with the
                        album's tracklist and shown in order.
                    </p>

                    <ol className="simple-pipeline" aria-label="Matching pipeline">
                        <li>YouTube video</li>
                        <li>Album</li>
                        <li>Audio matching</li>
                        <li>Timestamps</li>
                    </ol>

                    <p>
                        Click a song and the YouTube player jumps
                        straight to its estimated starting point.
                    </p>
                </li>
            </ol>
        </main>
    );
}

export default HowItWorks;
