export default function LabDetails({ lab, onClose }) {
  if (!lab) return null;

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <section className="modal" onClick={(event) => event.stopPropagation()}>
        <div className="modal-head">
          <div>
            <span className="badge">{lab.category}</span>
            <h2>{lab.name}</h2>
          </div>
          <button className="ghost" onClick={onClose}>Cerrar</button>
        </div>
        <p>{lab.description}</p>
        <div className="details-grid">
          <div><strong>ID</strong><span>{lab.id}</span></div>
          <div><strong>Lenguaje</strong><span>{lab.language}</span></div>
          <div><strong>Framework</strong><span>{lab.framework}</span></div>
          <div><strong>Puerto</strong><span>{lab.defaultPort}</span></div>
        </div>
        <h3>OWASP</h3>
        <div className="tag-row">{lab.owasp?.map((item) => <span key={item}>{item}</span>)}</div>
        <h3>Objetivos de aprendizaje</h3>
        <ul>{lab.learningGoals?.map((goal) => <li key={goal}>{goal}</li>)}</ul>
        <h3>Servicios</h3>
        <ul>{lab.services?.map((service) => <li key={service.name}>{service.name} · {service.type} · puerto {service.port}</li>)}</ul>
        <h3>Seguridad local</h3>
        <ul>
          <li>Local only: {String(lab.safety?.localOnly)}</li>
          <li>Privileged: {String(lab.safety?.privileged)}</li>
          <li>Host mounts peligrosos: {String(lab.safety?.dangerousHostMounts)}</li>
        </ul>
      </section>
    </div>
  );
}
