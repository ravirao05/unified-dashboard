import { useState } from 'react';
import { loginUser, registerUser } from '../services/api.js';

export default function AuthPage({ onAuthSuccess }) {
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({ name: '', email: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const isRegister = mode === 'register';

  function updateField(event) {
    setForm((prev) => ({ ...prev, [event.target.name]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      const user = isRegister
        ? await registerUser(form)
        : await loginUser({ email: form.email, password: form.password });
      onAuthSuccess(user);
    } catch (err) {
      setError(err.message || 'Authentication failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="authShell">
      <section className="authHero">
        <p className="eyebrow">Unified Campus Intelligence</p>
        <h1>Secure student access to campus data</h1>
        <p>
          Sign in to ask the AI assistant about library books, cafeteria menu, events,
          and academic policies from one protected dashboard.
        </p>
      </section>

      <section className="authCard">
        <div className="authTabs">
          <button className={mode === 'login' ? 'active' : ''} onClick={() => setMode('login')}>
            Login
          </button>
          <button className={mode === 'register' ? 'active' : ''} onClick={() => setMode('register')}>
            Register
          </button>
        </div>

        <h2>{isRegister ? 'Create student account' : 'Welcome back'}</h2>
        <p className="authHint">
          {isRegister
            ? 'Use any valid email and a password of at least 6 characters for local testing.'
            : 'Login with the account you created from the Register tab.'}
        </p>

        <form onSubmit={handleSubmit} className="authForm">
          {isRegister && (
            <label>
              Full Name
              <input
                name="name"
                value={form.name}
                onChange={updateField}
                placeholder="Ravi Yadav"
                minLength={2}
                required
              />
            </label>
          )}

          <label>
            Email
            <input
              name="email"
              type="email"
              value={form.email}
              onChange={updateField}
              placeholder="student@campus.edu"
              required
            />
          </label>

          <label>
            Password
            <input
              name="password"
              type="password"
              value={form.password}
              onChange={updateField}
              placeholder="Minimum 6 characters"
              minLength={isRegister ? 6 : 1}
              required
            />
          </label>

          {error && <p className="errorText">{error}</p>}

          <button type="submit" disabled={loading}>
            {loading ? 'Please wait...' : isRegister ? 'Create account' : 'Login'}
          </button>
        </form>
      </section>
    </main>
  );
}
