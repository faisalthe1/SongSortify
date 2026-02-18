import { StyleSheet, Text, View, TouchableOpacity } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons'; // icons.expo.fyi

export default function SettingsScreen({navigation}) {
    return (
        <View style={styles.container}>
            <TouchableOpacity onPress={() => navigation.navigate('Home')}>
                <MaterialIcons name="arrow-back-ios" size={35} color="#4d4a4a"></MaterialIcons>
                </TouchableOpacity>
            <Text style={styles.text}>Log Out</Text>
        </View>
    )   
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