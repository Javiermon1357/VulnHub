import { useEffect, useState } from 'react';
import { api } from '../utils/api.js';

export default function SettingsPanel({ settings, setSettings }) {
  const [form, setForm] = useState(settings);
  const [addresses, setAddresses] = useState([]);
  const [saved, setSaved] = useState(false);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState(null);
  const [sshPassword, setSshPassword] = useState('');

  useEffect(() => setForm(settings), [settings]);
  useEffect(() => {
    api.hostAddresses().then(setAddresses).catch(() => setAddresses([]));
  }, []);

  async function save() {
    const next = await api.updateSettings({ ...form, sshPassword: '' });
    setSettings(next);
    setForm(next);
    setSaved(true);
    setTimeout(() => setSaved(false), 1600);
  }

  async function testConnection() {
    setTesting(true);
    setTestResult(null);
    try {
      const result = await api.testSshConnection({ ...form, sshPassword });
      setTestResult(result);
    } catch (error) {
      setTestResult({ ok: false, error: error.message });
    } finally {
      setTesting(false);
    }
  }

  return (
    <section className="panel">
      <h2>Ajustes</h2>
      {saved && <div className="alert ok">Ajustes guardados.</div>}
      {testResult && (
        <div className={`alert ${testResult.ok ? 'ok' : 'danger'}`}>
          <strong>{testResult.ok ? 'Conexión SSH correcta' : 'Fallo en conexión SSH'}</strong>
          <pre>{testResult.output || testResult.error}</pre>
        </div>
      )}
      <div className="form-grid">
        <label>
          Modo Docker
          <select value={form.dockerMode || 'local'} onChange={(event) => setForm({ ...form, dockerMode: event.target.value })}>
            <option value="local">Docker local</option>
            <option value="ssh">Docker remoto SSH</option>
          </select>
        </label>
        <label>
          Modo de red por defecto
          <select value={form.defaultNetworkMode || 'localhost'} onChange={(event) => setForm({ ...form, defaultNetworkMode: event.target.value })}>
            <option value="localhost">Solo localhost</option>
            <option value="vm">VM local / Arch</option>
            <option value="custom">Personalizado</option>
          </select>
        </label>
        <label>
          IP Windows accesible desde Arch
          <input value={form.archHostIp || ''} onChange={(event) => setForm({ ...form, archHostIp: event.target.value })} placeholder="192.168.56.1" />
        </label>
        <label>
          Bind IP por defecto
          <input value={form.defaultBindIp || '127.0.0.1'} onChange={(event) => setForm({ ...form, defaultBindIp: event.target.value })} />
        </label>
        <label>
          <span>Autoabrir navegador</span>
          <input type="checkbox" checked={Boolean(form.autoOpenBrowser)} onChange={(event) => setForm({ ...form, autoOpenBrowser: event.target.checked })} />
        </label>
      </div>
      {(form.dockerMode || 'local') === 'ssh' && (
        <>
          <h3>Docker remoto por SSH</h3>
          <div className="alert warning">
            La app usa OpenSSH local de Windows. No se usa Docker TCP ni docker.sock remoto. La contraseña no se guarda; usa clave privada o ssh-agent.
          </div>
          <div className="form-grid">
            <label>
              Host SSH
              <input value={form.sshHost || ''} onChange={(event) => setForm({ ...form, sshHost: event.target.value })} placeholder="192.168.56.50" />
            </label>
            <label>
              Puerto SSH
              <input type="number" value={form.sshPort || 22} onChange={(event) => setForm({ ...form, sshPort: Number(event.target.value) })} />
            </label>
            <label>
              Usuario SSH
              <input value={form.sshUser || ''} onChange={(event) => setForm({ ...form, sshUser: event.target.value })} placeholder="lion" />
            </label>
            <label>
              Contraseña SSH opcional
              <input type="password" value={sshPassword} onChange={(event) => setSshPassword(event.target.value)} placeholder="No se guarda ni se recomienda" />
            </label>
            <label>
              Ruta clave privada SSH
              <input value={form.sshPrivateKeyPath || ''} onChange={(event) => setForm({ ...form, sshPrivateKeyPath: event.target.value })} placeholder="C:\\Users\\usuario\\.ssh\\id_ed25519" />
            </label>
            <label>
              Ruta remota del proyecto
              <input value={form.remoteProjectPath || ''} onChange={(event) => setForm({ ...form, remoteProjectPath: event.target.value })} placeholder="/home/lion/vulnlab-generator/laboratorio-de-vulnerabilidades" />
            </label>
          </div>
          <div className="card-actions">
            <button className="ghost" disabled={testing} onClick={testConnection}>
              {testing ? 'Probando SSH...' : 'Probar conexión'}
            </button>
          </div>
        </>
      )}
      <h3>Interfaces detectadas</h3>
      <div className="selected-list">
        {addresses.map((address) => (
          <button className="ghost" key={`${address.name}-${address.address}`} onClick={() => setForm({ ...form, archHostIp: address.address })}>
            {address.name}: {address.address}
          </button>
        ))}
      </div>
      <button onClick={save}>Guardar ajustes</button>
    </section>
  );
}
