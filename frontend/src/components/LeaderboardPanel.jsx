import { Trophy, Users } from 'lucide-react';

export function LeaderboardPanel({ leaderboard, projector = false }) {
  if (!leaderboard) return null;

  const teamScores = leaderboard.team_scores || [];
  const playerScores = leaderboard.player_scores || [];
  const topPlayers = projector ? playerScores.slice(0, 8) : playerScores.slice(0, 12);

  return (
    <div className={`grid gap-6 ${projector ? 'lg:grid-cols-2' : 'lg:grid-cols-2'}`}>
      {/* Squad Standings */}
      <div className="rounded-3xl border-2 border-[#8b5cf6]/35 bg-[#131728] p-5 sm:p-6">
        <div className="mb-4 flex items-center justify-between">
          <h3
            className={`font-display flex items-center gap-2 font-bold text-white ${
              projector ? 'text-2xl sm:text-3xl' : 'text-xl'
            }`}
          >
            <Trophy className="h-5 w-5 text-[#f97316]" />
            Squad Standings
          </h3>
          <span className="font-mono text-xs text-slate-400">{teamScores.length} squads</span>
        </div>

        {teamScores.length === 0 ? (
          <p className="text-sm text-slate-400">
            Teams will appear here once the host allocates squads.
          </p>
        ) : (
          <div className="space-y-2.5">
            {teamScores.map((team) => (
              <div
                key={team.team_id}
                className={`flex items-center justify-between rounded-2xl border border-white/10 bg-[#0b0d17] ${
                  projector ? 'px-5 py-4' : 'px-4 py-3'
                }`}
              >
                <div className="flex items-center gap-3">
                  <span
                    className={`font-mono font-bold ${
                      team.rank === 1
                        ? 'text-[#a3e635]'
                        : team.rank === 2
                          ? 'text-[#f97316]'
                          : 'text-slate-400'
                    } ${projector ? 'text-xl' : 'text-sm'}`}
                  >
                    #{team.rank}
                  </span>
                  <span
                    className="h-3 w-3 rounded-full"
                    style={{ backgroundColor: team.color_hex }}
                  />
                  <div>
                    <div
                      className={`font-display font-bold text-white ${
                        projector ? 'text-xl sm:text-2xl' : 'text-base'
                      }`}
                    >
                      {team.team_name}
                    </div>
                    <div className="text-xs text-slate-400">{team.member_count} players</div>
                  </div>
                </div>
                <div
                  className={`font-mono font-extrabold text-[#a3e635] ${
                    projector ? 'text-2xl' : 'text-base'
                  }`}
                >
                  {team.total_points} pts
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Individual MVP Standings */}
      <div className="rounded-3xl border-2 border-[#f97316]/35 bg-[#131728] p-5 sm:p-6">
        <div className="mb-4 flex items-center justify-between">
          <h3
            className={`font-display flex items-center gap-2 font-bold text-white ${
              projector ? 'text-2xl sm:text-3xl' : 'text-xl'
            }`}
          >
            <Users className="h-5 w-5 text-[#a3e635]" />
            Top Players
          </h3>
          <span className="font-mono text-xs text-slate-400">{playerScores.length} total</span>
        </div>

        {topPlayers.length === 0 ? (
          <p className="text-sm text-slate-400">No players scored yet.</p>
        ) : (
          <div className="space-y-2">
            {topPlayers.map((player) => (
              <div
                key={player.player_id}
                className={`flex items-center justify-between rounded-xl border border-white/10 bg-[#0b0d17] ${
                  projector ? 'px-4 py-3' : 'px-3.5 py-2.5'
                }`}
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span
                    className={`font-mono font-bold ${
                      player.rank === 1 ? 'text-[#a3e635]' : 'text-slate-400'
                    } ${projector ? 'text-lg' : 'text-xs'}`}
                  >
                    #{player.rank}
                  </span>
                  <div className="truncate">
                    <span
                      className={`font-semibold text-white ${
                        projector ? 'text-lg' : 'text-sm'
                      }`}
                    >
                      {player.nickname}
                    </span>
                    {player.team_name && (
                      <span className="ml-2 text-xs text-slate-400">({player.team_name})</span>
                    )}
                  </div>
                </div>
                <span
                  className={`font-mono font-bold text-[#f97316] ${
                    projector ? 'text-xl' : 'text-sm'
                  }`}
                >
                  {player.total_points}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
