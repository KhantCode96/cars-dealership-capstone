import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { request } from '../../api';

export default function Dealer({ user }) {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    Promise.all([request('/djangoapp/dealer/' + id), request('/djangoapp/review/dealer/' + id)])
      .then(([dealer, reviews]) => {
        if (active) setData({ dealer: dealer.dealer, reviews: reviews.reviews });
      }).catch(failure => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [id]);
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p>Loading dealership…</p>;
  return <section>
    <Link to="/dealers">← All dealerships</Link>
    <div className="page-heading"><div><h1>{data.dealer.full_name}</h1>
      <p>{data.dealer.address}, {data.dealer.city}, {data.dealer.state} {data.dealer.zip}</p></div>
      {user && <Link className="button" to={'/dealer/' + id + '/review'}>Review Dealer</Link>}
    </div>
    <h2>Customer reviews</h2>
    {data.reviews.length === 0 && <p>No reviews yet.</p>}
    <div className="reviews">
      {data.reviews.map((review, index) => <article className="review" key={index}>
        <span className={'sentiment ' + review.sentiment}>{review.sentiment}</span>
        <h3>{review.name}</h3><p>{review.review}</p>
        {review.purchase && <p className="muted">{review.car_year} {review.car_make} {review.car_model} · {review.purchase_date}</p>}
      </article>)}
    </div>
  </section>;
}
