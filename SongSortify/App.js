import { StatusBar } from 'expo-status-bar'; // status bar of the phone
import { StyleSheet, Text, View, TouchableOpacity, Alert } from 'react-native'; // css, text, containers, buttons, alerts
import { useEffect } from 'react'; // runs code when something changes
import * as AuthSession from 'expo-auth-session'; //imports Oauth 
import { useSpotifyAuth, saveTokens } from './services/SpotifyAuth'; // imports functions from SpotifyAuth.js


export default function App() {
  const { request, response, promptAsync } = useSpotifyAuth(); // calls function from SpotifyAuth.js

  useEffect(() => { // whenever spotify sends something back, the login is successful
    if (response?.type === 'success') {
      const { code } = response.params;

      // Sends the auth code to spotify's token and turns it into an access token and refresh token
      AuthSession.exchangeCodeAsync(
        {
          clientId: process.env.EXPO_PUBLIC_SPOTIFY_CLIENT_ID,
          code,
          extraParams: { code_verifier: request.codeVerifier },
          redirectUri: AuthSession.makeRedirectUri(),
        },
        { tokenEndpoint: 'https://accounts.spotify.com/api/token' }
      ).then(async (tokenResponse) => { // saves the auth tokens if its successful, and shows an alert
        await saveTokens(tokenResponse.accessToken, tokenResponse.refreshToken);
        Alert.alert('Success', 'Connected to your Spotify Account!');
      }).catch((err) => { // catches errors
        Alert.alert('Error', 'Failed to connect: ' + err.message);
      });
    }
  }, [response]);
  return (
    <View style={styles.container}>
      <Text>Connect your Spotify Account:</Text>
      <TouchableOpacity
        style={styles.button}
        disabled={!request}
        onPress={() => promptAsync()}
      >
        <Text style={styles.buttonText}>Connect</Text>
      </TouchableOpacity>
      <StatusBar style='auto' />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
    alignItems: 'center',
    justifyContent: 'center',
  },
});
