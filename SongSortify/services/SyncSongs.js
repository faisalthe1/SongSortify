import { getBackendUrl } from './backendConfig';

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

        // step 1: fetch and store all liked songs into the DB
        const likedResponse = await fetchWithTimeout(`${getBackendUrl()}/spotify/liked-songs`, {
            headers: { Authorization: `Bearer ${token}` }
        }, 120000); // 120 second timeout b/c large libraries take a while

        console.log('liked songs response status:', likedResponse.status);
        const likedSongs = await parseResponse(likedResponse);

        // if liked songs failed, throw error and stop entirely
        if (!likedResponse.ok) {
            const message =
                likedSongs?.error ??
                likedSongs?.message ??
                (typeof likedSongs === 'string' ? likedSongs : null) ??
                `Request failed with status ${likedResponse.status}`;
            throw new Error(message);
        }

        console.log('sync complete:', likedSongs?.total, 'songs - now tagging genres...');

        // step 2: tag songs with genres using artist data from spotify
        // wrapped in its own try/catch so if tagging fails, sync still succeeds
        let taggedSongs = null;
        try {
            const tagRes = await fetchWithTimeout(`${getBackendUrl()}/spotify/tag-songs`, {
                headers: { Authorization: `Bearer ${token}` }
            }, 60000); // 60 second timeout - faster now b/c we removed audio features calls
            taggedSongs = await parseResponse(tagRes);
            console.log('tagging complete:', taggedSongs);
        } catch (tagError) {
            // tagging failing doesnt break the sync, genres just wont show until next sync
            console.log('tagging skipped/slow:', tagError?.message ?? tagError);
            taggedSongs = { tagged: null, status: 'skipped' };
        }

        return { likedSongs, taggedSongs };

    } catch (error) {
        console.log('syncing error:', error?.message ?? error);
        throw error;
    }
}
