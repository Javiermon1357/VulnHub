import { useMemo, useState } from 'react';
import LabCard from '../components/LabCard.jsx';
import LabDetails from '../components/LabDetails.jsx';
import LabLauncher from '../components/LabLauncher.jsx';
import { filterLabs, getUniqueValues } from '../utils/labParser.js';

export default function Labs({ labs, runningIds, settings, launchLab }) {
  const [filters, setFilters] = useState({ query: '', category: '', difficulty: '', owasp: '', language: '', state: '' });
  const [selected, setSelected] = useState([]);
  const [details, setDetails] = useState(null);
  const [launching, setLaunching] = useState(null);

  const categories = useMemo(() => getUniqueValues(labs, (lab) => [lab.category]), [labs]);
  const owasp = useMemo(() => getUniqueValues(labs, (lab) => lab.owasp), [labs]);
  const languages = useMemo(() => getUniqueValues(labs, (lab) => [lab.language]), [labs]);
  const visibleLabs = useMemo(() => filterLabs(labs, filters), [labs, filters]);

  function toggleSelected(id) {
    setSelected((current) => current.includes(id) ? current.filter((item) => item !== id) : [...current, id]);
  }

  return (
    <>
      <section className="panel">
        <div className="panel-head">
          <div>
            <h2>Catálogo de laboratorios</h2>
            <p>{visibleLabs.length} de {labs.length} laboratorios visibles</p>
          </div>
          <button onClick={() => setLaunching(labs.filter((lab) => selected.includes(lab.id)))} disabled={selected.length === 0}>
            Lanzar seleccionados
          </button>
        </div>
        <div className="filter-grid">
          <input placeholder="Buscar vulnerabilidad, tag, OWASP..." value={filters.query} onChange={(event) => setFilters({ ...filters, query: event.target.value })} />
          <select value={filters.category} onChange={(event) => setFilters({ ...filters, category: event.target.value })}><option value="">Categoría</option>{categories.map((item) => <option key={item}>{item}</option>)}</select>
          <select value={filters.difficulty} onChange={(event) => setFilters({ ...filters, difficulty: event.target.value })}><option value="">Dificultad</option><option value="easy">Fácil</option><option value="medium">Medio</option><option value="hard">Difícil</option></select>
          <select value={filters.owasp} onChange={(event) => setFilters({ ...filters, owasp: event.target.value })}><option value="">OWASP</option>{owasp.map((item) => <option key={item}>{item}</option>)}</select>
          <select value={filters.language} onChange={(event) => setFilters({ ...filters, language: event.target.value })}><option value="">Lenguaje</option>{languages.map((item) => <option key={item}>{item}</option>)}</select>
          <select value={filters.state} onChange={(event) => setFilters({ ...filters, state: event.target.value })}><option value="">Estado</option><option value="running">Corriendo</option><option value="stopped">Detenido</option></select>
        </div>
      </section>
      <div className="lab-grid">
        {visibleLabs.map((lab) => (
          <LabCard
            key={lab.id}
            lab={lab}
            running={runningIds.has(lab.id)}
            selected={selected.includes(lab.id)}
            onSelect={toggleSelected}
            onDetails={setDetails}
            onLaunch={(item) => setLaunching([item])}
          />
        ))}
      </div>
      <LabDetails lab={details} onClose={() => setDetails(null)} />
      {launching && <div className="modal-backdrop"><LabLauncher labs={launching} settings={settings} onLaunch={launchLab} onCancel={() => setLaunching(null)} /></div>}
    </>
  );
}
