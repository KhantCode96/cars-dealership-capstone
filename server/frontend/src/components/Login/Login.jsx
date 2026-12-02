import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { request } from '../../api';

export default function Login({ onUser }) {
  const [error, setError] = useState('');
  const navigate = useNavigate();

  async function submit(event) {
    event.preventDefault();
    setError('');
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await request('/djangoapp/session');
      const result = await request('/djangoapp/login', data);
      onUser(result.userName);
      navigate('/dealers');
    } catch (failure) {
      setError(failure.message);
    }
  }

  return <section className="form-card">
    <h1>Sign in</h1>
    {error && <p role="alert">{error}</p>}
    <form onSubmit={submit}>
      <label>Username<input name="userName" autoComplete="username" required /></label>
      <label>Password<input name="password" type="password" autoComplete="current-password" required /></label>
      <button>Sign in</button>
    </form>
    <p>New to Cars Dealership? <Link to="/register">Register</Link></p>
  </section>;
}
