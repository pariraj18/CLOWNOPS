const PLAYER_TOKEN_KEY = 'clownops_player_token';
const PLAYER_ROOM_KEY = 'clownops_player_room';
const HOST_TOKENS_KEY = 'clownops_host_tokens';

export function savePlayerSession(roomCode, sessionToken) {
  localStorage.setItem(PLAYER_TOKEN_KEY, sessionToken);
  localStorage.setItem(PLAYER_ROOM_KEY, roomCode);
}

export function getStoredPlayerSession() {
  const token = localStorage.getItem(PLAYER_TOKEN_KEY);
  const roomCode = localStorage.getItem(PLAYER_ROOM_KEY);
  if (!token) return null;
  return { token, roomCode };
}

export function clearPlayerSession() {
  localStorage.removeItem(PLAYER_TOKEN_KEY);
  localStorage.removeItem(PLAYER_ROOM_KEY);
}

export function saveHostToken(roomCode, hostToken) {
  const current = getAllHostTokens();
  current[roomCode] = hostToken;
  localStorage.setItem(HOST_TOKENS_KEY, JSON.stringify(current));
}

export function getHostToken(roomCode) {
  return getAllHostTokens()[roomCode] || null;
}

export function getAllHostTokens() {
  try {
    const raw = localStorage.getItem(HOST_TOKENS_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}
