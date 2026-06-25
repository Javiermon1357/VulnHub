import AddLabWizard from '../components/AddLabWizard.jsx';
import SettingsPanel from '../components/SettingsPanel.jsx';

export default function Settings({ settings, setSettings, refresh }) {
  return (
    <div className="page-grid">
      <SettingsPanel settings={settings} setSettings={setSettings} />
      <AddLabWizard onCreated={refresh} />
    </div>
  );
}
