import fs from 'node:fs';
import path from 'node:path';
import ts from 'typescript';

const root = path.resolve('src');
const failures = [];
function walk(directory) {
  return fs.readdirSync(directory, { withFileTypes: true }).flatMap(entry => {
    const target = path.join(directory, entry.name);
    return entry.isDirectory() ? walk(target) : /\.tsx?$/.test(target) ? [target] : [];
  });
}
for (const file of walk(root)) {
  const relative = path.relative(root, file).replaceAll('\\', '/');
  const source = ts.createSourceFile(file, fs.readFileSync(file, 'utf8'), ts.ScriptTarget.Latest, true);
  const fail = message => failures.push(`${relative}: ${message}`);
  function visit(node) {
    if (ts.isImportDeclaration(node) && ts.isStringLiteral(node.moduleSpecifier)) {
      const value = node.moduleSpecifier.text;
      if (file.endsWith('.tsx') && (value === 'axios' || /api\/(http|controllers|routes)/.test(value))) fail('TSX deve delegar transporte e estado remoto a hooks.');
      if (relative.startsWith('api/models/') && /react|components|pages|controllers/.test(value)) fail('Modelo de transporte depende da UI.');
      if (/\/pages\//.test(value) && relative !== 'routes/pages.ts') fail('Imports de páginas pertencem ao registro routes/pages.ts.');
    }
    if ((ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) || ts.isTemplateHead(node)) && /^\/(api\/v1|units|indicators|recommendations|health|catalog)(\/|$)/.test(node.text) && relative !== 'api/routes.ts') fail('Endpoint deve estar no catálogo api/routes.ts.');
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 'fetch' && file.endsWith('.tsx')) fail('TSX não pode chamar transporte diretamente.');
    ts.forEachChild(node, visit);
  }
  visit(source);
}
if (failures.length) { console.error(failures.join('\n')); process.exitCode = 1; }
else console.log('ArchBase: fronteiras do frontend verificadas.');
