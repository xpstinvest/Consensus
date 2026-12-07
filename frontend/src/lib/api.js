export const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

/** Authorization header for the current token (empty when using cookie auth). */
export const authHeaders = (token) => (token ? { Authorization: `Bearer ${token}` } : {});

/**
 * Turn an axios error into a readable string.
 * FastAPI validation errors return `detail` as an array of objects, which
 * must never be passed straight to a toast (React cannot render objects).
 */
export const getErrorMessage = (error, fallback = 'Une erreur est survenue') => {
  const detail = error?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d) => d?.msg || String(d)).join(' · ');
  }
  return fallback;
};

/** Map a suggestions horizon (1_mois … 10_ans) to a consensus timeframe. */
export const horizonToTimeframe = (horizon) => {
  if (['1_mois', '3_mois'].includes(horizon)) return 'court_terme';
  if (['5_ans', '10_ans'].includes(horizon)) return 'long_terme';
  return 'moyen_terme';
};

/** Map a regulated asset type to a consensus asset type. */
export const assetTypeToConsensus = (type) => {
  const t = (type || '').toLowerCase();
  if (t === 'etf') return 'etf';
  if (t === 'crypto') return 'crypto';
  if (t === 'obligation' || t === 'bond') return 'obligation';
  return 'action';
};
