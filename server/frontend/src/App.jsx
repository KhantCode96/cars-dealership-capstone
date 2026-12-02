import { useEffect, useState } from 'react';
import { Link, Route, Routes } from 'react-router-dom';
import Dealer from './components/Dealers/Dealer';
import Dealers from './components/Dealers/Dealers';
import Login from './components/Login/Login';
import PostReview from './components/Dealers/PostReview';
import Register from './components/Register/Register';
import { request } from './api';
import './App.css';

function Home() {
  return <section className="hero">
    <img src="/static/car_dealership.jpg" alt="Vehicles displayed at a car dealership" />
    <div><h1>Find your local dealership</h1>
      <p>Browse branches across the United States and learn what customers say about their visits.</p>
      <Link className="button" to="/dealers">Browse dealerships</Link>
    </div>
  </section>;
}

export default function App() {
  const [user, setUser] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    request('/djangoapp/session').then(result => setUser(result.userName)).catch(failure => {
      setUser('');
      setError(failure.message);
    });
  }, []);

  async function signOut() {
    try {
      await request('/djangoapp/logout', {});
      setUser('');
    } catch (failure) {
      setError(failure.message);
    }
  }

  return <>
    <header className="nav">
      <Link className="brand" to="/">Cars Dealership</Link>
      <nav aria-label="Main navigation"><Link to="/dealers">Dealerships</Link><a href="/about/">About Us</a><a href="/contact/">Contact Us</a></nav>
      <div className="account">{user ? <><span>{user}</span><button onClick={signOut}>Sign out</button></> : user === '' && <><Link to="/login">Sign in</Link><Link className="button" to="/register">Register</Link></>}</div>
    </header>
    <main>
      {error && <p role="alert">{error}</p>}
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/dealers/:state?" element={<Dealers user={user} />} />
        <Route path="/dealer/:id" element={<Dealer user={user} />} />
        <Route path="/dealer/:id/review" element={<PostReview user={user} />} />
        <Route path="/login" element={<Login onUser={setUser} />} />
        <Route path="/register" element={<Register onUser={setUser} />} />
      </Routes>
    </main>
  </>;
}
