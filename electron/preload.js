import { contextBridge, ipcRenderer } from 'electron';

contextBridge.exposeInMainWorld('vulnlab', {
  scanLabs: () => ipcRenderer.invoke('labs:scan'),
  createLab: (payload) => ipcRenderer.invoke('labs:create', payload),
  dockerStatus: () => ipcRenderer.invoke('docker:status'),
  dockerUp: (payload) => ipcRenderer.invoke('docker:up', payload),
  dockerDown: (payload) => ipcRenderer.invoke('docker:down', payload),
  dockerReset: (payload) => ipcRenderer.invoke('docker:reset', payload),
  dockerRemove: (payload) => ipcRenderer.invoke('docker:remove', payload),
  dockerLogs: (payload) => ipcRenderer.invoke('docker:logs', payload),
  runningLabs: () => ipcRenderer.invoke('running:list'),
  getSettings: () => ipcRenderer.invoke('settings:get'),
  updateSettings: (payload) => ipcRenderer.invoke('settings:update', payload),
  testSshConnection: (payload) => ipcRenderer.invoke('ssh:test', payload),
  getHistory: () => ipcRenderer.invoke('history:get'),
  recordFlag: (payload) => ipcRenderer.invoke('history:flag', payload),
  hostAddresses: () => ipcRenderer.invoke('host:addresses'),
  openExternal: (url) => ipcRenderer.invoke('shell:open', url)
});
