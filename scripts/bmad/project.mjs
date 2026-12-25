import { existsSync, lstatSync, readFileSync, realpathSync, statSync } from 'node:fs'
import { createRequire } from 'node:module'
import { basename, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

export function fail(message) {
  console.error(message)
  process.exit(1)
}

const [target, ...extra] = process.argv.slice(2)
if (target === '--help' || target === '-h' || extra.length || target?.startsWith('-')) {
  const cmd =
    basename(process.argv[1]) === 'setup.mjs' ? 'setup-bmad.sh' : 'start-bmad-dashboard.sh'
  console.log(`Usage: scripts/${cmd} [project-directory]`)
  console.log('Defaults to the repository containing the scripts. Dashboard PORT defaults to 3000.')
  process.exit(!extra.length && ['--help', '-h'].includes(target) ? 0 : 1)
}

export const source = fileURLToPath(new URL('.', import.meta.url))
const directory = target ?? join(source, '../..')
if (!directory || !statSync(directory, { throwIfNoEntry: false })?.isDirectory()) {
  fail(`Project directory does not exist: ${directory}`)
}
export const root = realpathSync(directory)
if (root === '/') fail('Choose a project directory.')
export const tools = join(root, '.agents/bmad-cli')
export const framework = join(root, '_bmad')
export const skills = join(root, '.agents/skills')
export const pins = JSON.parse(readFileSync(join(source, 'package.json'), 'utf8')).dependencies
if (Number(process.versions.node.split('.')[0]) < 22) fail('Use Node.js 22 or newer.')

for (const path of [
  join(root, '.agents'),
  tools,
  join(tools, 'node_modules'),
  skills,
  framework,
  join(root, '_bmad-output'),
]) {
  if (lstatSync(path, { throwIfNoEntry: false })?.isSymbolicLink()) {
    fail(`Expected a project-local directory, found a symlink: ${path}`)
  }
}

export function readConfig() {
  const manifest = join(framework, '_config/manifest.yaml')
  const config = join(framework, 'bmm/config.yaml')
  if (![manifest, config, join(framework, '_config/bmad-help.csv')].every(existsSync)) {
    fail(`Missing BMAD project files in ${framework}. Check the checkout or run setup-bmad.sh.`)
  }
  const { parse } = createRequire(join(tools, 'node_modules/bmad-method/package.json'))('yaml')
  const version = parse(readFileSync(manifest, 'utf8')).installation?.version
  if (version !== pins['bmad-method']) {
    fail(`Expected BMAD ${pins['bmad-method']}, found ${version}. No framework upgrade attempted.`)
  }
  const settings = parse(readFileSync(config, 'utf8'))
  for (const key of ['planning_artifacts', 'implementation_artifacts']) {
    const raw = settings?.[key]
    if (typeof raw !== 'string' || !raw.startsWith('{project-root}/')) {
      fail(`Expected project-relative ${key} in ${config}.`)
    }
    const path = resolve(root, raw.slice('{project-root}/'.length))
    const parts = relative(root, path).split('/')
    if (!parts[0] || parts[0] === '..' || path.includes('{output_folder}')) {
      fail(`Invalid project path for ${key} in ${config}.`)
    }
    let parent = root
    for (const part of parts) {
      parent = join(parent, part)
      if (lstatSync(parent, { throwIfNoEntry: false })?.isSymbolicLink()) {
        fail(`Expected project-local artifacts, found a symlink: ${parent}`)
      }
    }
    settings[key] = path
  }
  return settings
}
