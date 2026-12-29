import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, X, Zap, Users } from 'lucide-react';
import { BrandMark } from './BrandMark';

export function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();
  const isHome = location.pathname === '/';

  const sectionLink = (hash) => (isHome ? hash : `/${hash}`);

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[#0b0d17]/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-3 focus:outline-none">
          <BrandMark />
          <div>
            <div className="font-display flex items-center gap-2 text-xl font-bold tracking-wide text-white">
              CLOWNOPS
              <span className="rounded-md bg-[#a3e635] px-1.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[#0b0d17]">
                100+
              </span>
            </div>
            <p className="hidden text-xs text-slate-400 sm:block">
              Less work. More chaos. Zero chill.
            </p>
          </div>
        </Link>

        <nav className="hidden items-center gap-7 md:flex">
          <a
            href={sectionLink('#how-to-play')}
            className="text-sm font-medium text-slate-300 transition-colors hover:text-white"
          >
            How to Play
          </a>
          <a
            href={sectionLink('#game-modes')}
            className="text-sm font-medium text-slate-300 transition-colors hover:text-white"
          >
            Game Modes
          </a>
          <Link
            to="/host"
            className="text-sm font-medium text-slate-300 transition-colors hover:text-white"
          >
            Host Event
          </Link>
          <Link
            to="/join"
            className="text-sm font-medium text-slate-300 transition-colors hover:text-white"
          >
            Join Game
          </Link>
        </nav>

        <div className="hidden items-center gap-2.5 md:flex">
          <Link
            to="/join"
            className="arcade-btn inline-flex items-center gap-1.5 rounded-xl border-2 border-white/20 bg-[#15192b] px-4 py-2 text-sm font-semibold text-white hover:border-[#a3e635]"
          >
            <Users className="h-4 w-4 text-[#a3e635]" />
            Join Game
          </Link>
          <Link
            to="/host"
            className="arcade-btn inline-flex items-center gap-1.5 rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-4 py-2 text-sm font-bold text-white"
          >
            <Zap className="h-4 w-4 text-[#a3e635]" />
            Host Event
          </Link>
        </div>

        <button
          type="button"
          onClick={() => setMenuOpen((prev) => !prev)}
          className="inline-flex h-10 w-10 items-center justify-center rounded-xl border border-white/15 bg-[#15192b] text-slate-200 md:hidden"
          aria-label="Toggle navigation menu"
        >
          {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {menuOpen && (
        <div className="border-t border-white/10 bg-[#111424] px-4 py-4 md:hidden">
          <div className="flex flex-col gap-2">
            <a
              href={sectionLink('#how-to-play')}
              onClick={() => setMenuOpen(false)}
              className="rounded-lg px-3 py-2 text-sm font-medium text-slate-200 hover:bg-white/5"
            >
              How to Play
            </a>
            <a
              href={sectionLink('#game-modes')}
              onClick={() => setMenuOpen(false)}
              className="rounded-lg px-3 py-2 text-sm font-medium text-slate-200 hover:bg-white/5"
            >
              Game Modes
            </a>
            <div className="mt-2 grid grid-cols-2 gap-2.5">
              <Link
                to="/join"
                onClick={() => setMenuOpen(false)}
                className="arcade-btn rounded-xl border-2 border-white/20 bg-[#15192b] px-3 py-2.5 text-center text-sm font-semibold text-white"
              >
                Join Game
              </Link>
              <Link
                to="/host"
                onClick={() => setMenuOpen(false)}
                className="arcade-btn rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] px-3 py-2.5 text-center text-sm font-bold text-white"
              >
                Host Event
              </Link>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
