export type Theme = "light" | "dark";

declare global {
    interface Window {
        reactionAppearance?: {
            usesMacTitleBar: boolean;
            readTheme: () => Promise<Theme>;
            saveTheme: (theme: Theme) => void;
        };
    }
}

const themeKey = "reaction-timestamps-theme";

export async function readTheme(): Promise<Theme> {
    try {
        const stored = window.reactionAppearance
            ? await window.reactionAppearance.readTheme()
            : localStorage.getItem(themeKey);
        return stored === "dark" ? "dark" : "light";
    } catch {
        return "light";
    }
}

export function applyTheme(theme: Theme) {
    document.documentElement.dataset.theme = theme;
}

export function saveTheme(theme: Theme) {
    if (window.reactionAppearance) {
        window.reactionAppearance.saveTheme(theme);
        return;
    }

    try {
        localStorage.setItem(themeKey, theme);
    } catch {
        // The appearance still applies in the current tab if storage is unavailable.
    }
}
