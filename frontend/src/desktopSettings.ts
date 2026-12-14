export type SignInMethod = "off" | "browser" | "file";

export type YouTubeSettings = {
    method: SignInMethod;
    browser: string;
    profile: string;
    file: string;
};

export type DesktopSettings = {
    youtube: YouTubeSettings;
    hasGeminiKey: boolean;
    needsRestart: boolean;
};

export type SettingsUpdate = {
    youtube?: YouTubeSettings;
    geminiKey?: string | null;
};

type SettingsResult = DesktopSettings | { error: string };

export interface DesktopSettingsBridge {
    read: () => Promise<SettingsResult>;
    save: (update: SettingsUpdate) => Promise<SettingsResult>;
    pickCookies: () => Promise<string | null>;
    restart: () => void;
    onOpen: (callback: () => void) => () => void;
}

declare global {
    interface Window {
        reactionSettings?: DesktopSettingsBridge;
    }
}
