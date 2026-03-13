import React from 'react';
// Required in scope so JSX compiles down to React.createElement calls

import { Alert } from 'react-native';
// Imported so it can be spied on — tests intercept Alert.alert() to prevent real popups

import { fireEvent, render, act } from '@testing-library/react-native';
// render()    → mounts a component into a virtual test environment
// fireEvent   → simulates taps/presses
// act()       → wraps async work (state updates, promises) so React flushes everything before assertions run

import LoginScreen from '../screens/LoginScreen';
import HomeScreen from '../screens/HomeScreen';
import SettingsScreen from '../screens/SettingsScreen';
import CategorySelectionScreen from '../screens/CategorySelectionScreen';
import ResultsScreen from '../screens/ResultsScreen';
// All default exports — notice no curly braces, unlike the Cards test

import * as SecureStore from 'expo-secure-store';
// Imported as a namespace so individual methods like getItemAsync can be mocked per-test

describe('screens (exercise internal handlers)', () => {

  // ─── HOME ────────────────────────────────────────────────────────────────────

  test('Home: settings + start sorting navigate', async () => {
    SecureStore.getItemAsync.mockResolvedValueOnce('token');
    // Pretends SecureStore has a saved token — HomeScreen likely reads this on mount to auth the user
    // mockResolvedValueOnce means it only returns 'token' for the very next call, then resets

    global.fetch = jest
      .fn()
      .mockResolvedValueOnce({ status: 200, json: async () => ({ display_name: 'Tester' }) })
      .mockResolvedValueOnce({ status: 200, json: async () => ({ total: 1 }) });
    // HomeScreen probably makes 2 fetch calls on mount:
    //   1st → gets the user profile  (display_name: 'Tester')
    //   2nd → gets a song count      (total: 1)
    // Chaining mockResolvedValueOnce means each call gets its own fake response in order

    const navigation = { navigate: jest.fn() };
    // Fake navigation object — only navigate() is needed here so that's all that's mocked

    const { getByText } = render(<HomeScreen navigation={navigation} />);

    fireEvent.press(getByText('Start Sorting'));
    // Simulates tapping the "Start Sorting" button

    expect(navigation.navigate).toHaveBeenCalledWith('CategorySelection');
    // Asserts the button wired up navigation correctly — must call navigate with exactly this route name
  });

  // ─── SETTINGS: SYNC ──────────────────────────────────────────────────────────

  test('Settings: Sync Songs calls syncSongs and shows alert', async () => {
    jest.spyOn(Alert, 'alert').mockImplementation(() => {});
    // Intercepts Alert.alert so no real native popup fires during the test
    // jest.spyOn wraps the real method so we can assert it was called later

    SecureStore.getItemAsync.mockResolvedValueOnce('token');
    // Same as above — SettingsScreen needs a token to make its API call

    global.fetch = jest.fn(async () => ({
      ok: true,
      status: 200,
      text: async () => JSON.stringify({ total: 3 }),
    }));
    // Single persistent mock for all fetch calls during this test
    // Returns .text() instead of .json() — implies syncSongs reads response.text() internally

    const navigation = {
      getState: () => ({ routeNames: ['Login'] }),
      navigate: jest.fn(),
      goBack: jest.fn(),
      reset: jest.fn(),
    };
    // SettingsScreen uses more navigation methods than HomeScreen, so more are mocked here
    // getState() returns routeNames — screen likely checks this to decide where to go after logout

    const { getByText } = render(<SettingsScreen navigation={navigation} />);

    await act(async () => {
      fireEvent.press(getByText('Sync Songs'));
    });
    // act() is needed here because pressing "Sync Songs" triggers async work (fetch + state updates)
    // Without act(), the assertions run before the async chain resolves → flaky/false failures

    expect(Alert.alert).toHaveBeenCalled();
    // Confirms that after syncing, the component shows some kind of result alert
  });

  // ─── SETTINGS: LOGOUT ────────────────────────────────────────────────────────

  test('Settings: Log Out confirms and calls navigation.reset', async () => {
    const navigation = {
      getState: () => ({ routeNames: ['Login'] }),
      navigate: jest.fn(),
      goBack: jest.fn(),
      reset: jest.fn(),
    };

    jest.spyOn(Alert, 'alert').mockImplementation((title, msg, buttons) => {
      const destructive = (buttons || []).find((b) => b.style === 'destructive');
      destructive?.onPress?.();
    });
    // More sophisticated spy — instead of silently swallowing the alert, this one:
    //   1. Receives the buttons array the component passes to Alert.alert
    //   2. Finds whichever button has style: 'destructive' (the "confirm logout" button)
    //   3. Immediately calls its onPress — simulating the user tapping "confirm"
    // This lets the test drive through the confirmation dialog without a real native UI

    const { getByText } = render(<SettingsScreen navigation={navigation} />);

    await act(async () => {
      fireEvent.press(getByText('Log Out'));
    });

    expect(navigation.reset).toHaveBeenCalled();
    // Confirms the logout flow calls navigation.reset — which clears the nav stack back to Login
  });

  // ─── CATEGORY SELECTION ──────────────────────────────────────────────────────

  test('CategorySelection: toggling a filter updates count and Generate navigates', async () => {
    SecureStore.getItemAsync.mockResolvedValueOnce('token');

    global.fetch = jest.fn(async () => ({
      json: async () => ({ artists: [{ name: 'Artist X', image: null }] }),
    }));
    // Mocks the artists fetch — screen probably loads available artists on mount
    // image: null tests that the component handles missing artwork without crashing

    const navigation = { navigate: jest.fn() };
    const { getByText } = render(<CategorySelectionScreen navigation={navigation} />);

    fireEvent.press(getByText('Chill'));
    // Taps a vibe option called "Chill" — must exist in the screen's tabOptions/vibes list

    expect(getByText('1 filters selected')).toBeTruthy();
    // After selecting one option the counter should update — tests reactive state update

    fireEvent.press(getByText('Generate Combined Mix'));
    expect(navigation.navigate).toHaveBeenCalledWith('Results', expect.any(Object));
    // expect.any(Object) means navigate is called with 'Results' plus some params object
    // the test doesn't care what's
