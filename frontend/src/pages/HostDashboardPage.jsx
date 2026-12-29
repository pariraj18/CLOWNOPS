import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  CheckCircle2,
  Clock,
  Eye,
  Flag,
  Lock,
  Monitor,
  Play,
  Radio,
  ShieldAlert,
  Shuffle,
  Trophy,
  Users,
  Vote,
} from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { LeaderboardPanel } from '../components/LeaderboardPanel';
import { useRoomSocket } from '../hooks/useRoomSocket';
import { api } from '../services/api';
import { getHostToken } from '../utils/storage';

const MODE_CONTROLS = [
  {
    key: 'save_the_launch',
    label: 'Save the Launch',
    desc: 'Team mission with private clues',
    accent: 'bg-[#a3e635] text-[#0b0d17]',
  },
  {
    key: 'who_did_it',
    label: 'Who Did It?',
    desc: 'Hidden Chaos Agent social deduction',
    accent: 'bg-[#8b5cf6] text-white',
  },
  {
    key: 'meme_mayhem',
    label: 'Meme Mayhem',
    desc: 'Anonymous caption battle + voting',
    accent: 'bg-[#f97316] text-[#0b0d17]',
  },
  {
    key: 'chaos_wheel',
    label: 'Chaos Wheel',
    desc: 'Wildcard workplace prompts',
    accent: 'bg-[#c084fc] text-[#0b0d17]',
  },
];

export function HostDashboardPage() {
  const { roomCode } = useParams();
  const hostToken = getHostToken(roomCode);

  const [detail, setDetail] = useState(null);
  const [currentRound, setCurrentRound] = useState(null);
  const [roundResult, setRoundResult] = useState(null);
  const [leaderboard, setLeaderboard] = useState(null);
  const [remainingSeconds, setRemainingSeconds] = useState(0);
  const [duration, setDuration] = useState(60);
  const [projectorMode, setProjectorMode] = useState(false);
  const [busyAction, setBusyAction] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadSnapshot = useCallback(async () => {
    try {
      const [evDetail, roundData, lbData] = await Promise.all([
        api.getEventDetail(roomCode),
        api.getCurrentRound(roomCode),
        api.getLeaderboard(roomCode),
      ]);
      setDetail(evDetail);
      setCurrentRound(roundData);
      setRemainingSeconds(roundData?.remaining_seconds ?? 0);
      setLeaderboard(lbData);
    } catch (err) {
      setError(err.message || 'Unable to load host room.');
    } finally {
      setLoading(false);
    }
  }, [roomCode]);

  useEffect(() => {
    loadSnapshot();
  }, [loadSnapshot]);

  const handleWsMessage = useCallback(
    (msg) => {
      if (msg.type === 'lobby_updated' || msg.type === 'teams_allocated' || msg.type === 'event_finished') {
        setDetail(msg.detail);
        api.getLeaderboard(roomCode).then(setLeaderboard).catch(() => {});
      } else if (msg.type === 'round_started') {
        setRoundResult(null);
        setCurrentRound(msg.round);
        setRemainingSeconds(msg.round.remaining_seconds);
      } else if (msg.type === 'round_updated') {
        setCurrentRound(msg.round);
        setRemainingSeconds(msg.round.remaining_seconds);
      } else if (msg.type === 'round_timer') {
        setRemainingSeconds(msg.remaining_seconds);
      } else if (msg.type === 'round_timer_expired') {
        setRemainingSeconds(0);
      } else if (msg.type === 'round_ended') {
        setRoundResult(msg.result);
        setLeaderboard(msg.leaderboard);
        setCurrentRound((prev) => (prev ? { ...prev, status: 'ended' } : prev));
        setRemainingSeconds(0);
      }
    },
    [roomCode]
  );

  const wsStatus = useRoomSocket({
    roomCode,
    role: 'host',
    token: hostToken,
    onMessage: handleWsMessage,
  });

  useEffect(() => {
    if (!currentRound || !['active', 'voting'].includes(currentRound.status)) return undefined;
    const timer = window.setInterval(() => {
      setRemainingSeconds((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [currentRound]);

  if (!hostToken) {
    return (
      <div className="clownops-backdrop flex min-h-screen flex-col">
        <Navbar />
        <div className="mx-auto flex max-w-lg flex-1 flex-col items-center justify-center px-4 text-center">
          <ShieldAlert className="h-12 w-12 text-[#f97316]" />
          <h1 className="font-display mt-4 text-2xl font-bold text-white">
            Host Authorization Missing
          </h1>
          <p className="mt-2 text-sm text-slate-300">
            No host token found in this browser for room <span className="font-mono">{roomCode}</span>.
            Create a new event from the Host page.
          </p>
          <Link
            to="/host"
            className="arcade-btn mt-6 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-6 py-3 text-sm font-bold text-white"
          >
            Go to Host Setup
          </Link>
        </div>
      </div>
    );
  }

  const runAction = async (label, fn) => {
    setError('');
    setBusyAction(label);
    try {
      await fn();
    } catch (err) {
      setError(err.message || 'Action failed');
    } finally {
      setBusyAction('');
    }
  };

  const event = detail?.event;
  const participants = detail?.participants || [];
  const teams = detail?.teams || [];
  const roundOpen = currentRound && currentRound.status !== 'ended';

  return (
    <div className="clownops-backdrop flex min-h-screen flex-col">
      {!projectorMode && <Navbar />}

      <main className={`mx-auto w-full flex-1 px-4 py-6 sm:px-6 ${projectorMode ? 'max-w-7xl' : 'max-w-6xl'}`}>
        {loading ? (
          <div className="rounded-3xl border border-white/10 bg-[#131728] p-10 text-center text-slate-300">
            Loading Host Control Center...
          </div>
        ) : (
          <div className="space-y-6">
            {/* TOP BANNER */}
            <div className="flex flex-col gap-4 rounded-3xl border-2 border-[#8b5cf6]/45 bg-[#131728] p-5 sm:flex-row sm:items-center sm:justify-between sm:p-6">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-[#a3e635]/40 bg-[#a3e635]/10 px-2.5 py-1 font-mono text-[11px] font-bold text-[#a3e635]">
                    <Radio className="h-3 w-3" />
                    WS: {wsStatus.toUpperCase()}
                  </span>
                  <span className="rounded-full border border-white/15 bg-[#0b0d17] px-2.5 py-1 font-mono text-[11px] font-bold text-slate-300 uppercase">
                    Status: {event?.status}
                  </span>
                </div>
                <h1
                  className={`font-display mt-2 font-bold text-white ${
                    projectorMode ? 'text-3xl sm:text-5xl' : 'text-2xl sm:text-3xl'
                  }`}
                >
                  {event?.name}
                </h1>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <div className="rounded-2xl border-2 border-[#a3e635]/50 bg-[#0b0d17] px-5 py-3 text-center">
                  <div className="text-[10px] font-bold tracking-widest text-slate-400 uppercase">
                    Room Code
                  </div>
                  <div
                    className={`font-mono font-extrabold tracking-[0.22em] text-[#a3e635] ${
                      projectorMode ? 'text-4xl sm:text-5xl' : 'text-2xl sm:text-3xl'
                    }`}
                  >
                    {roomCode}
                  </div>
                </div>

                <div className="rounded-2xl border border-white/15 bg-[#0b0d17] px-4 py-3 text-center">
                  <div className="text-[10px] font-bold tracking-widest text-slate-400 uppercase">
                    Players
                  </div>
                  <div
                    className={`font-mono font-extrabold text-white ${
                      projectorMode ? 'text-4xl sm:text-5xl' : 'text-2xl sm:text-3xl'
                    }`}
                  >
                    {participants.length}
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => setProjectorMode((prev) => !prev)}
                  className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-white/20 bg-[#1c223a] px-4 py-3 text-xs font-bold text-white"
                >
                  <Monitor className="h-4 w-4 text-[#f97316]" />
                  {projectorMode ? 'Exit Projector' : 'Projector Mode'}
                </button>
              </div>
            </div>

            {error && (
              <div className="rounded-2xl border border-[#f97316]/50 bg-[#f97316]/15 px-4 py-3 text-sm font-semibold text-[#fed7aa]">
                {error}
              </div>
            )}

            {/* TEAM ALLOCATION / LOBBY CONTROL */}
            {!event?.teams_allocated ? (
              <div className="rounded-3xl border-2 border-[#a3e635]/40 bg-[#131728] p-6">
                <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <h2 className="font-display text-2xl font-bold text-white">
                      Waiting for Players to Join
                    </h2>
                    <p className="mt-1 text-sm text-slate-300">
                      Share room code <span className="font-mono font-bold text-[#a3e635]">{roomCode}</span>.
                      Once started, {event?.team_count} balanced squads lock automatically (no reshuffles).
                    </p>
                  </div>
                  <button
                    type="button"
                    disabled={participants.length < 2 || busyAction === 'start'}
                    onClick={() =>
                      runAction('start', async () => {
                        const updated = await api.startEvent(roomCode, hostToken);
                        setDetail(updated);
                        const lb = await api.getLeaderboard(roomCode);
                        setLeaderboard(lb);
                      })
                    }
                    className="arcade-btn inline-flex shrink-0 items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#a3e635] px-6 py-3.5 text-sm font-extrabold text-[#0b0d17]"
                  >
                    <Shuffle className="h-4 w-4" />
                    {busyAction === 'start' ? 'Locking Squads...' : 'Start Event & Lock Teams'}
                  </button>
                </div>

                <div className="mt-5 flex flex-wrap gap-2">
                  {participants.length === 0 ? (
                    <span className="text-sm text-slate-400">
                      No players joined yet. Open <span className="font-mono text-white">/join</span> on a phone or tab!
                    </span>
                  ) : (
                    participants.map((p) => (
                      <span
                        key={p.id}
                        className="inline-flex items-center gap-1.5 rounded-xl border border-white/10 bg-[#0b0d17] px-3 py-1.5 text-xs font-semibold text-white"
                      >
                        <span
                          className={`h-2 w-2 rounded-full ${
                            p.is_connected ? 'bg-[#a3e635]' : 'bg-slate-500'
                          }`}
                        />
                        {p.nickname}
                      </span>
                    ))
                  )}
                </div>
              </div>
            ) : null}

            {/* ACTIVE ROUND PANEL */}
            {roundOpen && (
              <div className="rounded-3xl border-2 border-[#f97316]/50 bg-[#131728] p-6">
                <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/10 pb-4">
                  <div>
                    <div className="font-mono text-xs font-bold tracking-widest text-[#f97316] uppercase">
                      Round #{currentRound.round_number} · {currentRound.mode.replaceAll('_', ' ')} ·{' '}
                      {currentRound.status}
                    </div>
                    <h2
                      className={`font-display mt-1 font-bold text-white ${
                        projectorMode ? 'text-3xl sm:text-4xl' : 'text-2xl'
                      }`}
                    >
                      {currentRound.mission_title}
                    </h2>
                  </div>

                  <div className="flex items-center gap-3">
                    <div className="rounded-2xl border border-[#f97316]/40 bg-[#0b0d17] px-4 py-2 text-center">
                      <div className="flex items-center justify-center gap-1 text-[10px] font-bold text-slate-400 uppercase">
                        <Clock className="h-3 w-3 text-[#f97316]" />
                        Timer
                      </div>
                      <div
                        className={`font-mono font-extrabold ${
                          remainingSeconds <= 10 ? 'text-[#f97316]' : 'text-[#a3e635]'
                        } ${projectorMode ? 'text-3xl sm:text-4xl' : 'text-2xl'}`}
                      >
                        {remainingSeconds}s
                      </div>
                    </div>
                  </div>
                </div>

                <p
                  className={`mt-4 leading-relaxed text-slate-200 ${
                    projectorMode ? 'text-xl sm:text-2xl' : 'text-base'
                  }`}
                >
                  {currentRound.prompt_text}
                </p>

                <div className="mt-4 flex flex-wrap items-center gap-4 text-xs font-mono text-slate-300">
                  <span>Submissions: {currentRound.submission_count}</span>
                  <span>Votes: {currentRound.vote_count}</span>
                </div>

                {/* Live Submissions Preview for Meme Mayhem / Chaos Wheel */}
                {currentRound.anonymous_submissions?.length > 0 && (
                  <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {currentRound.anonymous_submissions.map((sub) => (
                      <div
                        key={sub.submission_id}
                        className="rounded-2xl border border-white/15 bg-[#0b0d17] p-4"
                      >
                        {sub.nickname && (
                          <div className="mb-1 font-mono text-[11px] font-bold text-[#a3e635]">
                            {sub.nickname}
                          </div>
                        )}
                        <div className={`text-white ${projectorMode ? 'text-lg' : 'text-sm'}`}>
                          {sub.content}
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {!projectorMode && (
                  <div className="mt-6 flex flex-wrap gap-3">
                    {currentRound.mode === 'meme_mayhem' && currentRound.status === 'active' && (
                      <button
                        type="button"
                        disabled={Boolean(busyAction)}
                        onClick={() =>
                          runAction('voting', async () => {
                            const updated = await api.openVoting(
                              roomCode,
                              currentRound.id,
                              hostToken
                            );
                            setCurrentRound(updated);
                            setRemainingSeconds(updated.remaining_seconds);
                          })
                        }
                        className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-4 py-2.5 text-sm font-bold text-white"
                      >
                        <Vote className="h-4 w-4" />
                        Open Caption Voting
                      </button>
                    )}

                    {currentRound.mode === 'chaos_wheel' && currentRound.status === 'active' && (
                      <button
                        type="button"
                        disabled={Boolean(busyAction)}
                        onClick={() =>
                          runAction('reveal', async () => {
                            const updated = await api.revealRound(
                              roomCode,
                              currentRound.id,
                              hostToken
                            );
                            setCurrentRound(updated);
                          })
                        }
                        className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-4 py-2.5 text-sm font-bold text-white"
                      >
                        <Eye className="h-4 w-4" />
                        Reveal Responses on Screen
                      </button>
                    )}

                    <button
                      type="button"
                      disabled={Boolean(busyAction)}
                      onClick={() =>
                        runAction('end_round', async () => {
                          const res = await api.endRound(roomCode, currentRound.id, hostToken);
                          setRoundResult(res);
                          setCurrentRound((prev) => (prev ? { ...prev, status: 'ended' } : prev));
                          const lb = await api.getLeaderboard(roomCode);
                          setLeaderboard(lb);
                        })
                      }
                      className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#f97316] px-5 py-2.5 text-sm font-extrabold text-[#0b0d17]"
                    >
                      <CheckCircle2 className="h-4 w-4" />
                      {busyAction === 'end_round' ? 'Scoring...' : 'End & Score Round'}
                    </button>
                  </div>
                )}
              </div>
            )}

            {/* ROUND RESULTS SUMMARY */}
            {roundResult && (
              <div className="rounded-3xl border-2 border-[#a3e635]/45 bg-[#131728] p-6">
                <div className="font-mono text-xs font-bold tracking-widest text-[#a3e635] uppercase">
                  Round Results
                </div>
                <h3
                  className={`font-display mt-1 font-bold text-white ${
                    projectorMode ? 'text-2xl sm:text-3xl' : 'text-xl'
                  }`}
                >
                  {roundResult.summary}
                </h3>

                {roundResult.correct_answer && (
                  <p className="mt-2 text-sm text-slate-300">
                    Correct Fix:{' '}
                    <span className="font-bold text-[#a3e635]">{roundResult.correct_answer}</span>
                  </p>
                )}

                {roundResult.revealed_chaos_agents?.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-2">
                    {roundResult.revealed_chaos_agents.map((agent) => (
                      <span
                        key={agent.player_id}
                        className="rounded-xl border border-[#f97316]/50 bg-[#f97316]/15 px-3 py-1.5 text-xs font-bold text-[#fed7aa]"
                      >
                        Chaos Agent: {agent.nickname} ({agent.votes_received} votes)
                      </span>
                    ))}
                  </div>
                )}

                {roundResult.winning_submissions?.length > 0 && (
                  <div className="mt-3 space-y-2">
                    {roundResult.winning_submissions.map((w) => (
                      <div
                        key={w.submission_id}
                        className="rounded-xl border border-[#a3e635]/40 bg-[#0b0d17] p-3 text-sm text-white"
                      >
                        <span className="font-bold text-[#a3e635]">{w.nickname}:</span> {w.content}{' '}
                        <span className="font-mono text-xs text-slate-400">({w.votes} votes)</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* HOST ROUND LAUNCHER (hidden in projector mode & while round is open) */}
            {!projectorMode && event?.teams_allocated && !roundOpen && event?.status !== 'finished' && (
              <div className="rounded-3xl border border-white/15 bg-[#131728] p-6">
                <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <h2 className="font-display text-xl font-bold text-white">Launch Next Round</h2>
                    <p className="text-xs text-slate-400">
                      Pick a game mode and round timer. All connected players receive updates live.
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <label htmlFor="round-duration" className="text-xs font-semibold text-slate-300">
                      Timer:
                    </label>
                    <select
                      id="round-duration"
                      value={duration}
                      onChange={(e) => setDuration(Number(e.target.value))}
                      className="rounded-xl border border-white/15 bg-[#0b0d17] px-3 py-1.5 font-mono text-xs font-bold text-white"
                    >
                      <option value={45}>45s</option>
                      <option value={60}>60s</option>
                      <option value={90}>90s</option>
                      <option value={120}>120s</option>
                    </select>
                  </div>
                </div>

                <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  {MODE_CONTROLS.map((m) => (
                    <button
                      key={m.key}
                      type="button"
                      disabled={Boolean(busyAction)}
                      onClick={() =>
                        runAction(`start_${m.key}`, async () => {
                          setRoundResult(null);
                          const rnd = await api.startRound(roomCode, hostToken, {
                            mode: m.key,
                            duration_seconds: duration,
                          });
                          setCurrentRound(rnd);
                          setRemainingSeconds(rnd.remaining_seconds);
                        })
                      }
                      className="arcade-card flex flex-col justify-between rounded-2xl border border-white/15 bg-[#0b0d17] p-4 text-left hover:border-[#8b5cf6]"
                    >
                      <div>
                        <span
                          className={`inline-block rounded-md px-2 py-0.5 font-mono text-[10px] font-bold uppercase ${m.accent}`}
                        >
                          Launch
                        </span>
                        <div className="font-display mt-2.5 text-lg font-bold text-white">
                          {m.label}
                        </div>
                        <p className="mt-1 text-xs text-slate-400">{m.desc}</p>
                      </div>
                      <div className="mt-3 inline-flex items-center gap-1 font-mono text-xs font-bold text-[#a3e635]">
                        <Play className="h-3.5 w-3.5" /> Start Round
                      </div>
                    </button>
                  ))}
                </div>

                <div className="mt-5 flex justify-end border-t border-white/10 pt-4">
                  <button
                    type="button"
                    disabled={Boolean(busyAction)}
                    onClick={() =>
                      runAction('finish', async () => {
                        const updated = await api.finishEvent(roomCode, hostToken);
                        setDetail(updated);
                        const lb = await api.getLeaderboard(roomCode);
                        setLeaderboard(lb);
                      })
                    }
                    className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-white/20 bg-[#1c223a] px-4 py-2 text-xs font-bold text-white"
                  >
                    <Flag className="h-3.5 w-3.5 text-[#f97316]" />
                    End Event &amp; Show Final Results
                  </button>
                </div>
              </div>
            )}

            {/* TEAM ROSTER OVERVIEW */}
            {teams.length > 0 && (
              <div className="rounded-3xl border border-white/10 bg-[#131728] p-6">
                <div className="mb-4 flex items-center justify-between">
                  <h2 className="font-display flex items-center gap-2 text-xl font-bold text-white">
                    <Lock className="h-4 w-4 text-[#a3e635]" />
                    Locked Balanced Squads
                  </h2>
                  <span className="font-mono text-xs text-slate-400">One-time allocation</span>
                </div>
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  {teams.map((team) => (
                    <div
                      key={team.id}
                      className="rounded-2xl border border-white/10 bg-[#0b0d17] p-4"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-display font-bold text-white">{team.name}</span>
                        <span
                          className="rounded-md px-2 py-0.5 font-mono text-[11px] font-bold text-[#0b0d17]"
                          style={{ backgroundColor: team.color_hex }}
                        >
                          {team.member_count}
                        </span>
                      </div>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {team.members.map((member) => (
                          <span
                            key={member}
                            className="rounded-md bg-white/5 px-2 py-0.5 text-[11px] text-slate-300"
                          >
                            {member}
                          </span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* LIVE LEADERBOARD */}
            {event?.status === 'finished' && (
              <div className="rounded-3xl border-2 border-[#a3e635] bg-[#131728] p-6 text-center">
                <Trophy className="mx-auto h-10 w-10 text-[#a3e635]" />
                <h2 className="font-display mt-2 text-3xl font-bold text-white">
                  Final CLOWNOPS Results
                </h2>
                <p className="mt-1 text-sm text-slate-300">
                  The chaos has settled. Here are your winning squads and MVPs!
                </p>
              </div>
            )}

            <LeaderboardPanel leaderboard={leaderboard} projector={projectorMode} />
          </div>
        )}
      </main>
    </div>
  );
}
