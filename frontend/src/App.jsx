import { useEffect, useState } from 'react';
import AuthPage from './pages/AuthPage.jsx';
import Dashboard from './pages/Dashboard.jsx';
import { clearAuthToken, getAuthToken, getCurrentUser } from './services/api.js';

export default function App() {
  const [user, setUser] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);

  useEffect(() => {
    async function restoreSession() {
      const token = getAuthToken();
      if (!token) {
        setCheckingAuth(false);
        return;
      }

      try {
        const currentUser = await getCurrentUser();
        setUser(currentUser);
      } catch {
        clearAuthToken();
      } finally {
        setCheckingAuth(false);
      }
    }

    restoreSession();
  }, []);

  function handleLogout() {
    clearAuthToken();
    setUser(null);
  }

  if (checkingAuth) {
    return (
      <main className="pageShell">
        <section className="hero">
          <p className="eyebrow">Unified Campus Intelligence</p>
          <h1>Checking session...</h1>
        </section>
      </main>
    );
  }

  if (!user) {
    return <AuthPage onAuthSuccess={setUser} />;
  }

  return <Dashboard user={user} onLogout={handleLogout} />;
}
