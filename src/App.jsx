import { useCallback, useEffect, useMemo, useState } from 'react';
import Sidebar from './components/Sidebar.jsx';
import LogsPanel from './components/LogsPanel.jsx';
import Dashboard from './pages/Dashboard.jsx';
import Labs from './pages/Labs.jsx';
import Builder from './pages/Builder.jsx';
import Running from './pages/Running.jsx';
import Settings from './pages/Settings.jsx';
import Documentation from './pages/Documentation.jsx';
import { api } from './utils/api.js';

export default function App() {
  const [page, setPage] = useState('dashboard');
  const [labs, setLabs] = useState([]);
  const [invalidLabs, setInvalidLabs] = useState([]);
  const [runningLabs, setRunningLabs] = useState([]);
  const [docker, setDocker] = useState({ installed: false, running: false });
  const [settings, setSettings] = useState({});
  const [history, setHistory] = useState([]);
  const [logs, setLogs] = useState('');
  const [logTitle, setLogTitle] = useState('Logs');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const refresh = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [scan, running, dockerStatus, userSettings, userHistory] = await Promise.all([
        api.scanLabs(),
        api.runningLabs(),
        api.dockerStatus(),
        api.getSettings(),
        api.getHistory()
      ]);
      setLabs(scan.labs);
      setInvalidLabs(scan.invalid);
      setRunningLabs(running);
      setDocker(dockerStatus);
      setSettings(userSettings);
      setHistory(userHistory);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const runningIds = useMemo(() => new Set(runningLabs.map((lab) => lab.labId)), [runningLabs]);

  async function launchLab(lab, options) {
    try {
      const record = await api.dockerUp({ labId: lab.id, ...options });
      if (settings.autoOpenBrowser) {
        await api.openExternal(record.urlWindows);
      }
      await refresh();
      setPage('running');
      return record;
    } catch (err) {
      setLogTitle('Error Docker/SSH');
      setLogs(err.message);
      throw err;
    }
  }

  async function stopLab(labId) {
    try {
      await api.dockerDown({ labId });
      await refresh();
    } catch (err) {
      setLogTitle('Error Docker/SSH');
      setLogs(err.message);
      throw err;
    }
  }

  async function resetLab(runningLab) {
    try {
      await api.dockerReset({
        labId: runningLab.labId,
        difficulty: runningLab.difficulty,
        mode: runningLab.mode,
        networkMode: runningLab.networkMode,
        bindIp: runningLab.bindIp,
        port: runningLab.port,
        autoPort: false
      });
      await refresh();
    } catch (err) {
      setLogTitle('Error Docker/SSH');
      setLogs(err.message);
      throw err;
    }
  }

  async function removeLab(labId) {
    await api.dockerRemove({ labId });
    await refresh();
  }

  async function showLogs(labId, name) {
    const output = await api.dockerLogs({ labId, tail: 300 });
    setLogTitle(`Logs: ${name}`);
    setLogs(output || 'Sin logs disponibles.');
  }

  const pageProps = {
    labs,
    invalidLabs,
    runningLabs,
    runningIds,
    docker,
    settings,
    history,
    refresh,
    launchLab,
    stopLab,
    resetLab,
    removeLab,
    showLogs,
    setPage,
    setSettings
  };

  return (
    <div className="app-shell">
      <Sidebar page={page} onNavigate={setPage} />
      <main className="main">
        <header className="topbar">
          <div>
            <h1>Laboratorio de Vulnerabilidades</h1>
            <p>Laboratorios vulnerables locales, educativos y aislados en Docker.</p>
          </div>
          <div className={`docker-pill ${docker.running ? 'ok' : 'bad'}`}>
            Docker {docker.running ? `activo ${docker.dockerVersion || ''}` : 'no disponible'}
          </div>
        </header>

        {error && <div className="alert danger">{error}</div>}
        {loading && <div className="alert">Cargando estado local...</div>}

        {page === 'dashboard' && <Dashboard {...pageProps} />}
        {page === 'labs' && <Labs {...pageProps} />}
        {page === 'builder' && <Builder {...pageProps} />}
        {page === 'running' && <Running {...pageProps} />}
        {page === 'settings' && <Settings {...pageProps} />}
        {page === 'docs' && <Documentation />}
      </main>
      <LogsPanel title={logTitle} logs={logs} onClose={() => setLogs('')} />
    </div>
  );
}
