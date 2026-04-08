export default function StatusBadge({ status }) {
  const isNeutral = status === 'Carbon Neutral';

  return (
    <span className={`status-badge ${isNeutral ? 'neutral' : 'not-neutral'}`}>
      {status}
    </span>
  );
}
