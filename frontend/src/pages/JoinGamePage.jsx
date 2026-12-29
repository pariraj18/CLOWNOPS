import { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { ArrowRight, Loader2, RefreshCw, Users } from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { api } from '../services/api';
import { clearPlayerSession, getStoredPlayerSession, savePlayerSession } from '../utils/storage';

export function JoinGamePage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialCode = (searchParams.get('code') || '').replace(/\D/g, '').slice(0, 6);

  const [roomCode, setRoomCode] = useState(initialCode);
  const [nickname, setNickname] = useState('');
  const [loading, setLoading] = useState(false);
  const [reconnecting, setReconnecting] = useState(false);
  const [error, setError] = useState('');

  const stored = getStoredPlayerSession();

  const handleJoin = async (e) => {
    e.preventDefault();
    setError('');
    const cleanedCode = roomCode.trim();
    if (!/^\d{6}$/.test(cleanedCode)) {
      setError('Enter a valid 6-digit room code.');
      return;
    }

    setLoading(true);
    try {
      const res = await api.joinEvent({
        room_code: cleanedCode,
        nickname: nickname.trim(),
      });
      savePlayerSession(res.event.room_code, res.session_token);
      navigate(`/play/${res.event.room_code}`);
    } catch (err) {
      setError(err.message || 'Unable to join room.');
    } finally {
      setLoading(false);
    }
  };

  const handleReconnect = async () => {
    if (!stored?.token) return;
    setError('');
    setReconnecting(true);
    try {
      const res = await api.reconnectPlayer(stored.token);
      savePlayerSession(res.event.room_code, res.session_token);
      navigate(`/play/${res.event.room_code}`);
    } catch (err) {
      clearPlayerSession();
      setError(err.message || 'Previous session expired. Please join with a room code.');
    } finally {
      setReconnecting(false);
    }
  };

  return (
    <div className="clownops-backdrop flex min-h-screen flex-col">
      <Navbar />
      <main className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center px-4 py-12 sm:px-6">
        <div className="arcade-card rounded-3xl border-2 border-[#a3e635]/40 bg-[#131728] p-6 sm:p-8">
          <div className="inline-flex items-center gap-2 rounded-full border border-[#a3e635]/35 bg-[#a3e635]/10 px-3 py-1 font-mono text-xs font-bold text-[#a3e635]">
            <Users className="h-3.5 w-3.5" />
            PLAYER ENTRY
          </div>

          <h1 className="font-display mt-3 text-3xl font-bold text-white">Join a Game Room</h1>
          <p className="mt-2 text-sm text-slate-300">
            Enter the 6-digit code shown on the host screen and pick your nickname.
          </p>

          {stored && (
            <div className="mt-5 rounded-2xl border border-[#8b5cf6]/40 bg-[#8b5cf6]/10 p-4">
              <div className="text-xs font-semibold text-[#ddd6fe]">
                Saved session found{stored.roomCode ? ` for Room ${stored.roomCode}` : ''}.
              </div>
              <button
                type="button"
                disabled={reconnecting}
                onClick={handleReconnect}
                className="arcade-btn mt-2.5 inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-4 py-2 text-xs font-bold text-white"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${reconnecting ? 'animate-spin' : ''}`} />
                {reconnecting ? 'Reconnecting...' : 'Reconnect to My Session'}
              </button>
            </div>
          )}

          <form onSubmit={handleJoin} className="mt-6 space-y-5">
            <div>
              <label
                htmlFor="join-code"
                className="mb-1.5 block text-xs font-bold tracking-wider text-slate-300 uppercase"
              >
                6-Digit Room Code
              </label>
              <input
                id="join-code"
                type="text"
                inputMode="numeric"
                maxLength={6}
                required
                value={roomCode}
                onChange={(e) => setRoomCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                placeholder="482913"
                className="w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] px-4 py-3.5 text-center font-mono text-2xl font-extrabold tracking-[0.28em] text-[#a3e635] placeholder:text-slate-600 focus:border-[#a3e635] focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="join-nickname"
                className="mb-1.5 block text-xs font-bold tracking-wider text-slate-300 uppercase"
              >
                Nickname
              </label>
              <input
                id="join-nickname"
                type="text"
                required
                minLength={2}
                maxLength={40}
                value={nickname}
                onChange={(e) => setNickname(e.target.value)}
                placeholder="e.g. DeployNinja"
                className="w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] px-4 py-3 text-sm font-medium text-white placeholder:text-slate-500 focus:border-[#a3e635] focus:outline-none"
              />
            </div>

            {error && (
              <div className="rounded-xl border border-[#f97316]/50 bg-[#f97316]/15 px-4 py-2.5 text-xs font-semibold text-[#fed7aa]">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="arcade-btn flex w-full items-center justify-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#a3e635] px-5 py-3.5 text-sm font-extrabold text-[#0b0d17]"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              {loading ? 'Joining Lobby...' : 'Enter Lobby'}
              {!loading && <ArrowRight className="h-4 w-4" />}
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}
