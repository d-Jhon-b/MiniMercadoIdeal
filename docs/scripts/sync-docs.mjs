import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const docsRoot = path.resolve(__dirname, '..')
const repoRoot = path.resolve(docsRoot, '..')

const targets = [
  { src: path.join(repoRoot, 'backend', 'docs'), dest: path.join(docsRoot, 'backend') },
  { src: path.join(repoRoot, 'frontend', 'docs'), dest: path.join(docsRoot, 'frontend') },
]

for (const { src, dest } of targets) {
  if (!fs.existsSync(src)) {
    throw new Error(`Diretório de documentação não encontrado: ${src}`)
  }
  fs.rmSync(dest, { recursive: true, force: true })
  fs.cpSync(src, dest, { recursive: true })
  console.log(`Synced ${path.relative(repoRoot, src)} -> ${path.relative(repoRoot, dest)}`)
}
