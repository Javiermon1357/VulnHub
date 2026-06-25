export default function Documentation() {
  return (
    <div className="page-grid">
      <section className="panel">
        <h2>Guía rápida Windows → Arch</h2>
        <ol>
          <li>Instala y arranca Docker Desktop en Windows.</li>
          <li>Lanza un laboratorio en modo “VM local/Arch”.</li>
          <li>Selecciona la IP privada de Windows visible desde Arch, por ejemplo 192.168.56.1.</li>
          <li>Desde Arch prueba <code>ping 192.168.56.1</code> y <code>curl -I http://IP:PUERTO</code>.</li>
        </ol>
      </section>
      <section className="panel">
        <h2>Si Arch no conecta</h2>
        <ul>
          <li>Revisa firewall de Windows para el puerto del laboratorio.</li>
          <li>Revisa que la VM esté en red host-only, bridge o privada compartida.</li>
          <li>Comprueba que el laboratorio no está en modo localhost.</li>
          <li>Confirma que Docker Desktop está activo.</li>
        </ul>
      </section>
      <section className="panel">
        <h2>Documentos incluidos</h2>
        <p>Consulta <code>docs/crear-nuevo-lab.md</code>, <code>docs/estructura-lab-json.md</code>, <code>docs/seguridad-local.md</code> y <code>docs/guia-uso-windows-arch.md</code>.</p>
      </section>
    </div>
  );
}
