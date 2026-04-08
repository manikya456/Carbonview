import { useMemo, useState } from 'react';

const toNumber = (value) => Number.parseFloat(value || 0) || 0;
const formatCo2 = (value) => `${toNumber(value).toFixed(2)} CO2e`;

function getDominantScope(totals) {
  const scopes = [
    ['Scope 1', toNumber(totals.total_scope1)],
    ['Scope 2', toNumber(totals.total_scope2)],
    ['Scope 3', toNumber(totals.total_scope3)],
  ];

  return scopes.sort((a, b) => b[1] - a[1])[0];
}

function buildPrediction(records, totals) {
  const monthlyTotals = new Map();

  records.forEach((record) => {
    const month = record.date?.slice(0, 7) || 'unknown';
    monthlyTotals.set(month, (monthlyTotals.get(month) || 0) + toNumber(record.emission));
  });

  const monthCount = monthlyTotals.size || 1;
  const recordTotal = Array.from(monthlyTotals.values()).reduce((sum, value) => sum + value, 0);
  const monthlyAverage = recordTotal ? recordTotal / monthCount : toNumber(totals.total_emissions);
  const weeklyAverage = monthlyAverage / 4.345;
  const yearlyAverage = monthlyAverage * 12;
  const [dominantScope, dominantValue] = getDominantScope(totals);

  return {
    week: weeklyAverage,
    month: monthlyAverage,
    year: yearlyAverage,
    dominantScope,
    dominantValue,
    monthCount,
  };
}

export default function PredictionChat({ records, totals }) {
  const prediction = useMemo(() => buildPrediction(records, totals), [records, totals]);
  const [messages, setMessages] = useState([
    {
      role: 'bot',
      text: 'Ask for a week, month, or year prediction based on the current emission records.',
    },
  ]);

  const sendPrompt = (period) => {
    const labels = {
      week: 'Predict this week',
      month: 'Predict this month',
      year: 'Predict this year',
    };

    const response = {
      week: `Estimated weekly emissions are ${formatCo2(prediction.week)}. ${prediction.dominantScope} is the main contributor right now.`,
      month: `Estimated monthly emissions are ${formatCo2(prediction.month)} based on ${prediction.monthCount} month(s) of records.`,
      year: `Estimated yearly emissions are ${formatCo2(prediction.year)} if the current monthly pattern continues.`,
    };

    setMessages((current) => [
      ...current,
      { role: 'user', text: labels[period] },
      { role: 'bot', text: response[period] },
    ]);
  };

  return (
    <aside className="prediction-chat" aria-label="Prediction chat">
      <div className="chat-header">
        <span>Prediction chat</span>
        <strong>Dummy assistant</strong>
      </div>

      <div className="chat-body">
        {messages.map((message, index) => (
          <div key={`${message.role}-${index}`} className={`chat-message ${message.role}`}>
            {message.text}
          </div>
        ))}
      </div>

      <div className="prediction-summary">
        <span>Largest area</span>
        <strong>{prediction.dominantScope}</strong>
        <small>{formatCo2(prediction.dominantValue)}</small>
      </div>

      <div className="chat-actions">
        <button type="button" onClick={() => sendPrompt('week')}>Week</button>
        <button type="button" onClick={() => sendPrompt('month')}>Month</button>
        <button type="button" onClick={() => sendPrompt('year')}>Year</button>
      </div>
    </aside>
  );
}
