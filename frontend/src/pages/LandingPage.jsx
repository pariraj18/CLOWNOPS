import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Clock,
  Lock,
  Monitor,
  Radio,
  ShieldCheck,
  Smartphone,
  Sparkles,
  Trophy,
  Users,
} from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { HeroIllustration } from '../components/HeroIllustration';
import { BrandMark } from '../components/BrandMark';

const GAME_MODES = [
  {
    id: 'save-the-launch',
    tag: 'TEAM MISSION',
    title: 'Save the Launch',
    points: '+100 pts (+30 fastest)',
    accent: 'text-[#a3e635]',
    border: 'border-[#a3e635]/35',
    summary:
      'Production is melting right before demo day. Each squad member gets a different private clue—piece them together and ship one fix fast.',
  },
  {
    id: 'who-did-it',
    tag: 'SOCIAL DEDUCTION',
    title: 'Who Did It?',
    points: '+40 catch / +50 bluff',
    accent: 'text-[#8b5cf6]',
    border: 'border-[#8b5cf6]/35',
    summary:
      'Someone dropped a prod table or hit Reply-All. Secret Chaos Agents hide in the crowd while detectives cross-check alibis and vote.',
  },
  {
    id: 'meme-mayhem',
    tag: 'CAPTION CLASH',
    title: 'Meme Mayhem',
    points: '+50 winning caption',
    accent: 'text-[#f97316]',
    border: 'border-[#f97316]/35',
    summary:
      'Drop anonymous captions on painfully relatable workplace disasters. Everyone votes—and nobody can vote for their own joke.',
  },
  {
    id: 'chaos-wheel',
    tag: 'PARTY BLITZ',
    title: 'Chaos Wheel',
    points: '+30 per challenge',
    accent: 'text-[#c084fc]',
    border: 'border-[#c084fc]/35',
    summary:
      'Server-selected party prompts: describe your job in emojis, invent a meeting excuse, or explain a bug with zero tech jargon.',
  },
];

const TEAM_BADGES = [
  { name: 'Ctrl Freaks', color: '#8b5cf6' },
  { name: 'Bug Slayers', color: '#a3e635' },
  { name: 'Chaos Crew', color: '#f97316' },
  { name: 'Debuggers', color: '#38bdf8' },
  { name: 'No Clue Club', color: '#c084fc' },
  { name: 'Meme Machines', color: '#fb923c' },
];

export function LandingPage() {
  return (
    <div className="clownops-backdrop flex min-h-screen flex-col">
      <Navbar />

      <main className="flex-1">
        {/* HERO */}
        <section className="border-b border-white/10">
          <div className="mx-auto grid max-w-6xl gap-10 px-4 py-14 sm:px-6 md:py-20 lg:grid-cols-12 lg:items-center">
            <div className="lg:col-span-6">
              <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-[#8b5cf6]/45 bg-[#8b5cf6]/15 px-3.5 py-1.5 text-xs font-semibold text-[#ddd6fe]">
                <Radio className="h-3.5 w-3.5 animate-pulse text-[#a3e635]" />
                <span>Less work. More chaos. Zero chill.</span>
              </div>

              <h1 className="font-display text-4xl leading-[1.06] font-bold tracking-tight text-white sm:text-5xl lg:text-6xl">
                Your Office. Your Team.{' '}
                <span className="text-[#a3e635]">Total Chaos.</span>
              </h1>

              <p className="mt-5 max-w-xl text-base leading-relaxed text-slate-300 sm:text-lg">
                Forget boring team-building. Bring your people together for a chaotic multiplayer
                workplace showdown.
              </p>

              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <Link
                  to="/host"
                  className="arcade-btn inline-flex items-center justify-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-6 py-3.5 text-sm font-extrabold tracking-wide text-white"
                >
                  HOST A GAME
                  <ArrowRight className="h-4 w-4 text-[#a3e635]" />
                </Link>
                <Link
                  to="/join"
                  className="arcade-btn inline-flex items-center justify-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#a3e635] px-6 py-3.5 text-sm font-extrabold tracking-wide text-[#0b0d17]"
                >
                  JOIN A GAME
                  <Users className="h-4 w-4" />
                </Link>
              </div>

              <div className="mt-8 flex flex-wrap items-center gap-2">
                <span className="text-xs font-semibold tracking-wider text-slate-400 uppercase">
                  Auto-locked squads:
                </span>
                {TEAM_BADGES.map((team) => (
                  <span
                    key={team.name}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-[#131728] px-2.5 py-1 text-xs font-semibold text-slate-200"
                  >
                    <span
                      className="h-2 w-2 rounded-full"
                      style={{ backgroundColor: team.color }}
                    />
                    {team.name}
                  </span>
                ))}
              </div>
            </div>

            <div className="lg:col-span-6">
              <HeroIllustration />
            </div>
          </div>
        </section>

        {/* HOW IT WORKS */}
        <section id="how-to-play" className="mx-auto max-w-6xl px-4 py-14 sm:px-6 md:py-20">
          <div className="mb-10 max-w-2xl">
            <span className="font-mono text-xs font-bold tracking-widest text-[#f97316] uppercase">
              How It Works
            </span>
            <h2 className="font-display mt-1 text-3xl font-bold text-white sm:text-4xl">
              From room code to workplace mayhem in 60 seconds
            </h2>
          </div>

          <div className="grid gap-5 md:grid-cols-3">
            {[
              {
                step: '01',
                title: 'Host Launches a Room',
                desc: 'Create an event and put the 6-digit room code on the projector. No accounts or downloads required.',
                border: 'border-[#8b5cf6]/35',
                accent: 'text-[#8b5cf6]',
              },
              {
                step: '02',
                title: 'Phones Join & Squads Lock',
                desc: 'Participants enter the 6-digit code from their phones. When the host starts, balanced squads are assigned once—zero reshuffles.',
                border: 'border-[#f97316]/35',
                accent: 'text-[#f97316]',
              },
              {
                step: '03',
                title: 'Play 4 Modes & Crown MVPs',
                desc: 'Backend-synced timers, private clues, live voting, and automatic squad + individual leaderboards.',
                border: 'border-[#a3e635]/35',
                accent: 'text-[#a3e635]',
              },
            ].map((item) => (
              <div
                key={item.step}
                className={`arcade-card rounded-3xl border-2 ${item.border} bg-[#131728] p-6`}
              >
                <div className={`font-mono text-3xl font-extrabold ${item.accent}`}>
                  {item.step}
                </div>
                <h3 className="font-display mt-3 text-xl font-bold text-white">{item.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-300">{item.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* FOUR GAME MODES */}
        <section id="game-modes" className="border-y border-white/10 bg-[#101424]">
          <div className="mx-auto max-w-6xl px-4 py-14 sm:px-6 md:py-20">
            <div className="mb-10 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <span className="font-mono text-xs font-bold tracking-widest text-[#a3e635] uppercase">
                  Four Game Modes
                </span>
                <h2 className="font-display mt-1 text-3xl font-bold text-white sm:text-4xl">
                  Built for big rooms and fast laughs
                </h2>
              </div>
              <p className="max-w-md text-sm text-slate-400">
                Each mode runs through the server-authoritative WebSocket engine with real-time
                scoring and tie-aware rankings.
              </p>
            </div>

            <div className="grid gap-5 md:grid-cols-2">
              {GAME_MODES.map((mode) => (
                <article
                  key={mode.id}
                  className={`arcade-card rounded-3xl border-2 ${mode.border} bg-[#14192b] p-6`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`rounded-lg border border-white/10 bg-[#0b0d17] px-2.5 py-1 font-mono text-[11px] font-bold ${mode.accent}`}
                    >
                      {mode.tag}
                    </span>
                    <span className="font-mono text-xs font-semibold text-slate-300">
                      {mode.points}
                    </span>
                  </div>
                  <h3 className="font-display mt-4 text-2xl font-bold text-white">{mode.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-slate-300">{mode.summary}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* PRODUCT FEATURES */}
        <section className="mx-auto max-w-6xl px-4 py-14 sm:px-6 md:py-20">
          <div className="mb-10 text-center">
            <span className="font-mono text-xs font-bold tracking-widest text-[#8b5cf6] uppercase">
              Why CLOWNOPS Works Live
            </span>
            <h2 className="font-display mt-1 text-3xl font-bold text-white sm:text-4xl">
              Engineered for 100+ person events
            </h2>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[
              {
                icon: Lock,
                title: 'Balanced One-Time Teams',
                desc: 'Random round-robin allocation guarantees team sizes differ by at most 1—locked permanently once started.',
                color: 'text-[#a3e635]',
              },
              {
                icon: Smartphone,
                title: 'Mobile-First Controllers',
                desc: 'Every player views private clues, submits answers, and casts votes smoothly from any phone browser.',
                color: 'text-[#f97316]',
              },
              {
                icon: Monitor,
                title: 'Projector-Ready Host View',
                desc: 'Toggle high-contrast projector mode for room codes, timers, submissions, and live podiums.',
                color: 'text-[#8b5cf6]',
              },
              {
                icon: ShieldCheck,
                title: 'Session Token Reconnect',
                desc: 'Refresh your phone or lose Wi-Fi mid-round—your session token restores your squad and role instantly.',
                color: 'text-[#a3e635]',
              },
              {
                icon: Clock,
                title: 'Server-Controlled Clocks',
                desc: 'Backend validates timers, prevents duplicate votes, and keeps secret Chaos Agent roles hidden until reveal.',
                color: 'text-[#f97316]',
              },
              {
                icon: Trophy,
                title: 'Squad & Individual Scoring',
                desc: 'Track team dominance alongside individual MVPs across every round with tie-safe leaderboard rankings.',
                color: 'text-[#8b5cf6]',
              },
            ].map((feat) => (
              <div
                key={feat.title}
                className="rounded-2xl border border-white/10 bg-[#131728] p-5"
              >
                <feat.icon className={`h-5 w-5 ${feat.color}`} />
                <h3 className="font-display mt-3 text-lg font-bold text-white">{feat.title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-slate-400">{feat.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* FINAL CTA */}
        <section className="border-t border-white/10 bg-[#111526]">
          <div className="mx-auto max-w-4xl px-4 py-14 text-center sm:px-6 md:py-16">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#a3e635]/40 bg-[#a3e635]/10 px-3 py-1 font-mono text-xs font-bold text-[#a3e635]">
              <Sparkles className="h-3.5 w-3.5" />
              READY TO PLAY
            </div>
            <h2 className="font-display mt-4 text-3xl font-bold text-white sm:text-4xl">
              Cancel the icebreakers. Start a CLOWNOPS room.
            </h2>
            <p className="mx-auto mt-3 max-w-xl text-sm text-slate-300 sm:text-base">
              Fire up a room on your projector or punch in a 6-digit code from your phone.
            </p>
            <div className="mt-7 flex flex-col justify-center gap-3 sm:flex-row">
              <Link
                to="/host"
                className="arcade-btn inline-flex items-center justify-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-7 py-3.5 text-sm font-extrabold text-white"
              >
                HOST A GAME
              </Link>
              <Link
                to="/join"
                className="arcade-btn inline-flex items-center justify-center gap-2 rounded-xl border-2 border-[#0b0d17] bg-[#f97316] px-7 py-3.5 text-sm font-extrabold text-[#0b0d17]"
              >
                JOIN A GAME
              </Link>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t border-white/10 bg-[#090b13]">
        <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-4 py-7 text-center sm:flex-row sm:px-6 sm:text-left">
          <div className="flex items-center gap-3">
            <BrandMark size="sm" />
            <div>
              <div className="font-display text-base font-bold text-white">CLOWNOPS</div>
              <div className="text-xs text-slate-400">Less work. More chaos. Zero chill.</div>
            </div>
          </div>
          <div className="flex items-center gap-5 text-xs text-slate-400">
            <Link to="/host" className="hover:text-white">
              Host Event
            </Link>
            <Link to="/join" className="hover:text-white">
              Join Game
            </Link>
            <span className="font-mono text-slate-500">React + FastAPI + MySQL</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
