export function BrandMark({ size = 'md' }) {
  const dims = size === 'sm' ? 'h-9 w-9' : 'h-11 w-11';
  return (
    <div
      className={`${dims} relative flex shrink-0 items-center justify-center rounded-xl border-2 border-[#0b0d17] bg-[#8b5cf6] shadow-[0_3px_0_0_#000]`}
      aria-hidden="true"
    >
      <svg viewBox="0 0 40 40" className="h-7 w-7" fill="none">
        <circle cx="8.5" cy="14" r="4.5" fill="#f97316" stroke="#0b0d17" strokeWidth="2.2" />
        <circle cx="31.5" cy="14" r="4.5" fill="#a3e635" stroke="#0b0d17" strokeWidth="2.2" />
        <circle cx="20" cy="20" r="11.5" fill="#fff7ed" stroke="#0b0d17" strokeWidth="2.4" />
        <path
          d="M14 16.5L16.5 18.5L14 20.5"
          stroke="#0b0d17"
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M26 16.5L23.5 18.5L26 20.5"
          stroke="#0b0d17"
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx="20" cy="21" r="3.1" fill="#f97316" stroke="#0b0d17" strokeWidth="2" />
        <path
          d="M14.5 25.5C16.2 27.6 23.8 27.6 25.5 25.5"
          stroke="#0b0d17"
          strokeWidth="2.2"
          strokeLinecap="round"
        />
      </svg>
    </div>
  );
}
