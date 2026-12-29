import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  CheckCircle2,
  Clock,
  Eye,
  EyeOff,
  Lock,
  Radio,
  Send,
  ShieldAlert,
  Trophy,
  Users,
  Vote,
} from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { LeaderboardPanel } from '../components/LeaderboardPanel';
import { useRoomSocket } from '../hooks/useRoomSocket';
import { api } from '../services/api';
import { getStoredPlayerSession } from '../utils/storage';

export function PlayerArenaPage() {
  const { roomCode } = useParams();
  const stored = getStoredPlayerSession();
  const playerToken = stored?.token || null;

  const [session, setSession] = useState(null);
  const [detail, setDetail] = useState(null);
  const [currentRound, setCurrentRound] = useState(null);
  const [privateState, setPrivateState] = useState(null);
  const [roundResult, setRoundResult] = useState(null);
  const [leaderboard, setLeaderboard] = useState(null);
  const [remainingSeconds, setRemainingSeconds] = useState(0);

  const [answerText, setAnswerText] = useState('');
  const [showRole, setShowRole] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadPlayerArena = useCallback(async () => {
    if (!playerToken) {
      setLoading(false);
      return;
    }
    try {
      const [sess, evDetail, rnd, lb] = await Promise.all([
        api.reconnectPlayer(playerToken),
        api.getEventDetail(roomCode),
        api.getCurrentRound(roomCode),
        api.getLeaderboard(roomCode),
      ]);
      setSession(sess);
      setDetail(evDetail);
      setCurrentRound(rnd);
      setRemainingSeconds(rnd?.remaining_seconds ?? 0);
      setLeaderboard(lb);
      if (rnd) {
        const priv = await api.getMyRoundState(rnd.id, playerToken);
        setPrivateState(priv);
      }
    } catch (err) {
      setError(err.message || 'Unable to load player arena.');
    } finally {
      setLoading(false);
    }
  }, [playerToken, roomCode]);

  useEffect(() => {
    loadPlayerArena();
  }, [loadPlayerArena]);

  const handleWsMessage = useCallback(
    (msg) => {
      if (msg.type === 'lobby_updated' || msg.type === 'teams_allocated' || msg.type === 'event_finished') {
        setDetail(msg.detail);
        if (playerToken) {
          api.getMySession(playerToken).then(setSession).catch(() => {});
        }
        if (msg.type === 'event_finished' || msg.type === 'teams_allocated') {
          api.getLeaderboard(roomCode).then(setLeaderboard).catch(() => {});
        }
      } else if (msg.type === 'round_started') {
        setRoundResult(null);
        setAnswerText('');
        setShowRole(false);
        setCurrentRound(msg.round);
        setRemainingSeconds(msg.round.remaining_seconds);
        if (playerToken) {
          api.getMyRoundState(msg.round.id, playerToken).then(setPrivateState).catch(() => {});
        }
      } else if (msg.type === 'private_role') {
        setPrivateState((prev) => ({
          ...(prev || {}),
          round_id: msg.round_id,
          role_name: msg.role_name,
          private_clue: msg.private_clue,
          is_chaos_agent: msg.is_chaos_agent,
        }));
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
    [playerToken, roomCode]
  );

  const wsStatus = useRoomSocket({
    roomCode,
    role: 'player',
    token: playerToken,
    onMessage: handleWsMessage,
  });

  useEffect(() => {
    if (!currentRound || !['active', 'voting'].includes(currentRound.status)) return undefined;
    const timer = window.setInterval(() => {
      setRemainingSeconds((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [currentRound]);

  if (!playerToken || (session && session.event.room_code !== roomCode)) {
    return (
      <div className="clownops-backdrop flex min-h-screen flex-col">
        <Navbar />
        <div className="mx-auto flex max-w-md flex-1 flex-col items-center justify-center px-4 text-center">
          <ShieldAlert className="h-12 w-12 text-[#f97316]" />
          <h1 className="font-display mt-4 text-2xl font-bold text-white">Join Room {roomCode}</h1>
          <p className="mt-2 text-sm text-slate-300">
            Enter a nickname to receive your player session token and assigned squad.
          </p>
          <Link
            to={`/join?code=${roomCode}`}
            className="arcade-btn mt-6 rounded-xl border-2 border-[#0b0d17] bg-[#a3e635] px-6 py-3 text-sm font-extrabold text-[#0b0d17]"
          >
            Join Room {roomCode}
          </Link>
        </div>
      </div>
    );
  }

  const handleSubmitAnswer = async (contentToSend) => {
    if (!currentRound || !playerToken) return;
    setError('');
    setSubmitting(true);
    try {
      await api.submitAnswer(currentRound.id, playerToken, contentToSend);
      const priv = await api.getMyRoundState(currentRound.id, playerToken);
      setPrivateState(priv);
    } catch (err) {
      setError(err.message || 'Could not submit answer.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleVote = async (payload) => {
    if (!currentRound || !playerToken) return;
    setError('');
    setSubmitting(true);
    try {
      await api.submitVote(currentRound.id, playerToken, payload);
      const priv = await api.getMyRoundState(currentRound.id, playerToken);
      setPrivateState(priv);
    } catch (err) {
      setError(err.message || 'Could not submit vote.');
    } finally {
      setSubmitting(false);
    }
  };

  const player = session?.player;
  const event = detail?.event;
  const participants = detail?.participants || [];
  const roundOpen = currentRound && currentRound.status !== 'ended';
  const myScoreEntry = leaderboard?.player_scores?.find((p) => p.player_id === player?.id);

  return (
    <div className="clownops-backdrop flex min-h-screen flex-col">
      <Navbar />

      <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-6 sm:px-6">
        {loading ? (
          <div className="rounded-3xl border border-white/10 bg-[#131728] p-8 text-center text-slate-300">
            Connecting to Room {roomCode}...
          </div>
        ) : (
          <div className="space-y-5">
            {/* PLAYER HEADER CARD */}
            <div className="rounded-3xl border-2 border-[#8b5cf6]/45 bg-[#131728] p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-center gap-1.5 rounded-full border border-[#a3e635]/40 bg-[#a3e635]/10 px-2.5 py-0.5 font-mono text-[11px] font-bold text-[#a3e635]">
                      <Radio className="h-3 w-3" />
                      {wsStatus.toUpperCase()}
                    </span>
                    <span className="font-mono text-xs text-slate-400">ROOM {roomCode}</span>
                  </div>
                  <h1 className="font-display mt-2 text-2xl font-bold text-white">
                    {player?.nickname}
                  </h1>
                </div>

                <div className="flex items-center gap-2.5">
                  {player?.team_name ? (
                    <div
                      className="inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] px-3.5 py-2 text-xs font-extrabold text-[#0b0d17]"
                      style={{ backgroundColor: player.team_color || '#a3e635' }}
                    >
                      <Lock className="h-3.5 w-3.5" />
                      {player.team_name}
                    </div>
                  ) : (
                    <span className="rounded-xl border border-white/15 bg-[#0b0d17] px-3 py-2 text-xs font-semibold text-slate-300">
                      Squad pending...
                    </span>
                  )}
                  <div className="rounded-xl border border-white/15 bg-[#0b0d17] px-3.5 py-2 text-center">
                    <div className="text-[10px] text-slate-400 uppercase">Score</div>
                    <div className="font-mono text-sm font-bold text-[#f97316]">
                      {myScoreEntry?.total_points ?? 0}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {error && (
              <div className="rounded-2xl border border-[#f97316]/50 bg-[#f97316]/15 px-4 py-3 text-xs font-semibold text-[#fed7aa]">
                {error}
              </div>
            )}

            {/* LOBBY / WAITING STATE */}
            {!roundOpen && event?.status !== 'finished' && (
              <div className="rounded-3xl border border-white/15 bg-[#131728] p-6">
                <h2 className="font-display text-xl font-bold text-white">
                  {event?.teams_allocated
                    ? 'Squads Locked — Waiting for Next Round'
                    : 'In the Lobby — Waiting for Host to Start'}
                </h2>
                <p className="mt-1 text-sm text-slate-300">
                  {event?.teams_allocated
                    ? `You are locked into ${player?.team_name}. Keep your eyes on the host screen!`
                    : `${participants.length} player(s) joined. Teams will be assigned automatically once the host starts.`}
                </p>

                <div className="mt-4 flex flex-wrap gap-2">
                  {participants.slice(0, 40).map((p) => (
                    <span
                      key={p.id}
                      className="rounded-lg border border-white/10 bg-[#0b0d17] px-2.5 py-1 text-xs text-slate-200"
                    >
                      {p.nickname}
                    </span>
                  ))}
                  {participants.length > 40 && (
                    <span className="rounded-lg bg-[#0b0d17] px-2.5 py-1 font-mono text-xs text-[#a3e635]">
                      +{participants.length - 40} more
                    </span>
                  )}
                </div>
              </div>
            )}

            {/* ACTIVE ROUND CONTROLLER */}
            {roundOpen && (
              <div className="rounded-3xl border-2 border-[#a3e635]/45 bg-[#131728] p-5 sm:p-6">
                <div className="flex items-center justify-between gap-2 border-b border-white/10 pb-3">
                  <div>
                    <div className="font-mono text-xs font-bold text-[#a3e635] uppercase">
                      Round #{currentRound.round_number} · {currentRound.mode.replaceAll('_', ' ')}
                    </div>
                    <h2 className="font-display mt-1 text-xl font-bold text-white">
                      {currentRound.mission_title}
                    </h2>
                  </div>
                  <div className="flex items-center gap-1.5 rounded-xl border border-[#f97316]/40 bg-[#0b0d17] px-3 py-1.5 font-mono text-sm font-bold text-[#f97316]">
                    <Clock className="h-4 w-4" />
                    {remainingSeconds}s
                  </div>
                </div>

                <p className="mt-4 text-sm leading-relaxed text-slate-200">
                  {currentRound.prompt_text}
                </p>

                {/* MODE 1: SAVE THE LAUNCH */}
                {currentRound.mode === 'save_the_launch' && (
                  <div className="mt-5 space-y-4">
                    {privateState?.private_clue && (
                      <div className="rounded-2xl border border-[#8b5cf6]/45 bg-[#8b5cf6]/15 p-4">
                        <div className="font-mono text-[11px] font-bold text-[#ddd6fe] uppercase">
                          Your Private Squad Clue (Share Verbally!)
                        </div>
                        <p className="mt-1 text-sm font-semibold text-white">
                          {privateState.private_clue}
                        </p>
                      </div>
                    )}

                    {privateState?.team_has_submitted || privateState?.has_submitted ? (
                      <div className="flex items-center gap-2 rounded-2xl border border-[#a3e635]/45 bg-[#a3e635]/10 p-4 text-sm font-semibold text-[#a3e635]">
                        <CheckCircle2 className="h-5 w-5 shrink-0" />
                        Squad answer locked in: {privateState.my_submission}
                      </div>
                    ) : (
                      <div className="space-y-2.5">
                        <div className="text-xs font-bold tracking-wider text-slate-400 uppercase">
                          Pick One Final Fix for Your Squad
                        </div>
                        {currentRound.options.map((opt) => (
                          <button
                            key={opt}
                            type="button"
                            disabled={submitting || remainingSeconds === 0}
                            onClick={() => handleSubmitAnswer(opt)}
                            className="arcade-btn w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] px-4 py-3 text-left text-sm font-semibold text-white hover:border-[#a3e635]"
                          >
                            {opt}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* MODE 2: WHO DID IT */}
                {currentRound.mode === 'who_did_it' && (
                  <div className="mt-5 space-y-4">
                    <div className="rounded-2xl border border-[#f97316]/40 bg-[#0b0d17] p-4">
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-xs font-bold text-[#f97316] uppercase">
                          Secret Role &amp; Clue
                        </span>
                        <button
                          type="button"
                          onClick={() => setShowRole((prev) => !prev)}
                          className="inline-flex items-center gap-1 rounded-lg bg-white/10 px-2.5 py-1 text-xs font-semibold text-white"
                        >
                          {showRole ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                          {showRole ? 'Hide' : 'Tap to Reveal'}
                        </button>
                      </div>
                      {showRole && (
                        <div className="mt-3">
                          <div
                            className={`font-display text-lg font-bold ${
                              privateState?.is_chaos_agent ? 'text-[#f97316]' : 'text-[#a3e635]'
                            }`}
                          >
                            {privateState?.role_name || 'Detective'}
                          </div>
                          <p className="mt-1 text-sm text-slate-200">{privateState?.private_clue}</p>
                        </div>
                      )}
                    </div>

                    {privateState?.has_voted ? (
                      <div className="flex items-center gap-2 rounded-2xl border border-[#a3e635]/45 bg-[#a3e635]/10 p-4 text-sm font-semibold text-[#a3e635]">
                        <CheckCircle2 className="h-5 w-5 shrink-0" />
                        Your accusation vote is locked in!
                      </div>
                    ) : (
                      <div>
                        <div className="mb-2 text-xs font-bold tracking-wider text-slate-400 uppercase">
                          Vote for the Suspected Chaos Agent
                        </div>
                        <div className="grid grid-cols-2 gap-2">
                          {currentRound.suspects
                            .filter((s) => s.player_id !== player?.id)
                            .map((suspect) => (
                              <button
                                key={suspect.player_id}
                                type="button"
                                disabled={submitting || remainingSeconds === 0}
                                onClick={() => handleVote({ target_player_id: suspect.player_id })}
                                className="arcade-btn flex items-center justify-between rounded-xl border border-white/15 bg-[#0b0d17] px-3 py-2.5 text-left text-xs font-bold text-white hover:border-[#8b5cf6]"
                              >
                                <span className="truncate">{suspect.nickname}</span>
                                <Vote className="h-3.5 w-3.5 shrink-0 text-[#8b5cf6]" />
                              </button>
                            ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* MODE 3: MEME MAYHEM */}
                {currentRound.mode === 'meme_mayhem' && (
                  <div className="mt-5 space-y-4">
                    {currentRound.status === 'active' ? (
                      privateState?.has_submitted ? (
                        <div className="flex items-center gap-2 rounded-2xl border border-[#a3e635]/45 bg-[#a3e635]/10 p-4 text-sm font-semibold text-[#a3e635]">
                          <CheckCircle2 className="h-5 w-5 shrink-0" />
                          Caption submitted! Wait for the host to open voting.
                        </div>
                      ) : (
                        <form
                          onSubmit={(e) => {
                            e.preventDefault();
                            if (answerText.trim()) handleSubmitAnswer(answerText.trim());
                          }}
                          className="space-y-3"
                        >
                          <textarea
                            rows={3}
                            maxLength={300}
                            required
                            value={answerText}
                            onChange={(e) => setAnswerText(e.target.value)}
                            placeholder="Write your funniest workplace caption..."
                            className="w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] p-3.5 text-sm text-white focus:border-[#f97316] focus:outline-none"
                          />
                          <button
                            type="submit"
                            disabled={submitting || remainingSeconds === 0}
                            className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#f97316] px-5 py-2.5 text-sm font-extrabold text-[#0b0d17]"
                          >
                            <Send className="h-4 w-4" />
                            Submit Anonymous Caption
                          </button>
                        </form>
                      )
                    ) : privateState?.has_voted ? (
                      <div className="flex items-center gap-2 rounded-2xl border border-[#a3e635]/45 bg-[#a3e635]/10 p-4 text-sm font-semibold text-[#a3e635]">
                        <CheckCircle2 className="h-5 w-5 shrink-0" />
                        Vote cast! Waiting for final tally.
                      </div>
                    ) : (
                      <div className="space-y-2.5">
                        <div className="text-xs font-bold tracking-wider text-slate-400 uppercase">
                          Vote for the Funniest Caption (Cannot vote for your own)
                        </div>
                        {currentRound.anonymous_submissions
                          .filter((sub) => sub.content !== privateState?.my_submission)
                          .map((sub) => (
                            <button
                              key={sub.submission_id}
                              type="button"
                              disabled={submitting}
                              onClick={() =>
                                handleVote({ target_submission_id: sub.submission_id })
                              }
                              className="arcade-btn flex w-full items-center justify-between gap-3 rounded-xl border border-white/15 bg-[#0b0d17] px-4 py-3 text-left text-sm text-white hover:border-[#a3e635]"
                            >
                              <span>{sub.content}</span>
                              <Vote className="h-4 w-4 shrink-0 text-[#a3e635]" />
                            </button>
                          ))}
                      </div>
                    )}
                  </div>
                )}

                {/* MODE 4: CHAOS WHEEL */}
                {currentRound.mode === 'chaos_wheel' && (
                  <div className="mt-5 space-y-4">
                    {privateState?.has_submitted ? (
                      <div className="flex items-center gap-2 rounded-2xl border border-[#a3e635]/45 bg-[#a3e635]/10 p-4 text-sm font-semibold text-[#a3e635]">
                        <CheckCircle2 className="h-5 w-5 shrink-0" />
                        Challenge submitted: {privateState.my_submission}
                      </div>
                    ) : (
                      <form
                        onSubmit={(e) => {
                          e.preventDefault();
                          if (answerText.trim()) handleSubmitAnswer(answerText.trim());
                        }}
                        className="space-y-3"
                      >
                        <textarea
                          rows={3}
                          maxLength={300}
                          required
                          value={answerText}
                          onChange={(e) => setAnswerText(e.target.value)}
                          placeholder="Drop your Chaos Wheel response..."
                          className="w-full rounded-xl border-2 border-white/15 bg-[#0b0d17] p-3.5 text-sm text-white focus:border-[#c084fc] focus:outline-none"
                        />
                        <button
                          type="submit"
                          disabled={submitting || remainingSeconds === 0}
                          className="arcade-btn inline-flex items-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-5 py-2.5 text-sm font-extrabold text-white"
                        >
                          <Send className="h-4 w-4" />
                          Submit Response
                        </button>
                      </form>
                    )}

                    {currentRound.status === 'revealed' &&
                      currentRound.anonymous_submissions?.length > 0 && (
                        <div className="space-y-2 border-t border-white/10 pt-3">
                          <div className="font-mono text-xs font-bold text-[#c084fc] uppercase">
                            Revealed Responses
                          </div>
                          {currentRound.anonymous_submissions.map((sub) => (
                            <div
                              key={sub.submission_id}
                              className="rounded-xl border border-white/10 bg-[#0b0d17] px-3.5 py-2.5 text-xs text-white"
                            >
                              {sub.nickname && (
                                <span className="mr-2 font-bold text-[#a3e635]">
                                  {sub.nickname}:
                                </span>
                              )}
                              {sub.content}
                            </div>
                          ))}
                        </div>
                      )}
                  </div>
                )}
              </div>
            )}

            {/* ROUND RESULT REVEAL */}
            {roundResult && (
              <div className="rounded-3xl border-2 border-[#a3e635]/40 bg-[#131728] p-5">
                <div className="font-mono text-xs font-bold text-[#a3e635] uppercase">
                  Round Complete
                </div>
                <h3 className="font-display mt-1 text-xl font-bold text-white">
                  {roundResult.summary}
                </h3>
              </div>
            )}

            {/* FINAL EVENT BANNER */}
            {event?.status === 'finished' && (
              <div className="rounded-3xl border-2 border-[#a3e635] bg-[#131728] p-6 text-center">
                <Trophy className="mx-auto h-9 w-9 text-[#a3e635]" />
                <h2 className="font-display mt-2 text-2xl font-bold text-white">
                  Event Finished!
                </h2>
                <p className="mt-1 text-sm text-slate-300">
                  Final standings are locked below.
                </p>
              </div>
            )}

            {/* LEADERBOARD */}
            {leaderboard && (leaderboard.team_scores?.length > 0 || leaderboard.player_scores?.length > 0) && (
              <LeaderboardPanel leaderboard={leaderboard} />
            )}
          </div>
        )}
      </main>
    </div>
  );
}
