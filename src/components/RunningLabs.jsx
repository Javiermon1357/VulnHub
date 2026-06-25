import { useState } from 'react';
import { api } from '../utils/api.js';

export default function RunningLabs({ runningLabs, onLogs, onStop, onReset, onRemove }) {
  const [flags, setFlags] = useState({});
  const [saved, setSaved] = useState('');

  async function submitFlag(lab) {
    const flag = flags[lab.labId]?.trim();
    if (!flag) return;
    await api.recordFlag({ labId: lab.labId, flag, difficulty: lab.difficulty, completed: lab.flags?.includes(flag) });
    setSaved(`Flag registrada para ${lab.name}`);
    setFlags((current) => ({ ...current, [lab.labId]: '' }));
    setTimeout(() => setSaved(''), 1800);
  }

  if (runningLabs.length === 0) {
    return <div className="empty">No hay laboratorios activos.</div>;
  }

  return (
    <div className="running-list">
      {saved && <div className="alert ok">{saved}</div>}
      {runningLabs.map((lab) => (
        <article className="running-card" key={lab.labId}>
          <div className="card-head">
            <div>
              <span className="state running">corriendo</span>
              <h3>{lab.name}</h3>
            </div>
            <span>{lab.projectName}</span>
          </div>
          <div className="details-grid">
            <div><strong>URL Windows</strong><span>{lab.urlWindows}</span></div>
            <div><strong>URL Arch</strong><span>{lab.urlArch || 'No disponible en modo localhost'}</span></div>
            <div><strong>Puerto</strong><span>{lab.port}</span></div>
            <div><strong>Modo</strong><span>{lab.mode}</span></div>
          </div>
          <h4>Servicios internos</h4>
          <ul>{lab.services?.map((service) => <li key={service.name}>{service.name} · {service.type} · {service.port}</li>)}</ul>
          {lab.users?.length > 0 && (
            <>
              <h4>Usuarios de prueba</h4>
              <ul>{lab.users.map((user) => <li key={user.username}>{user.username} / {user.password}</li>)}</ul>
            </>
          )}
          <p><strong>Objetivo:</strong> {lab.objective}</p>
          <div className="arch-help">
            <strong>Cómo conectarte desde Arch</strong>
            <code>{lab.urlArch || `Activa "Acceso desde VM local/Arch" y usa la IP privada de Windows.`}</code>
            <code>ping {lab.bindIp}</code>
            <code>curl -I {lab.urlArch || lab.urlWindows}</code>
          </div>
          <div className="flag-form">
            <input
              value={flags[lab.labId] || ''}
              onChange={(event) => setFlags({ ...flags, [lab.labId]: event.target.value })}
              placeholder="Registrar flag encontrada manualmente"
            />
            <button className="ghost" onClick={() => submitFlag(lab)}>Guardar flag</button>
          </div>
          <div className="card-actions">
            <button onClick={() => api.openExternal(lab.urlWindows)}>Abrir</button>
            <button className="ghost" onClick={() => navigator.clipboard.writeText(lab.urlArch || lab.urlWindows)}>Copiar URL</button>
            <button className="ghost" onClick={() => onLogs(lab.labId, lab.name)}>Ver logs</button>
            <button className="ghost" onClick={() => onReset(lab)}>Resetear</button>
            <button className="danger-btn" onClick={() => onStop(lab.labId)}>Detener</button>
            <button className="danger-btn" onClick={() => onRemove(lab.labId)}>Eliminar</button>
          </div>
        </article>
      ))}
    </div>
  );
}
