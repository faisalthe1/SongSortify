const BACKEND_URL = 'http://10.13.230.112:5001';
const DEFAULT_TIMEOUT_MS = 60000;

async function fetchWithTimeout(url, options = {}, timeoutMs = DEFAULT_TIMEOUT_MS) {
    const timeoutPromise = new Promise((_, reject) =>
        setTimeout(() => reject(new Error(`Request timed out after ${timeoutMs / 1000}s`)), timeoutMs)
    );
    return Promise.race([fetch(url, options), timeoutPromise]);
}

// Backend errors may come back as JSON or plain text, so normalize both into one payload.
async function parseResponse(response) {
  const text = await response.text();

  if (!text) {
    return null;
  }

  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

export async function syncSongs(token) {
    try {
        console.log('syncing started - fetching liked songs...');

        const likedResponse = await fetchWithTimeout(`${BACKEND_URL}/spotify/liked-songs`, {
            headers: { Authorization: `Bearer ${token}` }
        }, 120000);

        console.log('liked songs response status:', likedResponse.status);
        const likedSongs = await parseResponse(likedResponse);

        if (!likedResponse.ok) {
            const message =
                likedSongs?.error ??
                likedSongs?.message ??
                (typeof likedSongs === 'string' ? likedSongs : null) ??
                `Request failed with status ${likedResponse.status}`;
            throw new Error(message);
        }

        console.log('sync complete:', likedSongs?.total, 'songs');
        return { likedSongs, taggedSongs: { tagged: null, status: 'skipped' } };

    } catch (error) {
        console.log('syncing error:', error?.message ?? error);
        throw error;
    }
}
