import { scanLabs } from './dockerController.js';

const result = await scanLabs();
if (result.invalid.length > 0) {
  console.error('Laboratorios inválidos:');
  for (const invalid of result.invalid) {
    console.error(`- ${invalid.folder}: ${invalid.errors.join('; ')}`);
  }
  process.exit(1);
}

console.log(`${result.labs.length} laboratorios válidos.`);
