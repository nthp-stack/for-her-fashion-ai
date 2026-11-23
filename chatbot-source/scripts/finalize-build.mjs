import { readFile, writeFile } from 'node:fs/promises'

// Vite emits style.css separately. Consumers import it explicitly; declarations
// must not retain the source-only styles.css import that does not exist in dist.
const declaration = new URL('../dist/index.d.ts', import.meta.url)
const content = await readFile(declaration, 'utf8')
await writeFile(declaration, content.replace(/^import ['"]\.\/styles\.css['"];?\r?\n/m, ''), 'utf8')
// Match the physical mock.js entry for direct local ESM imports as well as exports.
await writeFile(new URL('../dist/mock.d.ts', import.meta.url), "export * from './mock/index'\n", 'utf8')
