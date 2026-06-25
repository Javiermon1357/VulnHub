import { useState } from 'react';
import { api } from '../utils/api.js';
import { validateWizard } from '../utils/validators.js';

const initial = {
  name: '',
  id: '',
  category: 'Web',
  description: '',
  language: 'Python',
  framework: 'Flask',
  port: 8099,
  difficulties: ['easy'],
  tagsText: 'web',
  hasHints: true,
  hasSolution: true,
  hasFlag: true,
  template: 'flask-basic'
};

export default function AddLabWizard({ onCreated }) {
  const [form, setForm] = useState(initial);
  const [errors, setErrors] = useState({});
  const [status, setStatus] = useState('');

  function setField(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function toggleDifficulty(value) {
    const next = form.difficulties.includes(value)
      ? form.difficulties.filter((item) => item !== value)
      : [...form.difficulties, value];
    setField('difficulties', next.length ? next : ['easy']);
  }

  async function submit() {
    const validation = validateWizard(form);
    setErrors(validation);
    if (Object.keys(validation).length) return;
    const payload = {
      ...form,
      tags: form.tagsText.split(',').map((tag) => tag.trim()).filter(Boolean)
    };
    const result = await api.createLab(payload);
    setStatus(`Laboratorio creado: ${result.id}`);
    setForm(initial);
    onCreated?.();
  }

  return (
    <section className="panel">
      <h2>Añadir nuevo laboratorio</h2>
      {status && <div className="alert ok">{status}</div>}
      <div className="form-grid">
        <label>Nombre<input value={form.name} onChange={(event) => setField('name', event.target.value)} />{errors.name && <small>{errors.name}</small>}</label>
        <label>ID<input value={form.id} onChange={(event) => setField('id', event.target.value)} placeholder="mi-lab" />{errors.id && <small>{errors.id}</small>}</label>
        <label>Categoría<input value={form.category} onChange={(event) => setField('category', event.target.value)} />{errors.category && <small>{errors.category}</small>}</label>
        <label>Descripción<textarea value={form.description} onChange={(event) => setField('description', event.target.value)} /></label>
        <label>Lenguaje<input value={form.language} onChange={(event) => setField('language', event.target.value)} /></label>
        <label>Framework<input value={form.framework} onChange={(event) => setField('framework', event.target.value)} /></label>
        <label>Puerto<input type="number" value={form.port} onChange={(event) => setField('port', event.target.value)} />{errors.port && <small>{errors.port}</small>}</label>
        <label>Tags<input value={form.tagsText} onChange={(event) => setField('tagsText', event.target.value)} placeholder="web,csrf" /></label>
        <label>
          Plantilla
          <select value={form.template} onChange={(event) => setField('template', event.target.value)}>
            <option value="flask-basic">Flask básico</option>
            <option value="php-basic">PHP básico</option>
            <option value="node-basic">Node/Express básico</option>
            <option value="java-basic">Java/Spring básico</option>
            <option value="empty-dockerfile">Solo Dockerfile vacío</option>
            <option value="custom">Personalizado</option>
          </select>
        </label>
      </div>
      <div className="checks">
        {['easy', 'medium', 'hard'].map((difficulty) => (
          <label key={difficulty}><input type="checkbox" checked={form.difficulties.includes(difficulty)} onChange={() => toggleDifficulty(difficulty)} /> {difficulty}</label>
        ))}
        <label><input type="checkbox" checked={form.hasHints} onChange={(event) => setField('hasHints', event.target.checked)} /> Pistas</label>
        <label><input type="checkbox" checked={form.hasSolution} onChange={(event) => setField('hasSolution', event.target.checked)} /> Solución</label>
        <label><input type="checkbox" checked={form.hasFlag} onChange={(event) => setField('hasFlag', event.target.checked)} /> Flag</label>
      </div>
      <button onClick={submit}>Crear estructura base</button>
    </section>
  );
}
