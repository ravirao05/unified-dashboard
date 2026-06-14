import DashboardCard from './DashboardCard.jsx';

export default function EventsCard({ data }) {
  const next = data?.next_event;
  return (
    <DashboardCard title="Events" subtitle="Workshops and clubs">
      <p className="metric">{data?.total_events ?? '—'}</p>
      <p>Total campus events</p>
      {next && <small>Next: {next.title} on {next.date}</small>}
    </DashboardCard>
  );
}
