import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { request } from '../../api';

export default function PostReview({ user }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [purchased, setPurchased] = useState(false);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([request('/djangoapp/dealer/' + id), request('/djangoapp/get_cars')])
      .then(([dealer, cars]) => {
        if (active) setData({ dealer: dealer.dealer, cars: cars.CarModels });
      }).catch(failure => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [id]);

  async function submit(event) {
    event.preventDefault();
    setSaving(true);
    setError('');
    const values = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await request('/djangoapp/add_review', { ...values, dealership: Number(id), purchase: purchased });
      navigate('/dealer/' + id);
    } catch (failure) {
      setError(failure.message);
      setSaving(false);
    }
  }

  if (user === null) return <p>Checking your session…</p>;
  if (!user) return <p><Link to="/login">Sign in</Link> to post a review.</p>;
  return <section className="form-card">
    <Link to={'/dealer/' + id}>← Dealer details</Link>
    <h1>Post a review</h1>
    {data && <p>{data.dealer.full_name}</p>}
    {error && <p role="alert">{error}</p>}
    {data && <form onSubmit={submit}>
      <label>Reviewer<input value={user} readOnly /></label>
      <label>Your review<textarea name="review" required maxLength={4000} rows={5} /></label>
      <label className="check"><input type="checkbox" checked={purchased} onChange={event => setPurchased(event.target.checked)} />I purchased a vehicle</label>
      {purchased && <>
        <label>Car<select name="car_id" required><option value="">Select a vehicle</option>
          {data.cars.map(car => <option key={car.id} value={car.id}>{car.year} {car.make__name} {car.name}</option>)}
        </select></label>
        <label>Purchase date<input name="purchase_date" type="date" required /></label>
      </>}
      <button disabled={saving}>{saving ? 'Submitting…' : 'Submit review'}</button>
    </form>}
  </section>;
}
