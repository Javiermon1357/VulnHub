export default function LogsPanel({ title, logs, onClose }) {
  if (!logs) return null;
  return (
    <aside className="logs-panel">
      <div className="panel-head">
        <h2>{title}</h2>
        <button className="ghost" onClick={onClose}>Cerrar</button>
      </div>
      <pre>{logs}</pre>
    </aside>
  );
}
