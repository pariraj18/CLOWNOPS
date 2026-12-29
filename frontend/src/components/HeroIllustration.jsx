export function HeroIllustration() {
  return (
    <div className="relative mx-auto w-full max-w-lg select-none">
      <div className="arcade-card rounded-3xl border-2 border-[#8b5cf6]/40 bg-[#14182a] p-5 sm:p-6">
        <div className="flex items-center justify-between border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded-full bg-[#f97316]" />
            <span className="h-3 w-3 rounded-full bg-[#a3e635]" />
            <span className="h-3 w-3 rounded-full bg-[#8b5cf6]" />
          </div>
          <span className="rounded-md bg-[#0b0d17] px-2.5 py-1 font-mono text-xs font-bold text-[#a3e635]">
            ROOM 482913 · LIVE
          </span>
        </div>

        {/* Workplace chaos schematic illustration */}
        <svg
          viewBox="0 0 420 230"
          className="mt-4 w-full"
          fill="none"
          role="img"
          aria-label="Illustration of CLOWNOPS live office party dashboard"
        >
          {/* Projector frame */}
          <rect x="12" y="8" width="248" height="148" rx="14" fill="#0b0d17" stroke="#8b5cf6" strokeWidth="2.5" />
          <text x="28" y="34" fill="#a3e635" fontSize="11" fontFamily="monospace" fontWeight="700">
            SAVE THE LAUNCH · 00:34
          </text>
          {/* Bar chart / chaos meter */}
          <rect x="28" y="54" width="136" height="14" rx="7" fill="#1e243b" />
          <rect x="28" y="54" width="108" height="14" rx="7" fill="#8b5cf6" />
          <rect x="28" y="78" width="136" height="14" rx="7" fill="#1e243b" />
          <rect x="28" y="78" width="84" height="14" rx="7" fill="#f97316" />
          <rect x="28" y="102" width="136" height="14" rx="7" fill="#1e243b" />
          <rect x="28" y="102" width="122" height="14" rx="7" fill="#a3e635" />

          {/* Alert stamp */}
          <rect x="178" y="54" width="66" height="62" rx="10" fill="#191e33" stroke="#f97316" strokeWidth="2" />
          <path d="M211 68L225 94H197L211 68Z" fill="#f97316" />
          <rect x="209.5" y="77" width="3" height="8" rx="1.5" fill="#0b0d17" />
          <circle cx="211" cy="89" r="1.8" fill="#0b0d17" />
          <text x="187" y="108" fill="#f8fafc" fontSize="8" fontFamily="monospace" fontWeight="700">
            PROD FIRE
          </text>

          {/* Squad pills */}
          <rect x="28" y="128" width="76" height="18" rx="6" fill="#8b5cf6" fillOpacity="0.22" stroke="#8b5cf6" />
          <text x="37" y="140" fill="#ddd6fe" fontSize="9" fontFamily="sans-serif" fontWeight="700">
            Ctrl Freaks
          </text>
          <rect x="112" y="128" width="76" height="18" rx="6" fill="#a3e635" fillOpacity="0.2" stroke="#a3e635" />
          <text x="122" y="140" fill="#d9f99d" fontSize="9" fontFamily="sans-serif" fontWeight="700">
            Bug Slayers
          </text>

          {/* Mobile phone controller */}
          <rect x="282" y="24" width="122" height="196" rx="20" fill="#131726" stroke="#a3e635" strokeWidth="2.5" />
          <rect x="326" y="34" width="34" height="4" rx="2" fill="#334155" />
          <rect x="296" y="52" width="94" height="44" rx="10" fill="#0b0d17" stroke="#8b5cf6" strokeWidth="1.5" />
          <text x="306" y="70" fill="#c4b5fd" fontSize="8.5" fontFamily="monospace" fontWeight="700">
            PRIVATE CLUE
          </text>
          <text x="306" y="85" fill="#f8fafc" fontSize="8.5" fontFamily="sans-serif">
            Pod #3 stale .env
          </text>

          <rect x="296" y="108" width="94" height="28" rx="8" fill="#8b5cf6" />
          <text x="316" y="125" fill="#ffffff" fontSize="9.5" fontFamily="sans-serif" fontWeight="700">
            SUBMIT FIX
          </text>
          <rect x="296" y="144" width="94" height="26" rx="8" fill="#1e243b" />
          <text x="316" y="160" fill="#cbd5e1" fontSize="9" fontFamily="sans-serif">
            Sync JWT_SECRET
          </text>
          <rect x="296" y="178" width="94" height="26" rx="8" fill="#f97316" fillOpacity="0.2" stroke="#f97316" />
          <text x="314" y="194" fill="#fdba74" fontSize="9" fontFamily="monospace" fontWeight="700">
            +130 PTS
          </text>

          {/* Bottom live ticker bar */}
          <rect x="12" y="170" width="248" height="46" rx="12" fill="#191e33" stroke="#334155" strokeWidth="1.5" />
          <circle cx="32" cy="193" r="6" fill="#a3e635" />
          <text x="46" y="189" fill="#f8fafc" fontSize="10.5" fontFamily="sans-serif" fontWeight="700">
            100+ Phone Players Connected
          </text>
          <text x="46" y="204" fill="#94a3b8" fontSize="9" fontFamily="monospace">
            Balanced squads locked · Zero chill
          </text>
        </svg>
      </div>
    </div>
  );
}
