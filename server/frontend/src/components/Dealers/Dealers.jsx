import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { request } from '../../api';

export default function Dealers({ user }) {
  const { state } = useParams();
  const navigate = useNavigate();
  const [dealers, setDealers] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    request('/djangoapp/get_dealers').then(result => {
      if (active) setDealers(result.dealers);
    }).catch(failure => {
      if (active) setError(failure.message);
    });
    return () => { active = false; };
  }, []);
  const states = [...new Set((dealers || []).map(dealer => dealer.state))].sort();
  const visible = (dealers || []).filter(dealer => !state || dealer.state === state);

  return <section>
    <div className="page-heading">
      <div><h1>Find a dealership</h1><p>Browse branches and read reviews from other customers.</p></div>
      <label>Filter by state
        <select value={state || ''} onChange={event => navigate(event.target.value ? '/dealers/' + encodeURIComponent(event.target.value) : '/dealers')}>
          <option value="">All states</option>
          {states.map(name => <option key={name}>{name}</option>)}
        </select>
      </label>
    </div>
    {error && <p role="alert">{error}</p>}
    {!dealers && !error && <p>Loading dealerships…</p>}
    {dealers && <div className="table-wrap"><table>
      <thead><tr><th>Dealership</th><th>City</th><th>State</th><th>Address</th>{user && <th>Review Dealer</th>}</tr></thead>
      <tbody>{visible.map(dealer => <tr key={dealer.id}>
        <td><Link to={'/dealer/' + dealer.id}>{dealer.full_name}</Link></td>
        <td>{dealer.city}</td><td>{dealer.state}</td><td>{dealer.address}, {dealer.zip}</td>
        {user && <td><Link to={'/dealer/' + dealer.id + '/review'}>Review Dealer</Link></td>}
      </tr>)}</tbody>
    </table>{visible.length === 0 && <p>No dealerships found.</p>}</div>}
  </section>;
}
