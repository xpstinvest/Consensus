import { useState, useEffect, useCallback } from 'react';
import { Button } from './ui/button';
import axios from 'axios';
import { XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { X, Loader2, TrendingUp, TrendingDown, Calendar } from 'lucide-react';

import { API, getErrorMessage } from '../lib/api';

const StockChartPopup = ({ symbol, onClose }) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [chartData, setChartData] = useState(null);
  const [period, setPeriod] = useState('1mo');

  const periods = [
    { value: '1d', label: '1J' },
    { value: '5d', label: '5J' },
    { value: '1mo', label: '1M' },
    { value: '3mo', label: '3M' },
    { value: '6mo', label: '6M' },
    { value: '1y', label: '1A' },
    { value: '2y', label: '2A' },
    { value: '5y', label: '5A' },
  ];

  const fetchChartData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`${API}/stocks/${encodeURIComponent(symbol)}/chart?period=${period}`);
      setChartData(response.data);
    } catch (err) {
      setError(getErrorMessage(err, 'Erreur lors du chargement des données'));
    } finally {
      setLoading(false);
    }
  }, [symbol, period]);

  useEffect(() => {
    fetchChartData();
  }, [fetchChartData]);

  // Close with Escape and lock background scroll while open
  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      window.removeEventListener('keydown', onKey);
      document.body.style.overflow = prevOverflow;
    };
  }, [onClose]);

  const isIntraday = period === '1d' || period === '5d';

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    if (Number.isNaN(date.getTime())) return dateStr;
    if (period === '1d') {
      return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
    }
    if (isIntraday) {
      return date.toLocaleDateString('fr-FR', { weekday: 'short', day: '2-digit' });
    }
    if (period === '2y' || period === '5y') {
      return date.toLocaleDateString('fr-FR', { month: 'short', year: '2-digit' });
    }
    return date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' });
  };

  const formatTooltipDate = (dateStr) => {
    const date = new Date(dateStr);
    if (Number.isNaN(date.getTime())) return dateStr;
    return date.toLocaleString('fr-FR', isIntraday
      ? { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }
      : { day: '2-digit', month: 'short', year: 'numeric' });
  };

  const decimals = (value) => (Math.abs(value) < 1 ? 4 : 2);

  const formatPrice = (value) => {
    if (value == null || Number.isNaN(value)) return '-';
    const currency = chartData?.currency || 'USD';
    try {
      return new Intl.NumberFormat('fr-FR', {
        style: 'currency',
        currency,
        minimumFractionDigits: decimals(value),
        maximumFractionDigits: decimals(value),
      }).format(value);
    } catch {
      return `${value.toFixed(decimals(value))} ${currency}`;
    }
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-popover/95 backdrop-blur border border-border rounded-xl p-3 shadow-xl">
          <p className="text-body-sm font-medium mb-2">{formatTooltipDate(label)}</p>
          <div className="space-y-1">
            <p className="text-body-sm text-muted-foreground">
              Ouverture: <span className="text-foreground font-medium">{formatPrice(data.open)}</span>
            </p>
            <p className="text-body-sm text-muted-foreground">
              Haut: <span className="text-green-500 font-medium">{formatPrice(data.high)}</span>
            </p>
            <p className="text-body-sm text-muted-foreground">
              Bas: <span className="text-red-500 font-medium">{formatPrice(data.low)}</span>
            </p>
            <p className="text-body-sm text-muted-foreground">
              Clôture: <span className="text-foreground font-medium">{formatPrice(data.close)}</span>
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  const isPositive = (chartData?.change_percent ?? 0) >= 0;
  const lineColor = isPositive ? '#10b981' : '#ef4444';

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-end sm:items-center justify-center z-[60] p-0 sm:p-4 animate-fadeIn" onClick={onClose} role="dialog" aria-modal="true">
      <div 
        className="card-base w-full max-w-3xl max-h-[92vh] overflow-y-auto rounded-b-none sm:rounded-2xl shadow-2xl"
        onClick={(e) => e.stopPropagation()}
        data-testid="stock-chart-popup"
      >
        {/* Header */}
        <div className="flex items-start sm:items-center justify-between gap-3 p-4 sm:p-5 border-b border-border">
          <div className="flex items-center gap-4 min-w-0">
            <div>
              <h2 className="text-h3 sm:text-h2 flex items-center gap-2 flex-wrap">
                {chartData?.symbol || symbol}
                {chartData && (
                  <span className={`text-body-sm font-semibold px-2 py-0.5 rounded-full ${isPositive ? 'text-green-500 bg-emerald-500/10' : 'text-red-500 bg-red-500/10'}`}>
                    {isPositive ? '+' : ''}{(chartData.change_percent ?? 0).toFixed(2)}%
                  </span>
                )}
              </h2>
              {chartData?.name && (
                <p className="text-body-sm text-muted-foreground truncate">{chartData.name}</p>
              )}
            </div>
          </div>
          
          <div className="flex items-center gap-2 sm:gap-4 shrink-0">
            {chartData && (
              <div className="text-right">
                <div className="text-h3 sm:text-h1 tabular-nums">
                  {formatPrice(chartData.current_price)}
                </div>
                <div className={`text-body-sm flex items-center gap-1 justify-end ${isPositive ? 'text-green-500' : 'text-red-500'}`}>
                  {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                  {isPositive ? '+' : ''}{formatPrice(chartData.change ?? 0)}
                </div>
              </div>
            )}
            <Button variant="ghost" size="icon" onClick={onClose} className="icon-btn" aria-label="Fermer">
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        {/* Period Selector */}
        <div className="flex items-center gap-1.5 px-4 sm:px-5 py-3 border-b border-border overflow-x-auto no-scrollbar">
          <Calendar className="w-4 h-4 text-muted-foreground flex-shrink-0" />
          {periods.map((p) => (
            <button
              key={p.value}
              onClick={() => setPeriod(p.value)}
              className={`flex-shrink-0 !px-3 !py-1.5 ${period === p.value ? 'pill-active' : 'pill-default'}`}
            >
              {p.label}
            </button>
          ))}
        </div>

        {/* Chart */}
        <div className="p-4">
          {loading ? (
            <div className="flex items-center justify-center h-[320px] sm:h-[400px]">
              <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </div>
          ) : error ? (
            <div className="flex items-center justify-center h-[320px] sm:h-[400px] text-center">
              <div>
                <p className="text-destructive mb-2">{error}</p>
                <Button variant="outline" size="sm" onClick={fetchChartData}>
                  Réessayer
                </Button>
              </div>
            </div>
          ) : chartData?.data?.length > 0 ? (
            <div className="h-[320px] sm:h-[400px]">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData.data}>
                  <defs>
                    <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                      <stop 
                        offset="5%" 
                        stopColor={lineColor} 
                        stopOpacity={0.3}
                      />
                      <stop 
                        offset="95%" 
                        stopColor={lineColor} 
                        stopOpacity={0}
                      />
                    </linearGradient>
                  </defs>
                  <CartesianGrid 
                    strokeDasharray="3 3" 
                    stroke="hsl(var(--border))" 
                    vertical={false}
                  />
                  <XAxis 
                    dataKey="date" 
                    tickFormatter={formatDate}
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis 
                    domain={['auto', 'auto']}
                    tickFormatter={(value) => (Math.abs(value) < 10 ? value.toFixed(Math.abs(value) < 1 ? 4 : 2) : value.toFixed(0))}
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                    width={60}
                  />
                  <Tooltip content={<CustomTooltip />} cursor={{ stroke: 'hsl(var(--muted-foreground))', strokeDasharray: '4 4' }} />
                  <Area
                    type="monotone"
                    dataKey="close"
                    stroke={lineColor}
                    strokeWidth={2}
                    fill="url(#colorPrice)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex items-center justify-center h-[320px] sm:h-[400px] text-muted-foreground">
              Aucune donnée disponible
            </div>
          )}
        </div>

        {/* Footer */}
        {chartData && (
          <div className="flex items-center justify-between px-4 sm:px-5 py-3 border-t border-border text-caption text-muted-foreground font-normal">
            <span>Données Yahoo Finance</span>
            <span>Période: {periods.find(p => p.value === period)?.label}</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default StockChartPopup;
