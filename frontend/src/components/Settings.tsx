import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { LuChevronDown, LuX } from "react-icons/lu";
import type { DesktopSettings, DesktopSettingsBridge, SettingsUpdate, YouTubeSettings } from "../desktopSettings";

const browsers = [
    ["chrome", "Google Chrome"],
    ["safari", "Safari"],
    ["firefox", "Firefox"],
    ["edge", "Microsoft Edge"],
    ["brave", "Brave"],
    ["chromium", "Chromium"],
    ["opera", "Opera"],
    ["vivaldi", "Vivaldi"],
    ["whale", "Whale"],
];

type SettingsProps = {
    bridge: DesktopSettingsBridge;
    onClose: () => void;
};

function Settings({ bridge, onClose }: SettingsProps) {
    const dialog = useRef<HTMLDialogElement>(null);
    const [saved, setSaved] = useState<DesktopSettings | null>(null);
    const [youtube, setYouTube] = useState<YouTubeSettings | null>(null);
    const [geminiKey, setGeminiKey] = useState("");
    const [removeKey, setRemoveKey] = useState(false);
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
        dialog.current?.showModal();
    }, []);

    useEffect(() => {
        let active = true;
        bridge.read().then((result) => {
            if (!active) return;
            if ("error" in result) {
                setError(result.error);
                return;
            }
            setSaved(result);
            setYouTube(result.youtube);
        }).catch(() => {
            if (active) setError("Could not load settings. Close this window and try again.");
        });
        return () => { active = false; };
    }, [bridge]);

    const youtubeChanged = saved && youtube && (
        youtube.method !== saved.youtube.method
        || (youtube.method === "browser" && (
            youtube.browser !== saved.youtube.browser || youtube.profile !== saved.youtube.profile
        ))
        || (youtube.method === "file" && youtube.file !== saved.youtube.file)
    );
    const dirty = Boolean(youtubeChanged || geminiKey.trim() || removeKey);

    async function chooseCookiesFile() {
        setBusy(true);
        setError("");
        try {
            const file = await bridge.pickCookies();
            if (file) setYouTube(current => current && { ...current, file });
        } catch {
            setError("Could not open the file picker. Try choosing the file again.");
        } finally {
            setBusy(false);
        }
    }

    async function save(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (busy || !dirty || !youtube) return;

        if (youtube.method === "file" && !youtube.file) {
            setError("Choose a cookies file before saving.");
            return;
        }

        const update: SettingsUpdate = {};
        if (youtubeChanged) update.youtube = youtube;
        if (removeKey) update.geminiKey = null;
        else if (geminiKey.trim()) update.geminiKey = geminiKey.trim();

        setBusy(true);
        setError("");
        try {
            const result = await bridge.save(update);
            if ("error" in result) {
                setError(result.error);
                return;
            }
            setSaved(result);
            setYouTube(result.youtube);
            setGeminiKey("");
            setRemoveKey(false);
        } catch {
            setError("Could not save settings. Try again.");
        } finally {
            setBusy(false);
        }
    }

    return (
        <dialog
            className="settings-dialog"
            ref={dialog}
            aria-labelledby="settings-heading"
            onClose={onClose}
            onCancel={(event) => { if (busy) event.preventDefault(); }}
        >
            <header className="settings-header">
                <h2 id="settings-heading">Settings</h2>
                <button
                    className="button button-secondary settings-close"
                    type="button"
                    aria-label="Close settings"
                    onClick={() => dialog.current?.close()}
                    disabled={busy}
                >
                    <LuX aria-hidden="true" />
                </button>
            </header>

            <form onSubmit={save}>
                <div className="settings-content">
                    {!saved && !error && <p role="status">Loading settings…</p>}
                    {saved && youtube && (
                        <>
                            <section className="settings-section" aria-labelledby="youtube-settings-heading">
                                <h3 id="youtube-settings-heading">YouTube sign-in</h3>
                                <p>Use a signed-in session for age-restricted videos your account can play.</p>

                                <div className="settings-field">
                                    <label className="field-label" htmlFor="settings-sign-in">Sign-in method</label>
                                    <div className="settings-select">
                                        <select
                                            className="text-input"
                                            id="settings-sign-in"
                                            value={youtube.method}
                                            onChange={(event) => {
                                                setError("");
                                                setYouTube({
                                                    ...youtube,
                                                    method: event.target.value as YouTubeSettings["method"],
                                                    browser: youtube.browser || "chrome",
                                                });
                                            }}
                                        >
                                            <option value="off">Off</option>
                                            <option value="browser">Use a browser session</option>
                                            <option value="file">Use a cookies file</option>
                                        </select>
                                        <LuChevronDown aria-hidden="true" />
                                    </div>
                                </div>

                                {youtube.method === "browser" && (
                                    <div className="settings-browser-fields">
                                        <div className="settings-field">
                                            <label className="field-label" htmlFor="settings-browser">Browser</label>
                                            <div className="settings-select">
                                                <select
                                                    className="text-input"
                                                    id="settings-browser"
                                                    value={youtube.browser}
                                                    onChange={(event) => setYouTube({ ...youtube, browser: event.target.value, profile: "" })}
                                                >
                                                    {browsers.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                                                    {!browsers.some(([value]) => value === youtube.browser) && (
                                                        <option value={youtube.browser}>{youtube.browser}</option>
                                                    )}
                                                </select>
                                                <LuChevronDown aria-hidden="true" />
                                            </div>
                                        </div>
                                        {youtube.browser !== "safari" && (
                                            <div className="settings-field">
                                                <label className="field-label" htmlFor="settings-profile">Browser profile <span>(optional)</span></label>
                                                <input
                                                    className="text-input"
                                                    id="settings-profile"
                                                    value={youtube.profile}
                                                    placeholder="Default profile"
                                                    aria-describedby="profile-help"
                                                    onChange={(event) => setYouTube({ ...youtube, profile: event.target.value })}
                                                />
                                                <p className="settings-help" id="profile-help">{youtube.browser === "chrome"
                                                    ? "For another Chrome profile, find its folder name at chrome://version."
                                                    : "Enter the profile name or folder for the account you use on YouTube."}</p>
                                            </div>
                                        )}
                                    </div>
                                )}

                                {youtube.method === "file" && (
                                    <div className="settings-field">
                                        <p className="field-label">YouTube cookies file</p>
                                        <div className="settings-file-row">
                                            <span className="settings-file-name" id="cookies-file-name" title={youtube.file}>
                                                {youtube.file.split("/").at(-1) || "No file chosen"}
                                            </span>
                                            <button
                                                className="button button-secondary"
                                                type="button"
                                                aria-describedby="cookies-file-name cookies-help"
                                                onClick={chooseCookiesFile}
                                                disabled={busy}
                                            >
                                                Choose file…
                                            </button>
                                        </div>
                                        <p className="settings-help" id="cookies-help">Choose a local Netscape-format cookies file.</p>
                                    </div>
                                )}
                            </section>

                            <section className="settings-section" aria-labelledby="gemini-settings-heading">
                                <h3 id="gemini-settings-heading">Gemini album lookup</h3>
                                <p>Optional fallback when the video title and description don’t identify the album.</p>
                                <div className="settings-field">
                                    <label className="field-label" htmlFor="settings-gemini">Gemini API key</label>
                                    <div className="settings-file-row">
                                        <input
                                            className="text-input"
                                            id="settings-gemini"
                                            type="password"
                                            autoComplete="new-password"
                                            spellCheck={false}
                                            placeholder={saved.hasGeminiKey && !removeKey ? "Key saved. Enter a new key to replace it." : "Enter an API key"}
                                            value={geminiKey}
                                            onChange={(event) => {
                                                setRemoveKey(false);
                                                setGeminiKey(event.target.value);
                                            }}
                                        />
                                        {saved.hasGeminiKey && (
                                            <button
                                                className="button button-secondary"
                                                type="button"
                                                onClick={() => {
                                                    setGeminiKey("");
                                                    setRemoveKey(!removeKey);
                                                }}
                                            >
                                                {removeKey ? "Keep saved key" : "Remove key"}
                                            </button>
                                        )}
                                    </div>
                                    {removeKey && <p className="settings-help" role="status">The saved key will be removed when you save changes.</p>}
                                </div>
                            </section>
                        </>
                    )}
                    {error && <p className="message" role="alert">{error}</p>}
                </div>

                {saved && (
                    <footer className="settings-footer">
                        <p className="settings-help" role="status">
                            {saved.needsRestart && !dirty ? "Settings saved. Restart to apply." : "Changes take effect after restarting."}
                        </p>
                        {saved.needsRestart && !dirty ? (
                            <button className="button button-primary" type="button" onClick={() => bridge.restart()}>
                                Restart app
                            </button>
                        ) : (
                            <button className="button button-primary" type="submit" disabled={busy || !dirty}>
                                Save changes
                            </button>
                        )}
                    </footer>
                )}
            </form>
        </dialog>
    );
}

export default Settings;
