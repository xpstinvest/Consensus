import { useState, useEffect } from 'react';
import { Button } from './ui/button';
import axios from 'axios';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Area,
  AreaChart
} from 'recharts';
import {
  X,
  Loader2,
  TrendingUp,
  TrendingDown,
  Calendar
} from 'lucide-react';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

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

  useEffect(() => {
    fetchChartData();
  }, [symbol, period]);

  const fetchChartData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.get(`${API}/stocks/${symbol}/chart?period=${period}`);
      setChartData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Erreur lors du chargement des données');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    if (period === '1d' || period === '5d') {
      return date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' });
    }
    return date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' });
  };

  const formatPrice = (value) => {
    if (chartData?.currency === 'EUR') {
      return `${value.toFixed(2)} €`;
    }
    return `$${value.toFixed(2)}`;
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-card border border-border rounded-md p-3 shadow-lg">
          <p className="text-sm font-medium mb-2">{formatDate(label)}</p>
          <div className="space-y-1 text-sm">
            <p className="text-muted-foreground">
              Ouverture: <span className="text-foreground font-medium">{formatPrice(data.open)}</span>
            </p>
            <p className="text-muted-foreground">
              Haut: <span className="text-green-500 font-medium">{formatPrice(data.high)}</span>
            </p>
            <p className="text-muted-foreground">
              Bas: <span className="text-red-500 font-medium">{formatPrice(data.low)}</span>
            </p>
            <p className="text-muted-foreground">
              Clôture: <span className="text-foreground font-medium">{formatPrice(data.close)}</span>
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  const isPositive = chartData?.change_percent >= 0;

  return (
    <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div 
        className="bg-card border border-border/50 rounded-xl w-full max-w-3xl max-h-[90vh] overflow-hidden"
        onClick={(e) => e.stopPropagation()}
        data-testid="stock-chart-popup"
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-border">
          <div className="flex items-center gap-4">
            <div>
              <h2 className="font-heading font-bold text-xl flex items-center gap-2">
                {chartData?.symbol || symbol}
                {chartData && (
                  <span className={`text-sm font-normal ${isPositive ? 'text-green-500' : 'text-red-500'}`}>
                    {isPositive ? '+' : ''}{chartData.change_percent.toFixed(2)}%
                  </span>
                )}
              </h2>
              {chartData?.name && (
                <p className="text-sm text-muted-foreground">{chartData.name}</p>
              )}
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            {chartData && (
              <div className="text-right">
                <div className="font-heading font-bold text-2xl">
                  {formatPrice(chartData.current_price)}
                </div>
                <div className={`text-sm flex items-center gap-1 justify-end ${isPositive ? 'text-green-500' : 'text-red-500'}`}>
                  {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                  {isPositive ? '+' : ''}{chartData.change.toFixed(2)} ({chartData.currency})
                </div>
              </div>
            )}
            <Button variant="ghost" size="icon" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        {/* Period Selector */}
        <div className="flex items-center gap-2 p-4 border-b border-border overflow-x-auto">
          <Calendar className="w-4 h-4 text-muted-foreground flex-shrink-0" />
          {periods.map((p) => (
            <Button
              key={p.value}
              variant={period === p.value ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setPeriod(p.value)}
              className="flex-shrink-0"
            >
              {p.label}
            </Button>
          ))}
        </div>

        {/* Chart */}
        <div className="p-4">
          {loading ? (
            <div className="flex items-center justify-center h-[400px]">
              <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </div>
          ) : error ? (
            <div className="flex items-center justify-center h-[400px] text-center">
              <div>
                <p className="text-destructive mb-2">{error}</p>
                <Button variant="outline" size="sm" onClick={fetchChartData}>
                  Réessayer
                </Button>
              </div>
            </div>
          ) : chartData?.data?.length > 0 ? (
            <div className="h-[400px]">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData.data}>
                  <defs>
                    <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                      <stop 
                        offset="5%" 
                        stopColor={isPositive ? '#22c55e' : '#ef4444'} 
                        stopOpacity={0.3}
                      />
                      <stop 
                        offset="95%" 
                        stopColor={isPositive ? '#22c55e' : '#ef4444'} 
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
                    tickFormatter={(value) => value.toFixed(0)}
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                    width={60}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Area
                    type="monotone"
                    dataKey="close"
                    stroke={isPositive ? '#22c55e' : '#ef4444'}
                    strokeWidth={2}
                    fill="url(#colorPrice)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex items-center justify-center h-[400px] text-muted-foreground">
              Aucune donnée disponible
            </div>
          )}
        </div>

        {/* Footer */}
        {chartData && (
          <div className="flex items-center justify-between p-4 border-t border-border text-xs text-muted-foreground">
            <span>Données Yahoo Finance</span>
            <span>Période: {periods.find(p => p.value === period)?.label}</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default StockChartPopup;
