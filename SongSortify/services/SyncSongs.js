const BACKEND_URL = 'http://10.13.229.136:5001';
const DEFAULT_TIMEOUT_MS = 60000;

async function fetchWithTimeout(url, options = {}, timeoutMs = DEFAULT_TIMEOUT_MS) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    return await fetch(url, {
      ...options,
      signal: controller.signal
    });
  } finally {
    clearTimeout(timeout);
  }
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
    console.log('syncing started');

    const likedResponse = await fetchWithTimeout(`${BACKEND_URL}/spotify/liked-songs`, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    }, 120000);
    const likedSongs = await parseResponse(likedResponse);

    if (!likedResponse.ok) {
      const message =
        likedSongs?.error ??
        likedSongs?.message ??
        (typeof likedSongs === 'string' ? likedSongs : null) ??
        `Request failed with status ${likedResponse.status}`;
      throw new Error(message);
    }

    let taggedSongs = null;
    try {
      const tagRes = await fetchWithTimeout(`${BACKEND_URL}/spotify/tag-songs`, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      }, 25000);
      taggedSongs = await parseResponse(tagRes);

      if (!tagRes.ok) {
        const message =
          taggedSongs?.error ??
          taggedSongs?.message ??
          (typeof taggedSongs === 'string' ? taggedSongs : null) ??
          `Request failed with status ${tagRes.status}`;
        throw new Error(message);
      }
    } catch (tagError) {
      console.log('tagging skipped/slow:', tagError?.message ?? tagError);
      taggedSongs = {
        tagged: null,
        status: 'pending'
      };
    }

    console.log('Sync completed', taggedSongs);

    return {
      likedSongs,
      taggedSongs
    };
  } catch (error) {
    console.log('syncing error:', error?.message ?? error);
    throw error;
  }
}
