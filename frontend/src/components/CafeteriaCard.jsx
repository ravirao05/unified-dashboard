import DashboardCard from './DashboardCard.jsx';

export default function CafeteriaCard({ data }) {
  return (
    <DashboardCard title="Cafeteria" subtitle="Today menu">
      <p className="menuLine"><strong>Lunch:</strong> {data?.today_lunch ?? '—'}</p>
      <p className="menuLine"><strong>Dinner:</strong> {data?.today_dinner ?? '—'}</p>
      <small>{data?.days_available ?? '—'} days of menu data</small>
    </DashboardCard>
  );
}
