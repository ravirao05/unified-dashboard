import DashboardCard from './DashboardCard.jsx';

export default function LibraryCard({ data }) {
  return (
    <DashboardCard title="Library" subtitle="Books and availability">
      <p className="metric">{data?.total_available_copies ?? '—'}</p>
      <p>Available copies across sample catalog</p>
      <small>{data?.available_titles ?? '—'} available titles</small>
    </DashboardCard>
  );
}
