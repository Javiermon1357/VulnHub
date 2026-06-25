import { useState } from 'react';

export default function LabLauncher({ labs, settings, onLaunch, onCancel }) {
  const [difficulty, setDifficulty] = useState('easy');
  const [mode, setMode] = useState('learning');
  const [networkMode, setNetworkMode] = useState(settings.defaultNetworkMode || 'localhost');
  const [bindIp, setBindIp] = useState(settings.archHostIp || '');
  const [autoPort, setAutoPort] = useState(true);
  const [port, setPort] = useState(labs[0]?.defaultPort || 8081);
  const [hintsEnabled, setHintsEnabled] = useState(true);
  const [solutionsEnabled, setSolutionsEnabled] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function submit() {
    setBusy(true);
    setError('');
    try {
      for (const lab of labs) {
        await onLaunch(lab, { difficulty, mode, networkMode, bindIp, autoPort, port, hintsEnabled, solutionsEnabled });
      }
      onCancel?.();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel launcher">
      <div className="panel-head">
        <div>
          <h2>Generar laboratorio</h2>
          <p>{labs.length} laboratorio(s) seleccionado(s)</p>
        </div>
        {onCancel && <button className="ghost" onClick={onCancel}>Cerrar</button>}
      </div>
      {error && <div className="alert danger">{error}</div>}
      <div className="form-grid">
        <label>
          Dificultad
          <select value={difficulty} onChange={(event) => setDifficulty(event.target.value)}>
            <option value="easy">Fácil</option>
            <option value="medium">Medio</option>
            <option value="hard">Difícil</option>
          </select>
        </label>
        <label>
          Modo
          <select value={mode} onChange={(event) => setMode(event.target.value)}>
            <option value="learning">Aprendizaje</option>
            <option value="exam">Examen</option>
            <option value="compare">Comparación segura</option>
          </select>
        </label>
        <label>
          Red
          <select value={networkMode} onChange={(event) => setNetworkMode(event.target.value)}>
            <option value="localhost">Solo Windows localhost</option>
            <option value="vm">Acceso desde VM local/Arch</option>
            <option value="custom">Red privada personalizada</option>
          </select>
        </label>
        <label>
          IP Windows para Arch
          <input value={bindIp} onChange={(event) => setBindIp(event.target.value)} placeholder="192.168.56.1" />
        </label>
      </div>
      {settings.dockerMode === 'ssh' && (
        <div className="alert warning">
          Modo Docker remoto SSH activo. Los contenedores se levantarán en {settings.sshHost || 'el host SSH'}; URL Arch será localhost y URL Windows usará el host SSH.
        </div>
      )}
      {networkMode !== 'localhost' && (
        <div className="alert warning">
          Estás exponiendo el puerto fuera de 127.0.0.1. Úsalo solo en redes privadas de laboratorio y revisa el firewall de Windows.
        </div>
      )}
      <div className="checks">
        <label><input type="checkbox" checked={autoPort} onChange={(event) => setAutoPort(event.target.checked)} /> Elegir puertos automáticamente</label>
        {!autoPort && <label>Puerto manual <input type="number" value={port} onChange={(event) => setPort(event.target.value)} /></label>}
        <label><input type="checkbox" checked={hintsEnabled} disabled={mode === 'exam'} onChange={(event) => setHintsEnabled(event.target.checked)} /> Pistas</label>
        <label><input type="checkbox" checked={solutionsEnabled} disabled={mode === 'exam'} onChange={(event) => setSolutionsEnabled(event.target.checked)} /> Soluciones</label>
      </div>
      <div className="selected-list">
        {labs.map((lab) => <span key={lab.id}>{lab.name}</span>)}
      </div>
      <button disabled={busy || labs.length === 0} onClick={submit}>
        {busy ? 'Levantando contenedores...' : 'Generar laboratorio'}
      </button>
    </section>
  );
}
