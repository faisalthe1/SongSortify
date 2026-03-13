import * as SecureStore from 'expo-secure-store';
import * as WebBrowser from 'expo-web-browser';
import * as AuthSession from 'expo-auth-session';
// All three imported as namespaces (import *) so individual methods can be mocked
// e.g. SecureStore.setItemAsync, WebBrowser.maybeCompleteAuthSession, etc.
// These are almost certainly auto-mocked in __mocks__ or jest.setup.js — otherwise
// calling them in a test environment would try to hit real device APIs and fail

import { useSpotifyAuth, saveTokens, getAccessToken, clearTokens } from '../services/SpotifyAuth';
// Four named exports from the auth service being tested:
// useSpotifyAuth  → a React hook that sets up the OAuth flow
// saveTokens      → writes access + refresh tokens to SecureStore
// getAccessToken  → reads the access token back from SecureStore
// clearTokens     → deletes both tokens from SecureStore

import { syncSongs } from '../services/SyncSongs';
// The sync service — makes a fetch call to the backend and returns parsed JSON

describe('SongSortify services (basic coverage)', () => {

  // ─── SPOTIFY AUTH ────────────────────────────────────────────────────────────

  test('SpotifyAuth exports work', async () => {

    const auth = useSpotifyAuth();
    // Calls the hook directly — normally hooks must be called inside a React component
    // but here it's called as a plain function. This works in tests because the
    // underlying OAuth libraries (WebBrowser, AuthSession) are mocked, so nothing
    // real is triggered. The return value is whatever the mocked hook returns.

    expect(WebBrowser.maybeCompleteAuthSession).toHaveBeenCalled();
    // useSpotifyAuth() must call this internally — it's required by expo-web-browser
    // to complete the OAuth redirect flow. If the hook doesn't call it, this fails.

    expect(AuthSession.makeRedirectUri).toHaveBeenCalledWith({ useProxy: true });
    // useSpotifyAuth() must also call makeRedirectUri with exactly this config object
    // { useProxy: true } is the Expo Go / managed workflow setting for OAuth redirects

    expect(auth).toHaveProperty('request');
    expect(auth).toHaveProperty('promptAsync');
    // Checks the shape of what useSpotifyAuth() returns — must be an object with at
    // least these two keys. Doesn't check their values, just that they exist.
    // request    → the prepared auth request object
    // promptAsync → the function that opens the Spotify login browser

    await saveTokens('a', 'r');
    // Calls saveTokens with a fake access token 'a' and refresh token 'r'

    expect(SecureStore.setItemAsync).toHaveBeenCalledWith('spotify_access_token', 'a');
    expect(SecureStore.setItemAsync).toHaveBeenCalledWith('spotify_refresh_token', 'r');
    // Confirms saveTokens wrote each token to SecureStore under the correct key names
    // If the key names inside saveTokens ever change, these assertions catch it

    SecureStore.getItemAsync.mockResolvedValueOnce('token123');
    // Primes the mock — next call to getItemAsync will return 'token123'
    // Set up immediately before calling getAccessToken() so the mock is consumed by that call

    await expect(getAccessToken()).resolves.toBe('token123');
    // getAccessToken() returns a promise — .resolves.toBe() unwraps it and checks the value
    // Confirms getAccessToken() calls SecureStore.getItemAsync and returns whatever it gets back

    await clearTokens();

    expect(SecureStore.deleteItemAsync).toHaveBeenCalledWith('spotify_access_token');
    expect(SecureStore.deleteItemAsync).toHaveBeenCalledWith('spotify_refresh_token');
    // clearTokens() must delete both keys — if either deleteItemAsync call is missing
    // or uses the wrong key name, the corresponding assertion fails
  });

  // ─── SYNC SONGS ──────────────────────────────────────────────────────────────

  test('syncSongs calls backend and returns JSON', async () => {

    global.fetch = jest.fn(async () => ({
      ok: true,
      status: 200,
      text: async () => JSON.stringify({ total: 5 }),
    }));
    // Mocks fetch for this test only — returns .text() not .json()
    // This means syncSongs internally calls response.text() and then JSON.parses it manually
    // rather than calling response.json() directly — an intentional implementation detail
    // being locked in by this test

    await expect(syncSongs('token')).resolves.toEqual({ total: 5 });
    // syncSongs('token') returns a promise — .resolves.toEqual() unwraps and deep-compares
    // toEqual (not toBe) is used because { total: 5 } is an object — toBe would fail since
    // two separate object literals are never the same reference, only the same shape

    expect(global.fetch).toHaveBeenCalled();
    // Confirms syncSongs actually made a fetch call — rules out an implementation that
    // somehow returned { total: 5 } without hitting the network at all
  });

});
