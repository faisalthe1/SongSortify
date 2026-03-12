const BACKEND_URL = 'http://10.13.229.136:5001';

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

    const likedResponse = await fetch(`${BACKEND_URL}/spotify/liked-songs`, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });
    const likedSongs = await parseResponse(likedResponse);

    if (!likedResponse.ok) {
      const message =
        likedSongs?.error ??
        likedSongs?.message ??
        (typeof likedSongs === 'string' ? likedSongs : null) ??
        `Request failed with status ${likedResponse.status}`;
      throw new Error(message);
    }

    const tagRes = await fetch(`${BACKEND_URL}/spotify/tag-songs`, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });
    const taggedSongs = await parseResponse(tagRes);

    if (!tagRes.ok) {
      const message =
        taggedSongs?.error ??
        taggedSongs?.message ??
        (typeof taggedSongs === 'string' ? taggedSongs : null) ??
        `Request failed with status ${tagRes.status}`;
      throw new Error(message);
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
