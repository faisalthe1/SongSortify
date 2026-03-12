// Shared vibe labels and audio-feature thresholds.
export const vibeOptions = [
    { name: 'Chill', color: '#4A90D9' },
    { name: 'Upbeat', color: '#F5A623' },
    { name: 'Sad', color: '#7B68EE' },
    { name: 'Hype', color: '#FF3B30' },
    { name: 'Romantic', color: '#FF2D78' },
    { name: 'Aggressive', color: '#8B0000' },
    { name: 'Workout', color: '#FF6B00' },
    { name: 'Focus', color: '#2ECC71' },
    { name: 'Party', color: '#FFD700' },
    { name: 'Late Night', color: '#312E81' },
    { name: 'Melodic', color: '#14B8A6' },
];

export function getTrackVibes({
    energy = 0,
    valence = 0,
    danceability = 0,
    tempo = 0,
    instrumentalness = 0,
    acousticness = 0,
} = {}) {
    const vibes = new Set();

    if (energy < 0.4) {
        vibes.add('Chill');
    }

    if (valence > 0.7) {
        vibes.add('Upbeat');
    }

    if (valence < 0.3) {
        vibes.add('Sad');
    }

    if (energy > 0.8 && valence >= 0.4 && danceability > 0.6) {
        vibes.add('Hype');
    }

    if (valence >= 0.4 && valence <= 0.7 && energy < 0.5) {
        vibes.add('Romantic');
    }

    if (energy > 0.8 && valence < 0.4) {
        vibes.add('Aggressive');
    }

    if (energy > 0.7 && tempo > 120) {
        vibes.add('Workout');
    }

    if (instrumentalness > 0.3) {
        vibes.add('Focus');
    }

    if (danceability > 0.7) {
        vibes.add('Party');
    }

    if (energy < 0.4 && valence < 0.4 && tempo < 105) {
        vibes.add('Late Night');
    }

    if (acousticness > 0.6 && energy < 0.5) {
        vibes.add('Melodic');
    }

    return Array.from(vibes);
}
