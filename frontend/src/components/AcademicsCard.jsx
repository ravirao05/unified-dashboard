import DashboardCard from './DashboardCard.jsx';

export default function AcademicsCard({ data }) {
  return (
    <DashboardCard title="Academics" subtitle="Handbook and policies">
      <p className="metric">{data?.policy_sections ?? '—'}</p>
      <p>Indexed policy sections</p>
      <small>{data?.documents_indexed ?? '—'} document indexed</small>
    </DashboardCard>
  );
}
