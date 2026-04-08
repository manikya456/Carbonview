import { useCallback, useEffect, useMemo, useState } from 'react';
import { api } from './api';
import ChartPanel from './components/ChartPanel';
import MetricCard from './components/MetricCard';
import PredictionChat from './components/PredictionChat';
import StatusBadge from './components/StatusBadge';

const toNumber = (value) => Number.parseFloat(value || 0) || 0;

const formatCo2 = (value) => `${toNumber(value).toFixed(2)} CO2e`;

const aggregateSummaries = (summaries) => summaries.reduce(
  (totals, summary) => ({
    total_scope1: totals.total_scope1 + toNumber(summary.total_scope1),
    total_scope2: totals.total_scope2 + toNumber(summary.total_scope2),
    total_scope3: totals.total_scope3 + toNumber(summary.total_scope3),
    total_emissions: totals.total_emissions + toNumber(summary.total_emissions),
    total_offsets: totals.total_offsets + toNumber(summary.total_offsets),
    net_emissions: totals.net_emissions + toNumber(summary.net_emissions),
  }),
  {
    total_scope1: 0,
    total_scope2: 0,
    total_scope3: 0,
    total_emissions: 0,
    total_offsets: 0,
    net_emissions: 0,
  },
);

const monthLabel = (dateValue) => {
  const date = new Date(`${dateValue}T00:00:00`);
  return date.toLocaleDateString('en-IE', { month: 'short', year: 'numeric' });
};

function App() {
  const [summaries, setSummaries] = useState([]);
  const [locations, setLocations] = useState([]);
  const [fuelRecords, setFuelRecords] = useState([]);
  const [electricityRecords, setElectricityRecords] = useState([]);
  const [transportRecords, setTransportRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchDashboard = useCallback(async () => {
    setError('');

    try {
      const [summaryResponse, locationResponse, fuelResponse, electricityResponse, transportResponse] = await Promise.all([
        api.get('/summary/'),
        api.get('/locations/'),
        api.get('/fuel/'),
        api.get('/electricity/'),
        api.get('/transport/'),
      ]);

      setSummaries(summaryResponse.data);
      setLocations(locationResponse.data);
      setFuelRecords(fuelResponse.data);
      setElectricityRecords(electricityResponse.data);
      setTransportRecords(transportResponse.data);
    } catch (requestError) {
      setError('Unable to reach the Django API.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  const totals = useMemo(() => aggregateSummaries(summaries), [summaries]);
  const status = totals.net_emissions <= 0 ? 'Carbon Neutral' : 'Not Neutral';
  const hasActivityRecords = fuelRecords.length || electricityRecords.length || transportRecords.length;
  const activityRecords = useMemo(
    () => [...fuelRecords, ...electricityRecords, ...transportRecords],
    [electricityRecords, fuelRecords, transportRecords],
  );

  const pieData = useMemo(() => {
    const values = [totals.total_scope1, totals.total_scope2, totals.total_scope3];
    const hasEmissions = values.some((value) => value > 0);

    return {
      labels: hasEmissions ? ['Scope 1', 'Scope 2', 'Scope 3'] : ['No emissions'],
      datasets: [
        {
          data: hasEmissions ? values : [1],
          backgroundColor: hasEmissions ? ['#0f766e', '#14b8a6', '#5eead4'] : ['#cbd5e1'],
          borderWidth: 0,
        },
      ],
    };
  }, [totals]);

  const lineData = useMemo(() => {
    const monthlyTotals = new Map();
    const appendRecord = (record) => {
      const monthKey = record.date?.slice(0, 7) || 'No date';
      monthlyTotals.set(monthKey, (monthlyTotals.get(monthKey) || 0) + toNumber(record.emission));
    };

    fuelRecords.forEach(appendRecord);
    electricityRecords.forEach(appendRecord);
    transportRecords.forEach(appendRecord);

    const months = Array.from(monthlyTotals.keys()).sort();

    return {
      labels: months.length ? months.map((month) => monthLabel(`${month}-01`)) : ['No data'],
      datasets: [
        {
          label: 'Monthly emissions',
          data: months.length ? months.map((month) => monthlyTotals.get(month)) : [0],
          borderColor: '#0f766e',
          backgroundColor: 'rgba(20, 184, 166, 0.16)',
          tension: 0.35,
          fill: true,
        },
      ],
    };
  }, [electricityRecords, fuelRecords, transportRecords]);

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Ireland factors</p>
          <h1>Carbon Footprint Dashboard</h1>
        </div>
        <StatusBadge status={status} />
      </header>

      {error ? <div className="alert">{error}</div> : null}
      {loading ? <div className="alert">Loading dashboard...</div> : null}
      {!loading && !error && !locations.length ? (
        <div className="alert">No locations found in the Django API.</div>
      ) : null}
      {!loading && !error && locations.length && !hasActivityRecords ? (
        <div className="alert">No activity records found for prediction or charts.</div>
      ) : null}

      <section className="dashboard-layout">
        <div className="dashboard-main">
          <section className="metrics-grid" aria-label="Emission totals">
            <MetricCard label="Total emissions" value={formatCo2(totals.total_emissions)} helper="Scope 1 + 2 + 3" />
            <MetricCard label="Scope 1" value={formatCo2(totals.total_scope1)} helper="Fuel usage" />
            <MetricCard label="Scope 2" value={formatCo2(totals.total_scope2)} helper="Electricity" />
            <MetricCard label="Scope 3" value={formatCo2(totals.total_scope3)} helper="Transport" />
            <MetricCard label="Net emissions" value={formatCo2(totals.net_emissions)} helper="After offsets" />
          </section>

          <section className="charts-grid">
            <ChartPanel title="Scope distribution" type="pie" data={pieData} />
            <ChartPanel
              title="Monthly trend"
              type="line"
              data={lineData}
              options={{
                scales: {
                  y: {
                    beginAtZero: true,
                    ticks: {
                      precision: 0,
                    },
                  },
                },
              }}
            />
          </section>
        </div>

        <PredictionChat records={activityRecords} totals={totals} />
      </section>
    </main>
  );
}

export default App;
