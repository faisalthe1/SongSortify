import React from 'react';
// Required in scope so JSX compiles — every file using JSX needs this

import renderer, { act } from 'react-test-renderer';
// Different from the previous test files — this uses react-test-renderer instead of
// @testing-library/react-native. renderer.create() mounts a component and returns a
// tree object. act() is the same concept — flushes async state updates before assertions.
// Notable: renderer.create() gives you .toJSON() but NOT getByText() — these are
// pure snapshot/render tests, not interaction tests

import { Alert } from 'react-native';
// Imported so Alert.alert can be spied on and intercepted — same pattern as before

import LoginScreen from '../screens/LoginScreen';
import HomeScreen from '../screens/HomeScreen';
import SettingsScreen from '../screens/SettingsScreen';
import CategorySelectionScreen from '../screens/CategorySelectionScreen';
import ResultsScreen from '../screens/ResultsScreen';
// All default exports — no curly braces. These are the same screens as the previous
// test file but the goal here is different: just confirm they render, not that they behave

describe('Screens (smoke tests)', () => {
// "Smoke tests" = the most basic possible tests. If these fail, something is
// fundamentally broken (bad import, crash on mount, missing dependency, etc.)

  test('LoginScreen renders', () => {
    const tree = renderer.create(<LoginScreen navigation={{ navigate: jest.fn() }} />);
    // renderer.create() mounts the component — if it throws during render, the test fails here
    // navigation={{ navigate: jest.fn() }} is the bare minimum the screen needs to not crash

    expect(tree.toJSON()).toBeTruthy();
    // toJSON() serializes the rendered output into a plain JS object
    // Being truthy just means something rendered — not null, not an empty tree
    // No assertion about what rendered, just that it did
  });

  test('HomeScreen renders (with mocked fetch)', async () => {
    global.fetch = jest
      .fn()
      .mockResolvedValueOnce({ status: 200, json: async () => ({ display_name: 'Tester' }) })
      .mockResolvedValueOnce({ status: 200, json: async () => ({ total: 1 }) });
    // HomeScreen fires fetch calls on mount (useEffect) — without mocking, those would
    // hit real network or throw. Two mocks chained = two sequential fetch calls handled

    await act(async () => {
      renderer.create(<HomeScreen navigation={{ navigate: jest.fn() }} />);
    });
    // act() is required here because the component does async work on mount (fetch → setState)
    // Without it, the test finishes before the promises resolve → React warns about state
    // updates outside act() and the test result is unreliable
    // Notice: the tree isn't even saved to a variable — rendering without crashing is enough

    expect(global.fetch).toHaveBeenCalled();
    // Only assertion: confirms fetch was actually called during render
    // Doesn't check what was fetched or what rendered — that's for the behavior tests
  });

  test('CategorySelectionScreen renders', () => {
    global.fetch = jest.fn(async () => ({ json: async () => ({ artists: [] }) }));
    // Single persistent mock — returns empty artists array for any fetch call
    // Empty array instead of [{...}] — just enough to not crash, no real data needed

    const tree = renderer.create(<CategorySelectionScreen navigation={{ navigate: jest.fn() }} />);
    expect(tree.toJSON()).toBeTruthy();
    // No act() here even though fetch is mocked — the test doesn't wait for the fetch
    // to resolve. It just checks the initial render doesn't throw. This could miss
    // crashes that only happen after the async effect runs
  });

  test('ResultsScreen renders', () => {
    const tree = renderer.create(<ResultsScreen navigation={{ navigate: jest.fn() }} />);
    expect(tree.toJSON()).toBeTruthy();
    // Simplest test in the file — no fetch mock needed because the comment says
    // ResultsScreen uses a hardcoded sample list on this branch (no network call on mount)
  });

  test('SettingsScreen renders and logout confirm triggers reset', async () => {
    const navigation = {
      getState: () => ({ routeNames: ['Login'] }),
      navigate: jest.fn(),
      goBack: jest.fn(),
      reset: jest.fn(),
    };
    // SettingsScreen needs the fullest navigation mock — it calls getState(), navigate(),
    // goBack(), and reset() in various flows, so all four are provided here

    jest.spyOn(Alert, 'alert').mockImplementation((title, message, buttons) => {
      const destructive = (buttons || []).find((b) => b.style === 'destructive');
      destructive?.onPress?.();
    });
    // Same destructive-button simulation from the previous test file — finds the confirm
    // button in the alert and auto-presses it. But notice what's actually being tested...

    await act(async () => {
      renderer.create(<SettingsScreen navigation={navigation} />);
    });
    // Only renders the screen — no fireEvent.press('Log Out') here

    expect(navigation.reset).not.toHaveBeenCalled();
    // ...the assertion is .not.toHaveBeenCalled() — the opposite of the behavior test
    // This confirms that reset() is NOT triggered just by rendering the screen
    // The Alert mock is set up "in case you add button-press simulation later" per the comment
    // So this test is really just: screen mounts without crashing, and logout doesn't
    // fire on its own without user interaction
  });

});

