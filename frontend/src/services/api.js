const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

async function request(path, options = {}) {
  const { headers = {}, ...rest } = options;
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...headers,
    },
    ...rest,
  });

  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!response.ok) {
    const message =
      (data && (data.detail?.[0]?.msg || data.detail || data.message)) ||
      `Request failed (${response.status})`;
    const error = new Error(typeof message === 'string' ? message : JSON.stringify(message));
    error.status = response.status;
    throw error;
  }

  return data;
}

export const api = {
  health: () => request('/health'),

  createEvent: (payload) =>
    request('/api/events', { method: 'POST', body: JSON.stringify(payload) }),

  joinEvent: (payload) =>
    request('/api/events/join', { method: 'POST', body: JSON.stringify(payload) }),

  reconnectPlayer: (sessionToken) =>
    request('/api/sessions/reconnect', {
      method: 'POST',
      body: JSON.stringify({ session_token: sessionToken }),
    }),

  getMySession: (playerToken) =>
    request('/api/sessions/me', { headers: { 'X-Player-Token': playerToken } }),

  getEventDetail: (roomCode) => request(`/api/events/${roomCode}`),

  startEvent: (roomCode, hostToken) =>
    request(`/api/events/${roomCode}/start`, {
      method: 'POST',
      headers: { 'X-Host-Token': hostToken },
    }),

  finishEvent: (roomCode, hostToken) =>
    request(`/api/events/${roomCode}/finish`, {
      method: 'POST',
      headers: { 'X-Host-Token': hostToken },
    }),

  getCurrentRound: (roomCode) => request(`/api/events/${roomCode}/current-round`),

  startRound: (roomCode, hostToken, payload) =>
    request(`/api/events/${roomCode}/rounds/start`, {
      method: 'POST',
      headers: { 'X-Host-Token': hostToken },
      body: JSON.stringify(payload),
    }),

  getMyRoundState: (roundId, playerToken) =>
    request(`/api/rounds/${roundId}/me`, {
      headers: { 'X-Player-Token': playerToken },
    }),

  submitAnswer: (roundId, playerToken, content) =>
    request(`/api/rounds/${roundId}/submit`, {
      method: 'POST',
      headers: { 'X-Player-Token': playerToken },
      body: JSON.stringify({ content }),
    }),

  submitVote: (roundId, playerToken, payload) =>
    request(`/api/rounds/${roundId}/vote`, {
      method: 'POST',
      headers: { 'X-Player-Token': playerToken },
      body: JSON.stringify(payload),
    }),

  openVoting: (roomCode, roundId, hostToken) =>
    request(`/api/events/${roomCode}/rounds/${roundId}/voting`, {
      method: 'POST',
      headers: { 'X-Host-Token': hostToken },
    }),

  revealRound: (roomCode, roundId, hostToken) =>
    request(`/api/events/${roomCode}/rounds/${roundId}/reveal`, {
      method: 'POST',
      headers: { 'X-Host-Token': hostToken },
    }),

  endRound: (roomCode, roundId, hostToken) =>
    request(`/api/events/${roomCode}/rounds/${roundId}/end`, {
      method: 'POST',
      headers: { 'X-Host-Token': hostToken },
    }),

  getLeaderboard: (roomCode) => request(`/api/events/${roomCode}/leaderboard`),
};
