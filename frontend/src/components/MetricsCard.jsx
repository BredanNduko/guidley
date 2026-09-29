export default function MetricsCard({ label, value }) {
  return (
    <div className="card metric-card">
      <p className="metric-label">{label}</p>
      <p className="metric-value">{value}</p>
    </div>
  );
}
