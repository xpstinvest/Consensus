import { useCallback, useEffect, useRef } from 'react';

/**
 * Returns `startPolling(fn, ms)`: a setInterval whose id is tracked so it is
 * cleared automatically when the component unmounts (avoids leaked timers and
 * state updates on unmounted pages). Starting a new poll clears the previous one.
 */
export default function usePolling() {
  const ref = useRef(null);

  useEffect(() => () => {
    if (ref.current) clearInterval(ref.current);
  }, []);

  return useCallback((fn, ms) => {
    if (ref.current) clearInterval(ref.current);
    ref.current = setInterval(fn, ms);
    return ref.current;
  }, []);
}
