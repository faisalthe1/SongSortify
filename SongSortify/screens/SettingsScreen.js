import { StyleSheet, Text, View, TouchableOpacity, Alert } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import { clearTokens } from '../services/SpotifyAuth';

export default function SettingsScreen({ navigation }) {
  const handleLogout = async () => {
    try {
      await clearTokens();

      // Reset stack so user can't go "back" into Home/Settings
      navigation.reset({
        index: 0,
        routes: [{ name: 'Login' }],
      });
    } catch (err) {
      Alert.alert('Logout failed', err?.message ?? 'Unknown error');
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity onPress={() => navigation.navigate('Home')}>
        <MaterialIcons name="arrow-back-ios" size={35} color="#4d4a4a" />
      </TouchableOpacity>

      <TouchableOpacity onPress={handleLogout}>
        <Text style={styles.text}>Logout</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000000',
    alignItems: 'center',
    justifyContent: 'center',
  },
  text: {
    color: '#fff',
  },
});