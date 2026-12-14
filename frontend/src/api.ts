const apiUrl = ["desktop", "docker"].includes(import.meta.env.MODE)
    ? ""
    : import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function post<T>(
    endpoint: "album" | "timestamps",
    url: string,
    albumUrl?: string | null,
): Promise<T> {
    const query = new URLSearchParams({ url });
    if (albumUrl) query.set("album_url", albumUrl);

    const response = await fetch(`${apiUrl}/${endpoint}?${query}`, { method: "POST" });
    if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(typeof body?.detail === "string"
            ? body.detail
            : `Request failed (${response.status}). See the backend log for details.`);
    }
    return response.json();
}
