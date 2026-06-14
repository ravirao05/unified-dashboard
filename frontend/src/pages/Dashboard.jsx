import { useEffect, useState } from 'react';
import ChatBox from '../components/ChatBox.jsx';
import LibraryCard from '../components/LibraryCard.jsx';
import CafeteriaCard from '../components/CafeteriaCard.jsx';
import EventsCard from '../components/EventsCard.jsx';
import AcademicsCard from '../components/AcademicsCard.jsx';
import { clearAuthToken, getDashboardSummary } from '../services/api.js';

export default function Dashboard({ user, onLogout }) {
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadSummary() {
      try {
        const result = await getDashboardSummary();
        setSummary(result);
      } catch (error) {
        if (error.message?.toLowerCase().includes('token')) {
          clearAuthToken();
          onLogout();
        }
        setSummary({});
      } finally {
        setLoading(false);
      }
    }
    loadSummary();
  }, [onLogout]);

  return (
    <main className="pageShell">
      <header className="hero dashboardHero">
        <div>
          <p className="eyebrow">Unified Campus Intelligence</p>
          <h1>One dashboard for scattered campus data</h1>
          <p>
            Ask natural-language questions across library, cafeteria, events, and academic policies.
            The backend authenticates students and routes each query to independent MCP-style source servers.
          </p>
        </div>

        <div className="userBadge">
          <span>Signed in as</span>
          <strong>{user?.name}</strong>
          <small>{user?.email}</small>
          <button onClick={onLogout}>Logout</button>
        </div>
      </header>

      <section className="gridCards">
        {loading ? (
          <p>Loading dashboard summary...</p>
        ) : (
          <>
            <LibraryCard data={summary.library} />
            <CafeteriaCard data={summary.cafeteria} />
            <EventsCard data={summary.events} />
            <AcademicsCard data={summary.academics} />
          </>
        )}
      </section>

      <ChatBox />
    </main>
  );
}
