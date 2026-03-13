import React from 'react';
// Needed so JSX compiles — <Header .../> becomes React.createElement(Header, ...)

import { Text } from 'react-native';
// Used as a cheap JSX stand-in for props that expect a component e.g. leftAction={<Text>Left</Text>}

import { fireEvent, render } from '@testing-library/react-native';
// render()     → mounts a component into a virtual test environment
// fireEvent    → simulates user interactions like taps/presses

import { Header } from '../components/Header';
import { ScreenContainer } from '../components/ScreenContainer';
// Each in their own file, pulled in as named exports

import { VibeCard, PlaylistCard, SongRow, StatCard, SettingItem } from '../components/Cards';
// All 5 must be named exports from a single Cards file — if any are missing, every test below crashes

describe('components (cover exported functions)', () => {
// Groups all tests under one label — the string just shows up in terminal output

  test('Header renders title and actions', () => {
    const { getByText } = render(
      <Header title="Title" leftAction={<Text>Left</Text>} rightAction={<Text>Right</Text>} />
    );
    // render() returns query helpers — getByText() searches the rendered output for a string
    // leftAction and rightAction are passed as JSX, not strings

    expect(getByText('Title')).toBeTruthy();  // fails if Header doesn't render the title prop
    expect(getByText('Left')).toBeTruthy();   // fails if leftAction JSX isn't rendered
    expect(getByText('Right')).toBeTruthy();  // fails if rightAction JSX isn't rendered
  });

  test('ScreenContainer renders children', () => {
    const { getByText } = render(
      <ScreenContainer>
        <Text>Child</Text>   {/* passed as the children prop */}
      </ScreenContainer>
    );
    expect(getByText('Child')).toBeTruthy();
    // If ScreenContainer forgets {children} in its JSX, this text never appears → test fails
  });

  test('SettingItem calls onPress', () => {
    const onPress = jest.fn();
    // jest.fn() creates a mock function that silently records every time it gets called

    const { getByText } = render(
      <SettingItem icon={<Text>I</Text>} label="Sync Songs" onPress={onPress} />
    );
    fireEvent.press(getByText('Sync Songs'));
    // Finds the element containing "Sync Songs" and simulates a tap on it
    // Important: the label text must be inside a Touchable/Pressable — if onPress sits
    // on a wrapper that doesn't receive the event bubbling up from the text, this fails

    expect(onPress).toHaveBeenCalled();
    // Checks the mock was actually triggered at least once
  });

  test('StatCard renders label/value', () => {
    const { getByText } = render(<StatCard icon={<Text>*</Text>} label="Liked" value="10" />);
    // icon is passed but never asserted — it just must not crash the render

    expect(getByText('Liked')).toBeTruthy();  // label must appear as visible text
    expect(getByText('10')).toBeTruthy();     // value must appear as visible text
  });

  test('VibeCard renders and calls onPress', () => {
    const onPress = jest.fn();
    const { getByText } = render(
      <VibeCard label="Chill" image="https://example.com/x.png" isSelected={false} onPress={onPress} />
      //                                 ↑ URL string, not a real image     ↑ falsy state must not break render
    );
    fireEvent.press(getByText('Chill')); // label text must be inside something pressable
    expect(onPress).toHaveBeenCalled();
  });

  test('PlaylistCard renders and calls onPress', () => {
    const onPress = jest.fn();
    const playlist = { name: 'Mix', coverImage: 'https://example.com/c.png', songs: [{}, {}] };
    //                                                                                  ↑ empty objects
    //  if your component does songs.map(s => s.title) these will return undefined — guard against it

    const { getByText } = render(<PlaylistCard playlist={playlist} onPress={onPress} index={0} />);
    //                                                                                 ↑ used for animations or alternating styles

    fireEvent.press(getByText('Mix')); // playlist.name must be rendered inside a pressable
    expect(onPress).toHaveBeenCalled();
  });

  test('SongRow renders song info', () => {
    const song = { title: 'Song', artist: 'Artist', albumArt: 'https://example.com/a.png', duration: '3:00' };
    const { getByText } = render(<SongRow song={song} index={0} />);

    expect(getByText('Song')).toBeTruthy();    // title must be visible
    expect(getByText('Artist')).toBeTruthy();  // artist must be visible
    expect(getByText('3:00')).toBeTruthy();    // duration must be visible
    // albumArt is not asserted but must not crash — it's a URL for an <Image> source
  });

});
// Closes the describe block — everything above is part of the same test group

