const items = [
  ['dashboard', 'Dashboard'],
  ['labs', 'Catálogo'],
  ['builder', 'Constructor'],
  ['running', 'Activos'],
  ['settings', 'Ajustes'],
  ['docs', 'Documentación']
];

export default function Sidebar({ page, onNavigate }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-mark">VH</span>
        <div>
          <strong>VulnHub</strong>
          <small>Local Labs</small>
        </div>
      </div>
      <nav>
        {items.map(([id, label]) => (
          <button key={id} className={page === id ? 'active' : ''} onClick={() => onNavigate(id)}>
            {label}
          </button>
        ))}
      </nav>
      <p className="sidebar-note">Uso local, educativo y autorizado. No expongas laboratorios a internet.</p>
    </aside>
  );
}
