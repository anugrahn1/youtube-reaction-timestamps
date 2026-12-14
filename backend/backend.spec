from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

a = Analysis(
    ["run_server.py"],
    pathex=["audio-test/audfprint"],
    datas=(
        collect_data_files("yt_dlp")
        + collect_data_files("yt_dlp_ejs")
        + copy_metadata("yt-dlp-ejs")
        + [("audio-test/audfprint/LICENSE", "licenses/audfprint")]
    ),
    hiddenimports=(
        collect_submodules("yt_dlp")
        + ["uvicorn.logging", "uvicorn.loops.asyncio", "uvicorn.protocols.http.h11_impl",
           "uvicorn.lifespan.on"]
    ),
)

pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="reaction-timestamps-backend",
    upx=False,
    console=True,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    name="reaction-timestamps-backend",
    upx=False,
)
