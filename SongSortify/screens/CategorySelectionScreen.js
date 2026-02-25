import { StyleSheet, Text, View, TouchableOpacity, StatusBar } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useState } from 'react';



const options = ['Vibe', 'Genre', 'Year', 'Artist'];

export default function CategorySelection({ navigation }) {

    const [selected, setSelected] = useState('Vibe');

    return (
        <SafeAreaView style={styles.container}>
            <View style={styles.top}>
                <TouchableOpacity style={styles.goBackArrow} onPress={() => navigation.navigate('Home')}>
                    <MaterialIcons name="arrow-back-ios" size={28} color="#ffffff" />
                </TouchableOpacity>
                <Text style={styles.title}>Create Your Mix</Text>
                <View style={{ width: 28 + 16 }} />
                <StatusBar style='light' />
            </View>
            <View style={styles.tabBar}>
                {options.map((option) => (
                    <TouchableOpacity
                        key={option}
                        onPress={() => setSelected(option)}
                        style={[styles.tab, selected === option && styles.activeTab]}
                    >
                        <Text style={[styles.tabText, selected === option && styles.activeTabText]}>
                            {option}
                        </Text>
                    </TouchableOpacity>
                ))}
            </View>      
        </SafeAreaView>
    );
}

const styles = StyleSheet.create({
    top: {
        flexDirection: 'row',
        alignItems: 'center',
        width: '100%',
    },
    container: {
        flex: 1,
        backgroundColor: '#000000',
        alignItems: 'center',
    },
    title: {
        color: '#fff',
        fontSize: 19,
        fontWeight: 'bold',
        flex: 1,
        textAlign: 'center',
    },
    goBackArrow: {
        marginLeft: 17,
    }
});