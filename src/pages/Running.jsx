import RunningLabs from '../components/RunningLabs.jsx';

export default function Running({ runningLabs, showLogs, stopLab, resetLab, removeLab }) {
  return (
    <section className="panel">
      <div className="panel-head">
        <div>
          <h2>Laboratorios activos</h2>
          <p>Controla contenedores, URLs, logs y reset desde la interfaz.</p>
        </div>
      </div>
      <RunningLabs runningLabs={runningLabs} onLogs={showLogs} onStop={stopLab} onReset={resetLab} onRemove={removeLab} />
    </section>
  );
}
