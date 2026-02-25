import { StyleSheet, Text, View, TouchableOpacity, StatusBar } from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import { SafeAreaView } from 'react-native-safe-area-context';
import { FontAwesome6 } from '@expo/vector-icons';
import { useState } from 'react';
import { tabOptions } from '../constants/categories';

const options = ['Vibe', 'Genre', 'Year', 'Artist'];

export default function CategorySelection({ navigation }) {

    const [selected, setSelected] = useState('Vibe');

    const cardStyles = {
    Vibe: styles.vibeCard,
    Genre: styles.genreCard,
    Year: styles.yearCard,
    Artist: styles.cardCircle,
};

    return (
        <SafeAreaView style={styles.container}>
            <View style={styles.top}>
                <TouchableOpacity style={styles.goBackArrow} onPress={() => navigation.navigate('Home')}>
                    <MaterialIcons name="arrow-back-ios" size={26} color="#ffffff" />
                </TouchableOpacity>
                <Text style={styles.title}>Create Your Mix</Text>
                <View style={{ width: 28 + 16 }} />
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
            {/* Year card */}
            {selected === 'Year' ? (
                <View style={styles.yearView}>
                    <Text style={styles.yearLabel}>BY DECADE</Text>
                    <View style={styles.grid}>
                        {tabOptions.Year.Decades.map((option) => (
                            <TouchableOpacity key={option} style={cardStyles.Year}>
                                <Text style={styles.yearCardText}>{option}</Text>
                            </TouchableOpacity>
                        ))}
                    </View>
                    <Text style={styles.yearLabel}>ICONIC YEARS</Text>
                    <View style={styles.grid}>
                        {tabOptions.Year.Iconic.map((option) => (
                            <TouchableOpacity key={option} style={cardStyles.Year}>
                                <Text style={styles.yearCardText}>{option}</Text>
                            </TouchableOpacity>
                        ))}
                    </View>
                </View>
            ) : (
                <View style={styles.grid}>
                    {tabOptions[selected].map((option) => (
                        <TouchableOpacity key={option} style={cardStyles[selected]}>
                            <Text style={styles.cardText}>{option}</Text>
                        </TouchableOpacity>
                    ))}
                </View>
            )}
            <View style={styles.generateButton}>
                <TouchableOpacity style={styles.genButton}>
                    <FontAwesome6 name="wand-magic-sparkles" size={21} color="#000000" style={{ marginRight: 6}}/>
                    <Text style={styles.generateText}>Generate Combined Mix</Text>
                </TouchableOpacity>
            </View>      
        <StatusBar style='light' />
        </SafeAreaView>

    );
}

const styles = StyleSheet.create({
    // CREATE YOUR MIX AND BACK ARROW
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
    },
    // TABS
    tabBar: {
        backgroundColor: '#161515',
        flexDirection: 'row',
        width: '90%',
        borderRadius: 10,
        marginTop: 22,
    },
    tab: {
        flex: 1,
        alignItems: 'center',
    },
    tabText: {
        padding: 15,
        textAlign: 'center',
        color: '#797878',
        fontSize: 16,
    },
    activeTab: {
        backgroundColor: '#1DB954',
        borderRadius: 10,
    },
    activeTabText: {
        color: '#000000',
    },
    // GENERATE BUTTON
    generateButton: {
        backgroundColor: '#1DB954',
        borderRadius: 30,
        width: '90%',
        flexDirection: 'row',
        justifyContent: 'center',
        padding: 25,
        marginTop: 'auto',
    },
    generateText: {
        fontSize: 21,
    },
    genButton: {
        flexDirection: 'row',
        alignItems: 'center',
    },
    // GENERAL CARD GRID
    grid: {
        flexDirection:'row',
        flexWrap: 'wrap',
        width: '100%',
    }, 
    // YEAR MAPPING
    yearLabel: {
        color: '#797878',
        padding: 10,
        fontSize: 16,
    },
    yearView: {
        width: '90%',
        marginTop: 19,
    }, 
    yearCard: {
        backgroundColor: '#161515',
        padding: 18,
        borderRadius: 7,
        width: '30%',
        margin: '1.5%',
        alignItems: 'center',
        borderWidth: .2,
        borderColor: '#4f4c4c',
    },
    yearCardText: {
        color: '#939191',
        fontSize: 15,
    },
});