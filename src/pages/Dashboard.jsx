export default function Dashboard({ labs, runningLabs, docker, settings, history, invalidLabs, setPage }) {
  const lastUsed = [...history].sort((a, b) => String(b.updatedAt || '').localeCompare(String(a.updatedAt || ''))).slice(0, 5);

  return (
    <div className="page-grid">
      <section className="stats-grid">
        <article className="stat-card"><span>Labs disponibles</span><strong>{labs.length}</strong></article>
        <article className="stat-card"><span>Labs corriendo</span><strong>{runningLabs.length}</strong></article>
        <article className="stat-card"><span>Docker Desktop</span><strong>{docker.running ? 'Activo' : 'Revisar'}</strong></article>
        <article className="stat-card"><span>Labs inválidos</span><strong>{invalidLabs.length}</strong></article>
      </section>
      <section className="panel hero-panel">
        <div>
          <h2>Crear laboratorio controlado</h2>
          <p>Selecciona vulnerabilidades, modo de práctica y red. La app ejecuta Docker Compose por ti.</p>
        </div>
        <button onClick={() => setPage('builder')}>Crear laboratorio</button>
      </section>
      <section className="panel">
        <h2>Estado de Docker</h2>
        <div className="details-grid">
          <div><strong>Modo</strong><span>{settings.dockerMode === 'ssh' ? 'Docker remoto SSH' : 'Docker local'}</span></div>
          <div><strong>Instalado</strong><span>{String(docker.installed)}</span></div>
          <div><strong>Corriendo</strong><span>{String(docker.running)}</span></div>
          <div><strong>Docker</strong><span>{docker.dockerVersion || '-'}</span></div>
          <div><strong>Compose</strong><span>{docker.composeVersion || '-'}</span></div>
        </div>
        {docker.error && <div className="alert danger">{docker.error}</div>}
      </section>
      <section className="panel">
        <h2>Últimos laboratorios usados</h2>
        {lastUsed.length === 0 ? <p className="muted">Aún no hay progreso registrado.</p> : (
          <ul>{lastUsed.map((item) => <li key={item.labId}>{item.labId} · flags: {item.flagsFound?.length || 0}</li>)}</ul>
        )}
      </section>
      {invalidLabs.length > 0 && (
        <section className="panel">
          <h2>Laboratorios no cargados</h2>
          <ul>{invalidLabs.map((item) => <li key={item.folder}>{item.folder}: {item.errors.join(', ')}</li>)}</ul>
        </section>
      )}
    </div>
  );
}
