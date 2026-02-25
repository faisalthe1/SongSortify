import { StyleSheet, Text, View, TouchableOpacity, ScrollView } from 'react-native';
import { Ionicons } from '@expo/vector-icons'; // icons.expo.fyi

const username = "Moustafa";
const likedSongs = 24;

export default function HomeScreen({ navigation }) {
    return (
        <ScrollView style={styles.container}>
            <TouchableOpacity onPress={() => navigation.navigate('Settings')}>
                <Ionicons name="settings-outline" size={35} color="#4d4a4a" />
            </TouchableOpacity>

            {/* Welcome */}
            <Text style={styles.welcomeBack}>Welcome Back,</Text>
            <Text style={styles.username}>{username}</Text>

            {/* Liked Songs */}
            <View style={styles.likedBubble}>
                <View style={styles.greenDot} />
                <Text style={styles.likedText}>{likedSongs} Liked Songs</Text>
            </View>

            {/* Mixes */}
            <View style={styles.createCard}>
                <View>
                    <Text style={styles.createTitle}>Create New Mix</Text>
                    <Text style={styles.createSubtitle}>Sort by Vibe, Genre or Mood</Text>
                    <TouchableOpacity style={styles.startButton} onPress={() => navigation.navigate('CategorySelection')}>
                        <Text style={styles.startButtonText}>Start Sorting</Text>
                    </TouchableOpacity>
                </View>
                <Ionicons name="add" size={70} color="#ffffff55" />
            </View>
        </ScrollView>
    );
}

function makeCard(name) {
  return (
    <TouchableOpacity style={styles.card}>

    <View style={styles.cardDot} />
    <Text style={styles.cardText}>
    {name}
    </Text>

    </TouchableOpacity>
  );
}



const styles = StyleSheet.create({

  container: {
    flex: 1,
    backgroundColor: '#0d0d0d',
    padding: 20,
  },

  settingsRow: {
    alignItems: "flex-end",
    marginTop: 40,    
  },
  
  welcomeBack: {
    color: "#9ca3af",
    fontSize: 18,
  },

  username: {
    color: "white",
    fontSize: 32,
    fontWeight: "bold",
    marginBottom: 15,
  },

  likedBubble: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#1f1f1f",
    padding: 10,
    borderRadius: 20,
    alignSelf: "flex-start",
    marginBottom: 25,
  },

  greenDot: {
    width: 10,
    height: 10,
    backgroundColor: "#22c55e",
    borderRadius: 5,
    marginRight: 8,
  },

  likedText: {
    color: "#9ca3af",
  },

  createCard: {
    backgroundColor: "#15803d",
    borderRadius: 20,
    padding: 20,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 30,
  },

  createTitle: {
    color: "white",
    fontSize: 24,
    fontWeight: "bold",
  },
  
  createSubtitle: {
    color: "#bbf7d0",
    marginBottom: 15,
  },

  startButton: {
    backgroundColor: "white",
    paddingVertical: 10,
    paddingHorizontal: 20,
    borderRadius: 20,
  },

  startButtonText: {
    fontWeight: "bold",
  },

  grid: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
  },

  card: {
    width: "48%",
    height: 140,
    borderRadius: 20,
    borderWidth: 3,
    borderColor: "#22c55e",
    marginBottom: 15,
    justifyContent: "center",
    alignItems: "center",
  },

  cardDot: {
    width: 18,
    height: 18,
    backgroundColor: "#22c55e",
    borderRadius: 9,
    position: "absolute",
    top: 10,
    right: 10,
  },

  cardText: {
    color: "white",
    fontSize: 20,
    fontWeight: "bold",
  },
  
});