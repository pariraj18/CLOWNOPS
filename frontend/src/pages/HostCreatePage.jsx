import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Loader2, Sparkles } from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { api } from '../services/api';
import { getAllHostTokens, saveHostToken } from '../utils/storage';

export function HostCreatePage() {
  const navigate = useNavigate();
  const [name, setName] = useState('Friday All-Hands Chaos');
  const [hostNickname, setHostNickname] = useState('Boss');
  const [teamCount, setTeamCount] = useState(4);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const savedRooms = Object.keys(getAllHostTokens());

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await api.createEvent({
        name: name.trim(),
        host_nickname: hostNickname.trim(),
        team_count: Number(teamCount),
      });
      saveHostToken(res.event.room_code, res.host_token);
      navigate(`/host/${res.event.room_code}`);
    } catch (err) {
      setError(err.message || 'Unable to create event.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="clownops-backdrop flex min-h-screen flex-col">
      <Navbar />
      <main className="mx-auto flex w-full max-w-xl flex-1 flex-col justify-center px-4 py-12 sm:px-6">
        <div className="arcade-card rounded-3xl border-2 border-[#8b5cf6]/45 bg-[#131728] p-6 sm:p-8">
          <div className="inline-flex items-center gap-2 rounded-full border border-[#8b5cf6]/40 bg-[#8b5cf6]/15 px-3 py-1 font-mono text-xs font-bold text-[#ddd6fe]">
            <Sparkles className="h-3.5 w-3.5 text-[#a3e635]" />
            HOST SETUP
          </div>

          <h1 className="font-display mt-3 text-3xl font-bold text-white">Host a CLOWNOPS Event</h1>
          <p className="mt-2 text-sm text-slate-300">
            Generate a 6-digit room code, project the lobby, and run all four chaos modes live.
          </p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-5">
            <div>
              <label
                htmlFor="event-name"
                className="mb-1.5 block text-xs font-bold tracking-wider text-slate-300 uppercase"
              >
                Event Name
              </label>
              <input
                id="event-name"
                type="text"
                required
                minLength={2}
                maxLength={120}
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] px-4 py-3 text-sm font-medium text-white focus:border-[#8b5cf6] focus:outline-none"
                placeholder="e.g. Q4 Demo Day Afterparty"
              />
            </div>

            <div>
              <label
                htmlFor="host-nickname"
                className="mb-1.5 block text-xs font-bold tracking-wider text-slate-300 uppercase"
              >
                Host Nickname
              </label>
              <input
                id="host-nickname"
                type="text"
                required
                minLength={2}
                maxLength={50}
                value={hostNickname}
                onChange={(e) => setHostNickname(e.target.value)}
                className="w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] px-4 py-3 text-sm font-medium text-white focus:border-[#8b5cf6] focus:outline-none"
                placeholder="e.g. ProdLead"
              />
            </div>

            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label
                  htmlFor="team-count"
                  className="text-xs font-bold tracking-wider text-slate-300 uppercase"
                >
                  Number of Squads
                </label>
                <span className="rounded-md bg-[#f97316]/20 px-2.5 py-0.5 font-mono text-xs font-bold text-[#fb923c]">
                  {teamCount} Balanced Squads
                </span>
              </div>
              <input
                id="team-count"
                type="range"
                min={2}
                max={12}
                value={teamCount}
                onChange={(e) => setTeamCount(Number(e.target.value))}
                className="w-full accent-[#8b5cf6]"
              />
              <div className="mt-1 flex justify-between text-[11px] text-slate-400">
                <span>2 squads</span>
                <span>Assigned once · No reshuffle</span>
                <span>12 squads</span>
              </div>
            </div>

            {error && (
              <div className="rounded-xl border border-[#f97316]/50 bg-[#f97316]/15 px-4 py-2.5 text-xs font-semibold text-[#fed7aa]">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="arcade-btn flex w-full items-center justify-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-5 py-3.5 text-sm font-extrabold text-white"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              {loading ? 'Creating Room...' : 'Create Event & Get Room Code'}
              {!loading && <ArrowRight className="h-4 w-4 text-[#a3e635]" />}
            </button>
          </form>

          {savedRooms.length > 0 && (
            <div className="mt-6 border-t border-white/10 pt-5">
              <div className="text-xs font-bold tracking-wider text-slate-400 uppercase">
                Resume Hosted Room
              </div>
              <div className="mt-2.5 flex flex-wrap gap-2">
                {savedRooms.map((code) => (
                  <Link
                    key={code}
                    to={`/host/${code}`}
                    className="rounded-xl border border-white/15 bg-[#0b0d17] px-3 py-1.5 font-mono text-xs font-bold text-[#a3e635] hover:border-[#a3e635]"
                  >
                    Room {code} →
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
