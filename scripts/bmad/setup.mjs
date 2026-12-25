import { execFileSync } from 'node:child_process'
import {
  copyFileSync,
  cpSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { tmpdir, userInfo } from 'node:os'
import { basename, join } from 'node:path'
import { isDeepStrictEqual } from 'node:util'
import { fail, framework, pins, readConfig, root, skills, source, tools } from './project.mjs'

const read = path => readFileSync(path, 'utf8')
const installed = existsSync(framework)
if (installed && !existsSync(join(framework, '_config/manifest.yaml'))) {
  fail(`Unrecognized BMAD directory: ${framework}. Leaving it untouched.`)
}

// npm ci replaces node_modules. Only use the private, locked tool directory.
const manifests = ['package.json', 'package-lock.json']
if (existsSync(tools)) {
  for (const file of manifests) {
    const local = join(tools, file)
    if (
      !existsSync(local) ||
      !isDeepStrictEqual(JSON.parse(read(local)), JSON.parse(read(join(source, file))))
    ) {
      fail(`Existing ${tools} differs from the pinned setup. Review it before reinstalling.`)
    }
  }
} else {
  const agents = join(root, '.agents')
  if (!existsSync(agents)) {
    mkdirSync(agents)
    writeFileSync(join(agents, '.gitignore'), '/bmad-cli/\n/skills/bmad-*/\n')
  }
  mkdirSync(tools, { recursive: true })
  for (const file of manifests) copyFileSync(join(source, file), join(tools, file))
}
const cli = join(tools, 'node_modules/.bin/bmad-method')
function toolsReady() {
  return (
    existsSync(cli) &&
    Object.entries(pins).every(([name, version]) => {
      const file = join(tools, 'node_modules', name, 'package.json')
      return existsSync(file) && JSON.parse(read(file)).version === version
    })
  )
}
if (!toolsReady()) {
  execFileSync('npm', ['ci', '--ignore-scripts', '--no-audit', '--no-fund', '--prefer-offline'], {
    cwd: tools,
    stdio: 'inherit',
  })
  if (!toolsReady()) fail('The local BMAD installation is incomplete.')
}
let settings = installed ? readConfig() : null

// The upstream installer cleans existing skills and rewrites configuration.
// Run it in isolation and copy only missing skills into the actual checkout.
const scratch = mkdtempSync(join(tmpdir(), 'bmad-setup-'))
try {
  const staging = join(scratch, basename(root))
  mkdirSync(staging)
  execFileSync(
    cli,
    [
      'install',
      '--directory',
      staging,
      '--modules',
      'bmm',
      '--tools',
      'codex',
      '--user-name',
      process.env.BMAD_USER_NAME || userInfo().username,
      '--communication-language',
      'English',
      '--document-output-language',
      'English',
      '--output-folder',
      '_bmad-output',
      '--yes',
    ],
    { cwd: staging, env: { ...process.env, HOME: scratch, npm_config_offline: 'true' } }
  )

  const generated = join(staging, '.agents/skills')
  const names = readdirSync(generated).filter(name => name.startsWith('bmad-'))
  for (const name of ['bmad-help', 'bmad-document-project', 'bmad-sprint-planning']) {
    if (!names.includes(name)) throw new Error(`Installer did not generate ${name}`)
  }
  if (!installed) {
    const fresh = join(staging, '_bmad')
    const config = join(fresh, 'bmm/config.yaml')
    writeFileSync(
      config,
      read(config).replace(
        'project_knowledge: "{project-root}/docs"',
        'project_knowledge: "{project-root}/docs-for-dev"'
      )
    )
    cpSync(fresh, framework, { recursive: true, force: false, errorOnExist: true })
    settings = readConfig()
  }

  mkdirSync(skills, { recursive: true })
  let added = 0
  for (const name of names) {
    const destination = join(skills, name)
    if (!existsSync(destination)) {
      cpSync(join(generated, name), destination, {
        recursive: true,
        force: false,
        errorOnExist: true,
      })
      added++
    }
    if (!existsSync(join(destination, 'SKILL.md'))) {
      throw new Error(`Incomplete skill at ${destination}. Inspect it before retrying.`)
    }
  }
  console.log(
    `BMAD ${pins['bmad-method']} in ${root}. Codex skills: ${added} added, ${names.length - added} preserved.`
  )
} finally {
  rmSync(scratch, { recursive: true, force: true })
}

for (const folder of [settings.planning_artifacts, settings.implementation_artifacts]) {
  mkdirSync(folder, { recursive: true })
}
console.log('Open a new Codex session in the project and run $bmad-help.')
