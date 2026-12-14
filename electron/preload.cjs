const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("reactionAppearance", {
    usesMacTitleBar: process.platform === "darwin",
    readTheme: () => ipcRenderer.invoke("appearance:read"),
    saveTheme: (theme) => ipcRenderer.send("appearance:save", theme),
});

contextBridge.exposeInMainWorld("reactionSettings", {
    read: () => ipcRenderer.invoke("settings:read"),
    save: (update) => ipcRenderer.invoke("settings:save", update),
    pickCookies: () => ipcRenderer.invoke("settings:pick-cookies"),
    restart: () => ipcRenderer.send("settings:restart"),
    onOpen: (callback) => {
        const listener = () => callback();
        ipcRenderer.on("settings:open", listener);
        return () => ipcRenderer.removeListener("settings:open", listener);
    },
});
