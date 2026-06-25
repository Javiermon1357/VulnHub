import { app, BrowserWindow, ipcMain, shell } from 'electron';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  createLabFromWizard,
  dockerDown,
  dockerLogs,
  dockerReset,
  dockerStatus,
  dockerUp,
  getHistory,
  getHostAddresses,
  getRunningLabs,
  getSettings,
  recordFlag,
  removeLab,
  scanLabs,
  testSshConnection,
  updateSettings
} from './dockerController.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const isDev = process.env.VITE_DEV_SERVER_URL || !app.isPackaged;

function createWindow() {
  const win = new BrowserWindow({
    width: 1360,
    height: 860,
    minWidth: 1120,
    minHeight: 720,
    backgroundColor: '#0f172a',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  if (isDev) {
    win.loadURL(process.env.VITE_DEV_SERVER_URL || 'http://127.0.0.1:5173');
  } else {
    win.loadFile(path.join(__dirname, '..', 'dist', 'index.html'));
  }
}

app.whenReady().then(() => {
  ipcMain.handle('labs:scan', scanLabs);
  ipcMain.handle('labs:create', (_event, payload) => createLabFromWizard(payload));
  ipcMain.handle('docker:status', dockerStatus);
  ipcMain.handle('docker:up', (_event, payload) => dockerUp(payload));
  ipcMain.handle('docker:down', (_event, payload) => dockerDown(payload));
  ipcMain.handle('docker:reset', (_event, payload) => dockerReset(payload));
  ipcMain.handle('docker:remove', (_event, payload) => removeLab(payload));
  ipcMain.handle('docker:logs', (_event, payload) => dockerLogs(payload));
  ipcMain.handle('running:list', getRunningLabs);
  ipcMain.handle('settings:get', getSettings);
  ipcMain.handle('settings:update', (_event, payload) => updateSettings(payload));
  ipcMain.handle('ssh:test', (_event, payload) => testSshConnection(payload));
  ipcMain.handle('history:get', getHistory);
  ipcMain.handle('history:flag', (_event, payload) => recordFlag(payload));
  ipcMain.handle('host:addresses', getHostAddresses);
  ipcMain.handle('shell:open', (_event, url) => shell.openExternal(url));

  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
