import { useMemo, useState } from 'react';
import LabLauncher from '../components/LabLauncher.jsx';

export default function Builder({ labs, settings, launchLab }) {
  const [selected, setSelected] = useState([]);
  const selectedLabs = useMemo(() => labs.filter((lab) => selected.includes(lab.id)), [labs, selected]);

  function toggle(id) {
    setSelected((current) => current.includes(id) ? current.filter((item) => item !== id) : [...current, id]);
  }

  return (
    <div className="builder-layout">
      <section className="panel">
        <h2>Constructor de laboratorio</h2>
        <p>Elige uno o varios labs. Si lanzas varios, cada uno conserva su Docker Compose y puerto propio.</p>
        <div className="select-list">
          {labs.map((lab) => (
            <label key={lab.id} className={selected.includes(lab.id) ? 'chosen' : ''}>
              <input type="checkbox" checked={selected.includes(lab.id)} onChange={() => toggle(lab.id)} />
              <span>{lab.name}</span>
              <small>{lab.category} · {lab.language} · :{lab.defaultPort}</small>
            </label>
          ))}
        </div>
      </section>
      <LabLauncher labs={selectedLabs} settings={settings} onLaunch={launchLab} />
    </div>
  );
}
