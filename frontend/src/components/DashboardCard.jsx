export default function DashboardCard({ title, subtitle, children }) {
  return (
    <section className="card">
      <div className="cardHeader">
        <h3>{title}</h3>
        {subtitle && <span>{subtitle}</span>}
      </div>
      <div className="cardBody">{children}</div>
    </section>
  );
}
