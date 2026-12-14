const fs = require("node:fs/promises");
const path = require("node:path");

const identity = process.env.MACOS_SIGN_IDENTITY;
const notaryProfile = process.env.MACOS_NOTARY_PROFILE;

module.exports = {
    packagerConfig: {
        asar: true,
        icon: path.join(__dirname, "assets", "app-icon.icns"),
        osxSign: identity
            ? { identity, continueOnError: false }
            : {
                identity: "-",
                identityValidation: false,
                optionsForFile: () => ({ hardenedRuntime: false, signatureFlags: [] }),
                preAutoEntitlements: false,
                continueOnError: false,
            },
        ...(identity && notaryProfile && {
            osxNotarize: { keychainProfile: notaryProfile },
        }),
        appBundleId: "com.reactiontimestamps.desktop",
        extendInfo: { LSMinimumSystemVersion: "14.0" },
        ignore: [/^\/(?:build|dist|out|resources|~|__pycache__)(?:\/|$)/],
        extraResource: [
            path.join(__dirname, "..", "frontend", "dist"),
            path.join(__dirname, "build", "release", "bin"),
        ],
        afterCopyExtraResources: [async ({ buildPath }) => {
            // PyInstaller needs the relative links in its Python framework and libraries.
            const bundle = (await fs.readdir(buildPath)).find((entry) => entry.endsWith(".app"));
            const backend = "reaction-timestamps-backend";
            await fs.cp(
                path.join(__dirname, "build", "release", backend),
                path.join(buildPath, bundle, "Contents", "Resources", backend),
                { recursive: true, verbatimSymlinks: true },
            );
        }],
    },
};
