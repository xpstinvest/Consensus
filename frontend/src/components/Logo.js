/**
 * Brand mark + wordmark. `size` controls the mark (sm | md | lg).
 */
const SIZES = {
  sm: { box: 'w-8 h-8 rounded-lg', svg: 16, text: 'text-[17px]' },
  md: { box: 'w-9 h-9 rounded-xl', svg: 18, text: 'text-lg' },
  lg: { box: 'w-11 h-11 rounded-xl', svg: 22, text: 'text-2xl' },
};

export const LogoMark = ({ size = 'md', className = '' }) => {
  const s = SIZES[size] || SIZES.md;
  return (
    <div className={`logo-mark ${s.box} ${className}`}>
      <svg width={s.svg} height={s.svg} viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M3 17l5-5 4 4 8-9" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M15 7h5v5" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </div>
  );
};

const Logo = ({ size = 'md', showText = true }) => {
  const s = SIZES[size] || SIZES.md;
  return (
    <span className="inline-flex items-center gap-2.5">
      <LogoMark size={size} />
      {showText && (
        <span className={`${s.text} font-semibold tracking-tight`}>
          Consensus<span className="text-gradient">AI</span>
        </span>
      )}
    </span>
  );
};

export default Logo;
