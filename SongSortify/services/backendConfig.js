import Constants from 'expo-constants';

const DEFAULT_BACKEND_PORT = '5001';

function extractHost(hostValue) {
    if (!hostValue || typeof hostValue !== 'string') {
        return null;
    }

    const withoutProtocol = hostValue.replace(/^[a-z]+:\/\//i, '');
    const host = withoutProtocol.split('/')[0]?.split(':')[0]?.trim();
    return host || null;
}

export function getBackendUrl() {
    const configuredUrl = process.env.EXPO_PUBLIC_BACKEND_URL?.trim();
    if (configuredUrl) {
        return configuredUrl.replace(/\/+$/, '');
    }

    const host =
        extractHost(Constants.expoConfig?.hostUri) ??
        extractHost(Constants.manifest2?.extra?.expoGo?.debuggerHost) ??
        extractHost(Constants.manifest?.debuggerHost) ??
        extractHost(Constants.linkingUri);

    if (host) {
        return `http://${host}:${DEFAULT_BACKEND_PORT}`;
    }

    return `http://127.0.0.1:${DEFAULT_BACKEND_PORT}`;
}
