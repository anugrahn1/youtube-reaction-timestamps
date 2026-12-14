const { app, BrowserWindow, Menu, dialog, ipcMain, nativeTheme, session, shell } = require("electron");
const { spawn } = require("node:child_process");
const { randomBytes } = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");
const { createInterface } = require("node:readline");
const { setTimeout: delay } = require("node:timers/promises");
const dotenv = require("dotenv");
const { readSettings, saveSettings, savedEnvironment } = require("./settings.cjs");

const project = path.resolve(__dirname, "..");
const backendDir = path.join(project, "backend");
const resources = app.isPackaged ? process.resourcesPath : null;
const dataDir = app.getPath("userData");
const settingsFile = path.join(dataDir, "settings.txt");
const appearanceFile = path.join(dataDir, "appearance.txt");
const logPath = path.join(app.getPath("logs"), "backend.log");
const token = randomBytes(32).toString("hex");

let backend;
let mainWindow;
let origin;
let quitting = false;
let settingsPending = false;
let chosenCookiesFile;

function log(message) {
    try {
        fs.appendFileSync(logPath, message);
    } catch (error) {
        console.error(error);
    }
}

function isAppFrame({ sender, senderFrame }) {
    return sender === mainWindow?.webContents
        && senderFrame !== null
        && senderFrame === sender.mainFrame
        && senderFrame.url.startsWith(`${origin}/`);
}

function readAppearance() {
    try {
        return fs.readFileSync(appearanceFile, "utf8").trim() === "dark" ? "dark" : "light";
    } catch (error) {
        if (error.code !== "ENOENT") log(`Appearance read failed: ${error.message}\n`);
        return "light";
    }
}

ipcMain.handle("appearance:read", (event) => isAppFrame(event) ? readAppearance() : "light");

ipcMain.on("appearance:save", (event, theme) => {
    if (!isAppFrame(event) || (theme !== "light" && theme !== "dark")) return;

    if (process.platform === "darwin") nativeTheme.themeSource = theme;
    const temporaryFile = `${appearanceFile}.tmp`;
    try {
        fs.writeFileSync(temporaryFile, theme, { mode: 0o600 });
        fs.renameSync(temporaryFile, appearanceFile);
    } catch (error) {
        log(`Appearance save failed: ${error.message}\n`);
    }
});

ipcMain.handle("settings:read", (event) => {
    if (!isAppFrame(event)) return { error: "Settings are unavailable." };
    try {
        return { ...readSettings(backendEnvironment(true)), needsRestart: settingsPending };
    } catch {
        return { error: "Could not open the desktop settings. Check that the settings file is readable." };
    }
});

ipcMain.handle("settings:save", (event, update) => {
    if (!isAppFrame(event)) return { error: "Settings are unavailable." };
    try {
        if (update?.youtube?.method === "file" && update.youtube.file !== chosenCookiesFile
            && update.youtube.file !== backendEnvironment(true).YOUTUBE_COOKIES_FILE) {
            return { error: "Choose the YouTube cookies file with the file picker first." };
        }
        if (saveSettings(settingsFile, update)) settingsPending = true;
        return { ...readSettings(backendEnvironment(true)), needsRestart: settingsPending };
    } catch (error) {
        return { error: error.code ? "Could not save the desktop settings. Check that the settings folder is writable." : error.message };
    }
});

ipcMain.handle("settings:pick-cookies", async (event) => {
    if (!isAppFrame(event)) return null;
    const result = await dialog.showOpenDialog(mainWindow, {
        title: "Choose a YouTube cookies file",
        buttonLabel: "Choose file",
        properties: ["openFile"],
    });
    if (result.canceled) return null;
    chosenCookiesFile = result.filePaths[0];
    return chosenCookiesFile;
});

ipcMain.on("settings:restart", (event) => {
    if (!isAppFrame(event) || !settingsPending || quitting) return;
    app.relaunch();
    app.quit();
});

function fail(message) {
    if (quitting) return;
    dialog.showErrorBox("YouTube Reaction Timestamps", `${message}\n\nLog file: ${logPath}`);
    app.quit();
}

function backendEnvironment(requireReadableSettings = false) {
    const envFiles = [settingsFile, path.join(dataDir, ".env")];
    if (!resources) envFiles.push(path.join(project, ".env"));
    const env = { ...process.env };
    dotenv.config({ path: envFiles, processEnv: env, quiet: true });
    try {
        return { ...env, ...savedEnvironment(settingsFile) };
    } catch (error) {
        if (requireReadableSettings) throw error;
        log(`Could not read desktop settings: ${error.message}\n`);
        return env;
    }
}

function startBackend() {
    const cwd = resources || backendDir;
    const executable = resources
        ? path.join(resources, "reaction-timestamps-backend", "reaction-timestamps-backend")
        : path.join(backendDir, ".venv", "bin", "python");
    const args = resources ? [] : [path.join(backendDir, "run_server.py")];
    const frontend = resources
        ? path.join(resources, "dist")
        : path.join(project, "frontend", "dist");

    backend = spawn(executable, args, {
        cwd,
        detached: true,
        stdio: ["pipe", "pipe", "pipe"],
        env: {
            ...backendEnvironment(),
            ELECTRON_RUN_AS_NODE: "1",
            PYTHONUNBUFFERED: "1",
            REACTION_TIMESTAMPS_NODE: process.execPath,
            REACTION_TIMESTAMPS_DATA: dataDir,
            REACTION_TIMESTAMPS_RESOURCES: resources || "",
            REACTION_TIMESTAMPS_FRONTEND: frontend,
            REACTION_TIMESTAMPS_TOKEN: token,
        },
    });
    backend.stdin.on("error", () => {});
    backend.stderr.on("data", log);

    return new Promise((resolve, reject) => {
        const timeout = setTimeout(() => reject(new Error("The local backend did not start.")), 30_000);
        const lines = createInterface({ input: backend.stdout });
        lines.on("line", (line) => {
            const port = /^DESKTOP_PORT=(\d+)$/.exec(line)?.[1];
            if (port) {
                clearTimeout(timeout);
                resolve(`http://127.0.0.1:${port}`);
            } else {
                log(`${line}\n`);
            }
        });
        backend.once("error", (error) => {
            clearTimeout(timeout);
            reject(error);
        });
        backend.once("exit", (status, signal) => {
            clearTimeout(timeout);
            log(`Backend exited (${signal || status}).\n`);
            if (mainWindow) fail("The local backend stopped unexpectedly.");
            reject(new Error("The local backend stopped during startup."));
        });
    });
}

async function waitForFrontend(url) {
    for (let attempt = 0; attempt < 80; attempt += 1) {
        if (backend.exitCode !== null || backend.signalCode !== null) break;
        try {
            const response = await fetch(url, { signal: AbortSignal.timeout(500) });
            const ready = response.ok && response.headers.get("content-type")?.startsWith("text/html");
            await response.body?.cancel();
            if (ready) return;
            if (response.status >= 400) break;
        } catch {
            // The backend has bound its port and may still be starting.
        }
        await delay(250);
    }
    throw new Error("The local backend could not serve the React build.");
}

async function createWindow(openSettings = false) {
    if (process.platform === "darwin") nativeTheme.themeSource = readAppearance();
    const window = new BrowserWindow({
        title: "YouTube Reaction Timestamps",
        width: 1200,
        height: 800,
        ...(process.platform === "darwin" && { titleBarStyle: "hiddenInset" }),
        webPreferences: {
            sandbox: true,
            contextIsolation: true,
            nodeIntegration: false,
            preload: path.join(__dirname, "preload.cjs"),
        },
    });
    mainWindow = window;
    window.on("closed", () => { mainWindow = null; });
    window.webContents.on("will-navigate", (event, url) => {
        if (new URL(url).origin !== origin) event.preventDefault();
    });
    window.webContents.setWindowOpenHandler(({ url }) => {
        if (new URL(url).protocol === "https:") {
            shell.openExternal(url).catch((error) => log(`${error}\n`));
        }
        return { action: "deny" };
    });
    await window.loadURL(openSettings ? `${origin}/?settings=1` : origin);
}

function setMenu() {
    Menu.setApplicationMenu(Menu.buildFromTemplate([
        {
            label: app.name,
            submenu: [
                {
                    label: "Open Settings…",
                    accelerator: "CommandOrControl+,",
                    click: async () => {
                        if (mainWindow) {
                            if (mainWindow.isMinimized()) mainWindow.restore();
                            mainWindow.focus();
                            mainWindow.webContents.send("settings:open");
                        } else if (origin) {
                            await createWindow(true).catch(error => fail(error.message));
                        }
                    },
                },
                { type: "separator" },
                { role: "quit" },
            ],
        },
        { role: "editMenu" },
        { role: "windowMenu" },
    ]));
}

async function launch() {
    app.dock?.setIcon(path.join(__dirname, "assets", "app-icon.png"));
    fs.mkdirSync(dataDir, { recursive: true });
    fs.mkdirSync(path.dirname(logPath), { recursive: true });
    fs.writeFileSync(logPath, "");
    setMenu();
    const url = await startBackend();
    await waitForFrontend(url);
    await session.defaultSession.cookies.set({
        url,
        name: "desktop_session",
        value: token,
        httpOnly: true,
        sameSite: "strict",
    });
    origin = url;
    await createWindow();
}

if (!app.requestSingleInstanceLock()) {
    app.quit();
} else {
    app.whenReady().then(launch).catch((error) => fail(error.message));
    app.on("activate", () => {
        if (origin && !mainWindow) createWindow().catch((error) => fail(error.message));
    });
    app.on("second-instance", () => {
        if (mainWindow) {
            if (mainWindow.isMinimized()) mainWindow.restore();
            mainWindow.focus();
        } else if (origin) {
            createWindow().catch((error) => fail(error.message));
        }
    });
}

app.on("before-quit", () => {
    quitting = true;
    if (backend?.pid && backend.exitCode === null && backend.signalCode === null) {
        try {
            process.kill(-backend.pid, "SIGTERM");
        } catch (error) {
            if (error.code !== "ESRCH") log(`${error}\n`);
        }
    }
});

app.on("window-all-closed", () => {
    if (process.platform !== "darwin") app.quit();
});
