import { useEffect, useRef, useState } from 'react';

const WS_BASE = (import.meta.env.VITE_WS_BASE_URL || `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}`).replace(/\/$/, '');

export function useRoomSocket({ roomCode, role, token, onMessage }) {
  const [status, setStatus] = useState('disconnected');
  const onMessageRef = useRef(onMessage);
  onMessageRef.current = onMessage;

  useEffect(() => {
    if (!roomCode || !token) return undefined;

    let ws = null;
    let pingTimer = null;
    let reconnectTimer = null;
    let closedByUser = false;
    let attempt = 0;

    const connect = () => {
      if (closedByUser) return;
      setStatus(attempt === 0 ? 'connecting' : 'reconnecting');

      const url = `${WS_BASE}/ws/${encodeURIComponent(roomCode)}?role=${encodeURIComponent(
        role
      )}&token=${encodeURIComponent(token)}`;
      ws = new WebSocket(url);

      ws.onopen = () => {
        attempt = 0;
        setStatus('connected');
        pingTimer = window.setInterval(() => {
          if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'ping' }));
          }
        }, 20000);
      };

      ws.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          onMessageRef.current?.(payload);
        } catch {
          // Ignore malformed frame
        }
      };

      ws.onclose = (event) => {
        if (pingTimer) window.clearInterval(pingTimer);
        if (closedByUser) return;
        // Stop retrying if auth/room permanently rejected
        if (event.code >= 4400 && event.code < 4500) {
          setStatus('unauthorized');
          return;
        }
        setStatus('reconnecting');
        const delay = Math.min(8000, 1000 * Math.pow(1.5, attempt));
        attempt += 1;
        reconnectTimer = window.setTimeout(connect, delay);
      };

      ws.onerror = () => {
        ws?.close();
      };
    };

    connect();

    return () => {
      closedByUser = true;
      if (pingTimer) window.clearInterval(pingTimer);
      if (reconnectTimer) window.clearTimeout(reconnectTimer);
      ws?.close();
    };
  }, [roomCode, role, token]);

  return status;
}
