import { execFile } from 'node:child_process';
import fs from 'node:fs/promises';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';
import YAML from 'yaml';

const execFileAsync = promisify(execFile);
const rootDir = path.resolve(process.cwd());
const labsDir = path.join(rootDir, 'labs');
const userDataDir = path.join(rootDir, 'user-data');
const generatedDir = path.join(rootDir, 'generated', 'active-compose-files');
const settingsPath = path.join(userDataDir, 'settings.json');
const runningLabsPath = path.join(userDataDir, 'running-labs.json');
const historyPath = path.join(userDataDir, 'history.json');

const defaultSettings = {
  dockerMode: 'local',
  defaultBindIp: '127.0.0.1',
  archHostIp: '',
  defaultNetworkMode: 'localhost',
  autoOpenBrowser: false,
  safetyWarningsAccepted: false,
  sshHost: '',
  sshPort: 22,
  sshUser: '',
  sshPassword: '',
  sshPrivateKeyPath: '',
  remoteProjectPath: ''
};

const requiredLabFields = [
  'id',
  'name',
  'category',
  'description',
  'difficulty',
  'tags',
  'owasp',
  'language',
  'defaultPort',
  'composeFile',
  'entryUrl',
  'services',
  'learningGoals',
  'safety'
];

async function ensureDataFiles() {
  await fs.mkdir(userDataDir, { recursive: true });
  await fs.mkdir(generatedDir, { recursive: true });
  await ensureJson(settingsPath, defaultSettings);
  await ensureJson(runningLabsPath, []);
  await ensureJson(historyPath, []);
}

async function ensureJson(filePath, fallback) {
  try {
    await fs.access(filePath);
  } catch {
    await fs.writeFile(filePath, JSON.stringify(fallback, null, 2), 'utf8');
  }
}

async function readJson(filePath, fallback) {
  await ensureDataFiles();
  try {
    return JSON.parse(await fs.readFile(filePath, 'utf8'));
  } catch {
    return fallback;
  }
}

async function writeJson(filePath, data) {
  await ensureDataFiles();
  await fs.writeFile(filePath, JSON.stringify(data, null, 2), 'utf8');
}

function safeProjectName(labId) {
  return `vulnlab-${String(labId).toLowerCase().replace(/[^a-z0-9-]/g, '-')}`;
}

function normalizeEntryUrl(entryUrl) {
  if (!entryUrl) return '/';
  return entryUrl.startsWith('/') ? entryUrl : `/${entryUrl}`;
}

function buildUrl(host, port, entryUrl = '/') {
  return `http://${host}:${port}${normalizeEntryUrl(entryUrl)}`;
}

function getPrimaryHostAddress() {
  const addresses = getHostAddresses();
  return addresses.find((item) => item.family === 'IPv4' && !item.internal)?.address || '127.0.0.1';
}

export function getHostAddresses() {
  const interfaces = os.networkInterfaces();
  const result = [];
  for (const [name, addresses] of Object.entries(interfaces)) {
    for (const address of addresses || []) {
      if (address.family === 'IPv4') {
        result.push({
          name,
          address: address.address,
          family: address.family,
          internal: address.internal
        });
      }
    }
  }
  return result;
}

function validateLabJson(lab, folderPath) {
  const errors = [];

  for (const field of requiredLabFields) {
    if (lab[field] === undefined || lab[field] === null || lab[field] === '') {
      errors.push(`Falta el campo obligatorio "${field}"`);
    }
  }

  if (lab.id && !/^[a-z0-9][a-z0-9-]*$/.test(lab.id)) {
    errors.push('El campo "id" solo puede contener minúsculas, números y guiones');
  }

  if (!Array.isArray(lab.difficulty) || lab.difficulty.length === 0) {
    errors.push('"difficulty" debe ser una lista no vacía');
  }

  if (!Array.isArray(lab.tags)) errors.push('"tags" debe ser una lista');
  if (!Array.isArray(lab.owasp)) errors.push('"owasp" debe ser una lista');
  if (!Number.isInteger(lab.defaultPort)) errors.push('"defaultPort" debe ser un número entero');
  if (!Array.isArray(lab.services) || lab.services.length === 0) errors.push('"services" debe ser una lista no vacía');
  if (!Array.isArray(lab.learningGoals)) errors.push('"learningGoals" debe ser una lista');

  if (!lab.safety || lab.safety.localOnly !== true) {
    errors.push('"safety.localOnly" debe ser true por defecto');
  }

  if (lab.safety?.privileged === true) {
    errors.push('No se permite "safety.privileged": true');
  }

  const composeFile = path.join(folderPath, lab.composeFile || 'docker-compose.yml');
  return { errors, composeFile };
}

async function validateComposeSafety(composeFile) {
  const errors = [];
  try {
    const raw = await fs.readFile(composeFile, 'utf8');
    const compose = YAML.parse(raw);
    const services = compose?.services || {};

    for (const [name, service] of Object.entries(services)) {
      if (service.privileged === true) errors.push(`Servicio "${name}" usa privileged: true`);
      if (service.network_mode === 'host') errors.push(`Servicio "${name}" usa network_mode: host`);

      const volumes = service.volumes || [];
      for (const volume of volumes) {
        const volumeText = typeof volume === 'string' ? volume : JSON.stringify(volume);
        const lowered = volumeText.toLowerCase();
        if (lowered.includes('/var/run/docker.sock') || lowered.includes('docker.sock')) {
          errors.push(`Servicio "${name}" monta docker.sock`);
        }
        if (/^[a-z]:\\$/i.test(volumeText) || lowered.includes('c:\\windows') || lowered.includes('c:\\users')) {
          errors.push(`Servicio "${name}" parece montar una ruta sensible del host`);
        }
      }
    }
  } catch (error) {
    errors.push(`No se pudo leer docker-compose: ${error.message}`);
  }

  return errors;
}

export async function scanLabs() {
  await ensureDataFiles();
  const entries = await fs.readdir(labsDir, { withFileTypes: true }).catch(() => []);
  const labs = [];
  const invalid = [];

  for (const entry of entries.filter((item) => item.isDirectory())) {
    const folderPath = path.join(labsDir, entry.name);
    const labJsonPath = path.join(folderPath, 'lab.json');
    try {
      const lab = JSON.parse(await fs.readFile(labJsonPath, 'utf8'));
      const validation = validateLabJson(lab, folderPath);
      const composeErrors = await validateComposeSafety(validation.composeFile);
      const errors = [...validation.errors, ...composeErrors];

      if (errors.length > 0) {
        invalid.push({ folder: entry.name, errors });
        continue;
      }

      labs.push({
        ...lab,
        folder: entry.name,
        folderPath,
        projectName: safeProjectName(lab.id),
        installed: true
      });
    } catch (error) {
      invalid.push({ folder: entry.name, errors: [`lab.json inválido: ${error.message}`] });
    }
  }

  const running = await getRunningLabs();
  const runningIds = new Set(running.map((item) => item.labId));
  labs.sort((a, b) => a.name.localeCompare(b.name, 'es'));

  return {
    labs: labs.map((lab) => ({ ...lab, state: runningIds.has(lab.id) ? 'running' : 'stopped' })),
    invalid
  };
}

async function isPortFree(host, port) {
  return new Promise((resolve) => {
    const server = net.createServer();
    server.once('error', () => resolve(false));
    server.once('listening', () => server.close(() => resolve(true)));
    server.listen(port, host);
  });
}

async function findFreePort(host, preferredPort) {
  for (let port = preferredPort; port < preferredPort + 100; port += 1) {
    if (await isPortFree(host, port)) return port;
  }
  throw new Error(`No hay puertos libres cercanos a ${preferredPort}`);
}

function normalizeOutput(error) {
  const stdout = error?.stdout ? String(error.stdout).trim() : '';
  const stderr = error?.stderr ? String(error.stderr).trim() : '';
  const message = [stderr, stdout, error?.message].filter(Boolean).join('\n');
  return message || 'Comando fallido sin salida disponible';
}

export async function runLocalCommand(command, cwd = rootDir, env = {}) {
  const args = Array.isArray(command) ? command : String(command).split(' ').filter(Boolean);
  const [binary, ...binaryArgs] = args;
  const { stdout, stderr } = await execFileAsync(binary, binaryArgs, {
    cwd,
    env: { ...process.env, ...env },
    maxBuffer: 1024 * 1024 * 10,
    windowsHide: true
  });
  return { stdout: stdout.trim(), stderr: stderr.trim() };
}

function quoteRemote(value) {
  return `'${String(value).replace(/'/g, `'\\''`)}'`;
}

function validateSshSettings(settings) {
  const missing = [];
  if (!settings.sshHost?.trim()) missing.push('sshHost');
  if (!settings.sshUser?.trim()) missing.push('sshUser');
  if (!settings.remoteProjectPath?.trim()) missing.push('remoteProjectPath');
  if (missing.length > 0) {
    throw new Error(`Configuración SSH incompleta. Faltan: ${missing.join(', ')}`);
  }
}

function buildSshArgs(settings, command) {
  validateSshSettings(settings);
  const args = [
    '-o',
    'BatchMode=yes',
    '-o',
    'StrictHostKeyChecking=accept-new',
    '-p',
    String(settings.sshPort || 22)
  ];

  if (settings.sshPrivateKeyPath?.trim()) {
    args.push('-i', settings.sshPrivateKeyPath.trim());
  }

  args.push(`${settings.sshUser.trim()}@${settings.sshHost.trim()}`, command);
  return args;
}

export async function runSshCommand(command, settingsOverride = null) {
  const settings = settingsOverride || (await getSettings());
  if (settings.sshPassword?.trim()) {
    throw new Error('La contraseña SSH no se guarda ni se usa en modo no interactivo. Configura ssh-agent o una clave privada.');
  }
  const { stdout, stderr } = await execFileAsync('ssh', buildSshArgs(settings, command), {
    cwd: rootDir,
    maxBuffer: 1024 * 1024 * 10,
    windowsHide: true
  });
  return { stdout: stdout.trim(), stderr: stderr.trim() };
}

async function docker(args, options = {}) {
  return runLocalCommand(['docker', ...args], options.cwd || rootDir, options.env || {});
}

function remoteLabPath(settings, lab) {
  const base = settings.remoteProjectPath.replace(/[\\/]+$/, '');
  return `${base}/labs/${lab.folder || lab.id}`;
}

function remoteDockerCommand(settings, lab, command, env = {}) {
  const envText = Object.entries(env)
    .map(([key, value]) => `${key}=${quoteRemote(value)}`)
    .join(' ');
  const prefix = envText ? `${envText} ` : '';
  return `cd ${quoteRemote(remoteLabPath(settings, lab))} && ${prefix}${command}`;
}

export async function dockerStatus() {
  const settings = await getSettings();
  const status = {
    mode: settings.dockerMode || 'local',
    installed: false,
    running: false,
    dockerVersion: '',
    composeAvailable: false,
    composeVersion: '',
    containers: '',
    error: ''
  };

  if (settings.dockerMode === 'ssh') {
    try {
      const result = await runSshCommand('docker --version && docker compose version && docker ps --filter name=vulnlab', settings);
      status.installed = true;
      status.running = true;
      const lines = result.stdout.split(/\r?\n/);
      status.dockerVersion = lines.find((line) => line.toLowerCase().startsWith('docker version')) || '';
      status.composeAvailable = result.stdout.includes('Docker Compose version');
      status.composeVersion = lines.find((line) => line.includes('Docker Compose version')) || '';
      status.containers = result.stdout;
    } catch (error) {
      status.error = normalizeOutput(error);
    }
    return status;
  }

  try {
    const version = await docker(['version', '--format', '{{.Server.Version}}']);
    status.installed = true;
    status.running = true;
    status.dockerVersion = version.stdout;
  } catch (error) {
    status.error = error.message;
    return status;
  }

  try {
    const compose = await docker(['compose', 'version', '--short']);
    status.composeAvailable = true;
    status.composeVersion = compose.stdout;
  } catch (error) {
    status.error = `Docker funciona, pero docker compose no está disponible: ${error.message}`;
  }

  return status;
}

export async function testSshConnection(payload = {}) {
  const settings = { ...(await getSettings()), ...payload };
  try {
    const result = await runSshCommand('docker --version && docker compose version', settings);
    return { ok: true, output: result.stdout || result.stderr };
  } catch (error) {
    return { ok: false, error: normalizeOutput(error) };
  }
}

async function findLabById(labId) {
  const { labs } = await scanLabs();
  const lab = labs.find((item) => item.id === labId);
  if (!lab) throw new Error(`No existe el laboratorio "${labId}"`);
  return lab;
}

function resolveBindIp(networkMode, requestedBindIp, settings) {
  if (networkMode === 'localhost') return '127.0.0.1';
  if (networkMode === 'vm') return requestedBindIp || settings.archHostIp || getPrimaryHostAddress();
  return requestedBindIp || settings.defaultBindIp || '127.0.0.1';
}

export async function dockerUp(payload) {
  await ensureDataFiles();
  const lab = await findLabById(payload.labId);
  const settings = await getSettings();
  const dockerMode = settings.dockerMode || 'local';
  const networkMode = payload.networkMode || settings.defaultNetworkMode || 'localhost';
  const bindIp = dockerMode === 'ssh' ? '0.0.0.0' : resolveBindIp(networkMode, payload.bindIp, settings);
  const running = await getRunningLabs();
  const usedPorts = new Set(running.map((item) => Number(item.port)));
  const preferredPort = Number(payload.port || lab.defaultPort);
  const port = dockerMode === 'ssh'
    ? (payload.autoPort === false ? preferredPort : Array.from({ length: 100 }, (_, index) => preferredPort + index).find((item) => !usedPorts.has(item)))
    : (payload.autoPort === false && payload.port ? preferredPort : await findFreePort(bindIp, preferredPort));
  const projectName = safeProjectName(lab.id);
  const composePath = path.join(lab.folderPath, lab.composeFile);
  const mode = payload.mode || 'learning';
  const difficulty = payload.difficulty || lab.difficulty[0] || 'easy';

  if (!port) {
    throw new Error(`No hay puertos libres registrados cerca de ${preferredPort}`);
  }

  const composeEnv = {
      VULNLAB_BIND_IP: bindIp,
      VULNLAB_PORT: String(port),
      VULNLAB_MODE: mode,
      VULNLAB_DIFFICULTY: difficulty
  };

  try {
    if (dockerMode === 'ssh') {
      await runSshCommand(
        remoteDockerCommand(settings, lab, `docker compose -p ${quoteRemote(projectName)} up -d --build`, composeEnv),
        settings
      );
    } else {
      await docker(['compose', '-p', projectName, '-f', composePath, 'up', '-d', '--build'], {
        cwd: lab.folderPath,
        env: composeEnv
      });
    }
  } catch (error) {
    throw new Error(normalizeOutput(error));
  }

  const archHost = networkMode === 'localhost' ? settings.archHostIp || getPrimaryHostAddress() : bindIp;
  const record = {
    labId: lab.id,
    name: lab.name,
    projectName,
    status: 'running',
    startedAt: new Date().toISOString(),
    difficulty,
    mode,
    bindIp,
    port,
    networkMode,
    dockerMode,
    urlWindows: dockerMode === 'ssh'
      ? buildUrl(settings.sshHost, port, lab.entryUrl)
      : buildUrl(bindIp === '127.0.0.1' ? '127.0.0.1' : bindIp, port, lab.entryUrl),
    urlArch: dockerMode === 'ssh'
      ? buildUrl('localhost', port, lab.entryUrl)
      : (networkMode === 'localhost' ? null : buildUrl(archHost, port, lab.entryUrl)),
    services: lab.services,
    flags: lab.flags || [],
    users: lab.users || [],
    objective: lab.objective || 'Encuentra las flags del laboratorio.',
    hintsEnabled: mode !== 'exam' && payload.hintsEnabled !== false,
    solutionsEnabled: mode !== 'exam' && payload.solutionsEnabled === true
  };

  const next = running.filter((item) => item.labId !== lab.id);
  next.push(record);
  await writeJson(runningLabsPath, next);
  return record;
}

export async function dockerDown(payload) {
  const lab = await findLabById(payload.labId);
  const settings = await getSettings();
  const projectName = safeProjectName(lab.id);
  const composePath = path.join(lab.folderPath, lab.composeFile);
  try {
    if (settings.dockerMode === 'ssh') {
      await runSshCommand(remoteDockerCommand(settings, lab, `docker compose -p ${quoteRemote(projectName)} down`), settings);
    } else {
      await docker(['compose', '-p', projectName, '-f', composePath, 'down'], { cwd: lab.folderPath });
    }
  } catch (error) {
    throw new Error(normalizeOutput(error));
  }
  const running = await getRunningLabs();
  await writeJson(runningLabsPath, running.filter((item) => item.labId !== lab.id));
  return { ok: true };
}

export async function dockerReset(payload) {
  await dockerDown(payload).catch(() => null);
  return dockerUp(payload);
}

export async function removeLab(payload) {
  const lab = await findLabById(payload.labId);
  const settings = await getSettings();
  const projectName = safeProjectName(lab.id);
  const composePath = path.join(lab.folderPath, lab.composeFile);
  if (settings.dockerMode === 'ssh') {
    await runSshCommand(remoteDockerCommand(settings, lab, `docker compose -p ${quoteRemote(projectName)} down --volumes --remove-orphans`), settings).catch(() => null);
  } else {
    await docker(['compose', '-p', projectName, '-f', composePath, 'down', '--volumes', '--remove-orphans'], { cwd: lab.folderPath }).catch(() => null);
  }
  const running = await getRunningLabs();
  await writeJson(runningLabsPath, running.filter((item) => item.labId !== lab.id));
  return { ok: true };
}

export async function dockerLogs(payload) {
  const lab = await findLabById(payload.labId);
  const settings = await getSettings();
  const projectName = safeProjectName(lab.id);
  const composePath = path.join(lab.folderPath, lab.composeFile);
  try {
    const result = settings.dockerMode === 'ssh'
      ? await runSshCommand(remoteDockerCommand(settings, lab, `docker compose -p ${quoteRemote(projectName)} logs --no-color --tail=${Number(payload.tail || 100)}`), settings)
      : await docker(['compose', '-p', projectName, '-f', composePath, 'logs', '--no-color', '--tail', String(payload.tail || 250)], {
          cwd: lab.folderPath
        });
    return result.stdout || result.stderr || '';
  } catch (error) {
    return normalizeOutput(error);
  }
}

export async function getRunningLabs() {
  return readJson(runningLabsPath, []);
}

export async function getSettings() {
  const settings = await readJson(settingsPath, defaultSettings);
  return { ...defaultSettings, ...settings, sshPassword: '' };
}

export async function updateSettings(payload) {
  const settings = await getSettings();
  const { sshPassword: _sshPassword, ...safePayload } = payload || {};
  const next = { ...settings, ...safePayload, sshPassword: '' };
  await writeJson(settingsPath, next);
  return next;
}

export async function getHistory() {
  return readJson(historyPath, []);
}

export async function recordFlag(payload) {
  const history = await getHistory();
  const now = new Date().toISOString();
  const current = history.find((item) => item.labId === payload.labId) || {
    labId: payload.labId,
    completed: false,
    flagsFound: [],
    timeSpent: '',
    difficulty: payload.difficulty || 'easy',
    startedAt: now
  };

  if (payload.flag && !current.flagsFound.includes(payload.flag)) {
    current.flagsFound.push(payload.flag);
  }

  current.completed = payload.completed ?? current.completed;
  current.updatedAt = now;
  const next = history.filter((item) => item.labId !== payload.labId);
  next.push(current);
  await writeJson(historyPath, next);
  return current;
}

function slugify(value) {
  return String(value || '')
    .trim()
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

function templateFiles(payload) {
  const port = Number(payload.port || 8099);
  const id = slugify(payload.id || payload.name);
  const flag = payload.hasFlag ? `FLAG{${id.toUpperCase().replace(/-/g, '_')}}` : '';
  const template = payload.template || 'flask-basic';
  const internalPortByTemplate = {
    'php-basic': 80,
    'node-basic': 3000,
    'java-basic': 8080,
    'empty-dockerfile': 8080,
    custom: 5000,
    'flask-basic': 5000
  };
  const internalPort = internalPortByTemplate[template] || 5000;
  const lab = {
    id,
    name: payload.name,
    category: payload.category || 'Personalizado',
    description: payload.description || 'Laboratorio educativo local.',
    difficulty: payload.difficulties || ['easy'],
    tags: payload.tags || [],
    owasp: payload.owasp || [],
    language: payload.language || 'Python',
    framework: payload.framework || 'Flask',
    defaultPort: port,
    composeFile: 'docker-compose.yml',
    entryUrl: '/',
    hasHints: Boolean(payload.hasHints),
    hasSolution: Boolean(payload.hasSolution),
    flags: flag ? [flag] : [],
    services: [{ name: 'web', type: 'public', port }],
    learningGoals: ['Comprender la vulnerabilidad en un entorno aislado', 'Comparar comportamiento vulnerable y seguro'],
    objective: flag ? `Encuentra la flag ${flag}.` : 'Completa el objetivo definido por el laboratorio.',
    safety: {
      localOnly: true,
      requiresInternet: false,
      dangerousHostMounts: false,
      privileged: false
    }
  };

  const templates = {
    'php-basic': {
      dockerfile: 'FROM php:8.2-apache\nCOPY app/ /var/www/html/\n',
      appFiles: [
        { name: 'index.php', content: '<?php echo "<h1>Nuevo laboratorio PHP</h1><p>Edita app/index.php</p>"; ?>\n' }
      ]
    },
    'node-basic': {
      dockerfile: 'FROM node:20-alpine\nWORKDIR /app\nCOPY app/package.json .\nRUN npm install --omit=dev\nCOPY app/ .\nEXPOSE 3000\nCMD ["node", "server.js"]\n',
      appFiles: [
        { name: 'package.json', content: '{\n  "type": "module",\n  "dependencies": {\n    "express": "^4.19.2"\n  }\n}\n' },
        { name: 'server.js', content: 'import express from "express";\n\nconst app = express();\n\napp.get("/", (_req, res) => {\n  res.send("<h1>Nuevo laboratorio Node/Express</h1><p>Edita app/server.js</p>");\n});\n\napp.listen(3000, "0.0.0.0");\n' }
      ]
    },
    'java-basic': {
      dockerfile: 'FROM eclipse-temurin:21-jdk\nWORKDIR /app\nCOPY app/Main.java .\nRUN javac Main.java\nEXPOSE 8080\nCMD ["java", "Main"]\n',
      appFiles: [
        { name: 'Main.java', content: 'import com.sun.net.httpserver.HttpServer;\nimport java.net.InetSocketAddress;\n\npublic class Main {\n  public static void main(String[] args) throws Exception {\n    HttpServer server = HttpServer.create(new InetSocketAddress("0.0.0.0", 8080), 0);\n    server.createContext("/", exchange -> {\n      byte[] body = "<h1>Nuevo laboratorio Java</h1><p>Edita app/Main.java</p>".getBytes();\n      exchange.sendResponseHeaders(200, body.length);\n      exchange.getResponseBody().write(body);\n      exchange.close();\n    });\n    server.start();\n  }\n}\n' }
      ]
    },
    'empty-dockerfile': {
      dockerfile: 'FROM alpine:3.20\nWORKDIR /app\nCOPY app/ .\nCMD ["sh", "-c", "echo Edita este Dockerfile para tu laboratorio && sleep infinity"]\n',
      appFiles: [
        { name: 'README.md', content: 'Añade aquí el código de tu laboratorio.\n' }
      ]
    },
    custom: {
      dockerfile: 'FROM python:3.12-slim\nWORKDIR /app\nCOPY app/requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY app/ .\nEXPOSE 5000\nCMD ["python", "app.py"]\n',
      appFiles: [
        { name: 'app.py', content: 'from flask import Flask\n\napp = Flask(__name__)\n\n@app.get("/")\ndef index():\n    return "<h1>Nuevo laboratorio personalizado</h1><p>Edita app/app.py</p>"\n\nif __name__ == "__main__":\n    app.run(host="0.0.0.0", port=5000)\n' },
        { name: 'requirements.txt', content: 'flask==3.0.3\n' }
      ]
    },
    'flask-basic': {
      dockerfile: 'FROM python:3.12-slim\nWORKDIR /app\nCOPY app/requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY app/ .\nEXPOSE 5000\nCMD ["python", "app.py"]\n',
      appFiles: [
        { name: 'app.py', content: 'from flask import Flask\n\napp = Flask(__name__)\n\n@app.get("/")\ndef index():\n    return "<h1>Nuevo laboratorio Flask</h1><p>Edita app/app.py</p>"\n\nif __name__ == "__main__":\n    app.run(host="0.0.0.0", port=5000)\n' },
        { name: 'requirements.txt', content: 'flask==3.0.3\n' }
      ]
    }
  };

  const selected = templates[template] || templates['flask-basic'];

  const compose = `services:\n  web:\n    build: .\n    container_name: vulnlab-${id}-web\n    ports:\n      - "\${VULNLAB_BIND_IP:-127.0.0.1}:\${VULNLAB_PORT:-${port}}:${internalPort}"\n    environment:\n      - VULNLAB_MODE=\${VULNLAB_MODE:-learning}\n      - VULNLAB_DIFFICULTY=\${VULNLAB_DIFFICULTY:-easy}\n    restart: unless-stopped\n`;

  return { lab, dockerfile: selected.dockerfile, compose, appFiles: selected.appFiles };
}

export async function createLabFromWizard(payload) {
  const id = slugify(payload.id || payload.name);
  if (!id) throw new Error('El laboratorio necesita un ID válido');
  const targetDir = path.join(labsDir, id);
  await fs.mkdir(path.join(targetDir, 'app'), { recursive: true });
  const files = templateFiles({ ...payload, id });
  await fs.writeFile(path.join(targetDir, 'lab.json'), JSON.stringify(files.lab, null, 2), 'utf8');
  await fs.writeFile(path.join(targetDir, 'docker-compose.yml'), files.compose, 'utf8');
  await fs.writeFile(path.join(targetDir, 'Dockerfile'), files.dockerfile, 'utf8');
  await fs.writeFile(path.join(targetDir, 'README.md'), `# ${files.lab.name}\n\n${files.lab.description}\n`, 'utf8');
  await fs.writeFile(path.join(targetDir, 'hints.md'), payload.hasHints ? '# Pistas\n\n- Añade aquí pistas graduales.\n' : '# Pistas\n\nSin pistas.\n', 'utf8');
  await fs.writeFile(path.join(targetDir, 'solution.md'), payload.hasSolution ? '# Solución\n\nDescribe aquí la solución autorizada.\n' : '# Solución\n\nSin solución.\n', 'utf8');
  for (const appFile of files.appFiles) {
    await fs.writeFile(path.join(targetDir, 'app', appFile.name), appFile.content, 'utf8');
  }
  return { ok: true, id };
}
