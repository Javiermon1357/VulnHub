import { difficultyLabel } from '../utils/labParser.js';

export default function LabCard({ lab, running, selected, onSelect, onDetails, onLaunch }) {
  return (
    <article className={`lab-card ${selected ? 'selected' : ''}`}>
      <div className="card-head">
        <span className="badge">{lab.category}</span>
        <span className={`state ${running ? 'running' : 'stopped'}`}>{running ? 'corriendo' : 'detenido'}</span>
      </div>
      <h3>{lab.name}</h3>
      <p>{lab.description}</p>
      <div className="meta-row">
        <span>{lab.language}</span>
        <span>{lab.framework}</span>
        <span>:{lab.defaultPort}</span>
      </div>
      <div className="difficulty-row">
        {lab.difficulty?.map((difficulty) => (
          <span key={difficulty} className={`difficulty ${difficulty}`}>
            {difficultyLabel(difficulty)}
          </span>
        ))}
      </div>
      <div className="tag-row">
        {lab.tags?.slice(0, 5).map((tag) => (
          <span key={tag}>#{tag}</span>
        ))}
      </div>
      <div className="card-actions">
        <button className="ghost" onClick={() => onDetails(lab)}>
          Ver detalles
        </button>
        <button className="ghost" onClick={() => onSelect(lab.id)}>
          {selected ? 'Quitar' : 'Seleccionar'}
        </button>
        <button onClick={() => onLaunch(lab)}>Lanzar</button>
      </div>
    </article>
  );
}
