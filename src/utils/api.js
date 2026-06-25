const bridge = window.vulnlab;

function requireBridge() {
  if (!bridge) {
    throw new Error('La API de Electron no está disponible. Ejecuta la app con Electron, no solo en navegador.');
  }
  return bridge;
}

export const api = {
  scanLabs: () => requireBridge().scanLabs(),
  createLab: (payload) => requireBridge().createLab(payload),
  dockerStatus: () => requireBridge().dockerStatus(),
  dockerUp: (payload) => requireBridge().dockerUp(payload),
  dockerDown: (payload) => requireBridge().dockerDown(payload),
  dockerReset: (payload) => requireBridge().dockerReset(payload),
  dockerRemove: (payload) => requireBridge().dockerRemove(payload),
  dockerLogs: (payload) => requireBridge().dockerLogs(payload),
  runningLabs: () => requireBridge().runningLabs(),
  getSettings: () => requireBridge().getSettings(),
  updateSettings: (payload) => requireBridge().updateSettings(payload),
  testSshConnection: (payload) => requireBridge().testSshConnection(payload),
  getHistory: () => requireBridge().getHistory(),
  recordFlag: (payload) => requireBridge().recordFlag(payload),
  hostAddresses: () => requireBridge().hostAddresses(),
  openExternal: (url) => requireBridge().openExternal(url)
};
