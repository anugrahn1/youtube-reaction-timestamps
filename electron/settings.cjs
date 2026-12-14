const fs = require("node:fs");
const path = require("node:path");
const { randomUUID } = require("node:crypto");
const dotenv = require("dotenv");

const settingsKeys = ["YOUTUBE_COOKIES_BROWSER", "YOUTUBE_COOKIES_PROFILE", "YOUTUBE_COOKIES_FILE", "GEMINI_API_KEY"];
const assignment = /^[\t ]*(?:export[\t ]+)?([\w.-]+)(?:[\t ]*=[\t ]*|:[\t ]+)(?:'(?:\\'|[^'])*'|"(?:\\"|[^"])*"|`(?:\\`|[^`])*`|[^#\r\n]*)[\t ]*(?:#[^\r\n]*)?\r?$/gm;

function contentsOf(filename) {
    try {
        return fs.readFileSync(filename, "utf8");
    } catch (error) {
        if (error.code === "ENOENT") return "";
        throw error;
    }
}

function savedEnvironment(filename) {
    const values = dotenv.parse(contentsOf(filename));
    return Object.fromEntries(settingsKeys.filter(key => Object.hasOwn(values, key)).map(key => [key, values[key]]));
}

function readSettings(values) {
    const browser = values.YOUTUBE_COOKIES_BROWSER || "";
    const profile = values.YOUTUBE_COOKIES_PROFILE || "";
    const file = values.YOUTUBE_COOKIES_FILE || "";

    return {
        youtube: { method: file ? "file" : browser ? "browser" : "off", browser, profile, file },
        hasGeminiKey: Boolean(values.GEMINI_API_KEY),
    };
}

function settingText(key, value) {
    if (typeof value !== "string" || /[\0\r\n]/.test(value)) {
        throw new Error("Use a single line for each setting.");
    }

    for (const quote of ["'", "\"", "`", ""]) {
        const line = `${key}=${quote}${value}${quote}`;
        if (dotenv.parse(line)[key] === value) return line;
    }
    throw new Error("This value contains a combination of quotes the settings file cannot store.");
}

function saveSettings(filename, update) {
    if (!update || typeof update !== "object") throw new Error("Settings could not be read.");

    const changes = {};
    if (Object.hasOwn(update, "geminiKey")) {
        changes.GEMINI_API_KEY = update.geminiKey === null ? "" : update.geminiKey;
    }

    if (update.youtube) {
        const { method, browser, profile, file } = update.youtube;
        if (method === "browser" && (typeof browser !== "string" || !/^[a-z][a-z0-9-]*$/.test(browser))) {
            throw new Error("Choose a browser to use for YouTube sign-in.");
        }
        if (method === "file" && (typeof file !== "string" || !path.isAbsolute(file))) {
            throw new Error("Choose a cookies file to use for YouTube sign-in.");
        }
        if (!["off", "browser", "file"].includes(method)) throw new Error("Choose a YouTube sign-in method.");

        changes.YOUTUBE_COOKIES_BROWSER = method === "browser" ? browser : "";
        changes.YOUTUBE_COOKIES_PROFILE = method === "browser" ? profile : "";
        changes.YOUTUBE_COOKIES_FILE = method === "file" ? file : "";
    }

    const previous = contentsOf(filename);
    const values = dotenv.parse(previous);
    const keys = Object.keys(changes).filter(key => values[key] !== changes[key]);
    if (!keys.length) return false;

    const managed = new Set(keys);
    const remaining = previous.replace(assignment, (line, key) => managed.has(key) ? "" : line);
    const newLines = keys.map(key => settingText(key, changes[key]));
    const next = [remaining.trimEnd(), ...newLines, ""].filter((line, index) => index > 0 || line).join("\n");
    const parsed = dotenv.parse(next);
    for (const key of new Set([...Object.keys(values), ...keys])) {
        const expected = managed.has(key) ? changes[key] : values[key];
        if (parsed[key] !== expected) throw new Error("An existing setting could not be updated safely.");
    }

    const temporary = `${filename}.${randomUUID()}.tmp`;
    fs.writeFileSync(temporary, next, { encoding: "utf8", mode: 0o600, flag: "wx" });
    try {
        fs.renameSync(temporary, filename);
    } finally {
        fs.rmSync(temporary, { force: true });
    }
    return true;
}

module.exports = { readSettings, saveSettings, savedEnvironment };
