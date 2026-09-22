function HowItWorks() {
    return (
        <main className="how-it-works">
            <section className="how-hero">
                <div className="eyebrow">
                    How it works
                </div>

                <h1>
                    Finding songs in a reaction
                </h1>

                <p>
                    Paste a reaction video and we figure out where
                    the songs from the album show up.
                </p>
            </section>

            <section className="how-section">
                <div className="section-label">
                    01
                </div>

                <div className="section-content">
                    <h2>
                        Figure out the album
                    </h2>

                    <p>
                        We look at the video's title and description
                        to figure out which artist and album the
                        reactor is listening to.
                    </p>
                </div>
            </section>

            <section className="how-section">
                <div className="section-label">
                    02
                </div>

                <div className="section-content">
                    <h2>
                        Get the songs
                    </h2>

                    <p>
                        We find the album on YouTube Music and grab
                        its tracklist. We also use those recordings
                        as the songs we'll look for in the reaction.
                    </p>
                </div>
            </section>

            <section className="how-section">
                <div className="section-label">
                    03
                </div>

                <div className="section-content">
                    <h2>
                        Make fingerprints
                    </h2>

                    <p>
                        Each song is turned into an audio fingerprint
                        and added to a database. This gives us something
                        to compare the reaction against.
                    </p>
                </div>
            </section>

            <section className="how-section">
                <div className="section-label">
                    04
                </div>

                <div className="section-content">
                    <h2>
                        Go through the reaction
                    </h2>

                    <p>
                        The reaction is broken into overlapping pieces
                        of audio. Each piece is checked against the
                        fingerprint database to see if it contains one
                        of the album's songs.
                    </p>
                </div>
            </section>

            <section className="how-section">
                <div className="section-label">
                    05
                </div>

                <div className="section-content">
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
                </div>
            </section>

            <section className="how-section">
                <div className="section-label">
                    06
                </div>

                <div className="section-content">
                    <h2>
                        Throw out bad matches
                    </h2>

                    <p>
                        Some matches are too short to use, and some
                        would put the song before the beginning of the
                        reaction. Those matches are ignored.
                    </p>
                </div>
            </section>

            <section className="how-section how-final">
                <div className="section-label">
                    07
                </div>

                <div className="section-content">
                    <h2>
                        Put it all together
                    </h2>

                    <p>
                        The remaining matches are lined up with the
                        album's tracklist and shown in order.
                    </p>

                    <div className="simple-pipeline">
                        <div>
                            YouTube video
                        </div>

                        <span>→</span>

                        <div>
                            Album
                        </div>

                        <span>→</span>

                        <div>
                            Audio matching
                        </div>

                        <span>→</span>

                        <div>
                            Timestamps
                        </div>
                    </div>

                    <p>
                        Click a song and the YouTube player jumps
                        straight to its estimated starting point.
                    </p>
                </div>
            </section>
        </main>
    );
}

export default HowItWorks;
