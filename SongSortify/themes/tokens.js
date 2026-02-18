import { Easing } from 'react-native-reanimated';
// for the color palette
export const colors = {
  background: '#121212',
  backgroundAlt: '#0A0A0A',
  spotifyGreen: '#1DB954',
  spotifyGreenBright: '#1ED760',
  textPrimary: '#FFFFFF',
  textSecondary: '#A3A3A3',
  textTertiary: '#71717A',
  card: '#1B1B1B',
  borderSoft: 'rgba(255,255,255,0.1)',
  borderStrong: 'rgba(255,255,255,0.2)',
  danger: '#EF4444',
  blue: '#3B82F6',
  purple: '#A855F7'
};
// for the corner rounding
export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32
};
// round the shapes out
export const radius = {
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  pill: 999
};
// typography for the text
export const typography = {
  hero: { fontSize: 36, lineHeight: 40, fontWeight: '700', letterSpacing: -0.5 },
  h1: { fontSize: 30, lineHeight: 36, fontWeight: '700' },
  h2: { fontSize: 24, lineHeight: 30, fontWeight: '700' },
  h3: { fontSize: 20, lineHeight: 26, fontWeight: '700' },
  title: { fontSize: 18, lineHeight: 24, fontWeight: '700' },
  body: { fontSize: 15, lineHeight: 22, fontWeight: '500' },
  caption: { fontSize: 13, lineHeight: 18, fontWeight: '500' },
  micro: { fontSize: 11, lineHeight: 14, fontWeight: '600', letterSpacing: 1.1 }
};
// animation for the animations
export const animation = {
  micro: 160,
  screenEnter: 320,
  sheet: 280,
  listStagger: 50,
  easingEnter: Easing.out(Easing.cubic),
  easingExit: Easing.in(Easing.cubic),
  spring: {
    damping: 18,
    stiffness: 220,
    mass: 0.8
  },
  gestureThreshold: 56
};
