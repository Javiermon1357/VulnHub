export function validateWizard(values) {
  const errors = {};
  if (!values.name?.trim()) errors.name = 'Nombre obligatorio';
  if (!values.id?.trim()) errors.id = 'ID obligatorio';
  if (!/^[a-z0-9][a-z0-9-]*$/.test(values.id || '')) errors.id = 'Usa minúsculas, números y guiones';
  if (!values.category?.trim()) errors.category = 'Categoría obligatoria';
  if (!Number.isInteger(Number(values.port)) || Number(values.port) < 1024) errors.port = 'Puerto >= 1024';
  return errors;
}
