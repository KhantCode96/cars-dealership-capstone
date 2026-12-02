import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { request } from '../../api';

const fields = [
  ['userName', 'Username', 'text', 'username'],
  ['firstName', 'First Name', 'text', 'given-name'],
  ['lastName', 'Last Name', 'text', 'family-name'],
  ['email', 'Email', 'email', 'email'],
  ['password', 'Password', 'password', 'new-password'],
];

export default function Register({ onUser }) {
  const [error, setError] = useState('');
  const navigate = useNavigate();

  async function submit(event) {
    event.preventDefault();
    setError('');
    const data = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await request('/djangoapp/session');
      const result = await request('/djangoapp/register', data);
      onUser(result.userName);
      navigate('/dealers');
    } catch (failure) {
      setError(failure.message);
    }
  }

  return <section className="form-card">
    <h1>Create an account</h1>
    {error && <p role="alert">{error}</p>}
    <form onSubmit={submit}>
      {fields.map(([name, label, type, autocomplete]) => <label key={name}>{label}
        <input name={name} type={type} autoComplete={autocomplete} required />
      </label>)}
      <button>Register</button>
    </form>
    <p>Already registered? <Link to="/login">Sign in</Link></p>
  </section>;
}
