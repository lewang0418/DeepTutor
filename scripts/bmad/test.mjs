import assert from 'node:assert/strict'
import { execFileSync, spawn } from 'node:child_process'
import { createHash } from 'node:crypto'
import { once } from 'node:events'
import {
  cpSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  realpathSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from 'node:fs'
import { createServer } from 'node:net'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

const scripts = fileURLToPath(new URL('../', import.meta.url))
const setup = join(scripts, 'setup-bmad.sh')
const dashboard = join(scripts, 'start-bmad-dashboard.sh')
const read = path => readFileSync(path, 'utf8')

function project(t, name) {
  const parent = mkdtempSync(join(tmpdir(), 'bmad-test-'))
  t.after(() => rmSync(parent, { recursive: true, force: true }))
  const root = join(parent, name)
  mkdirSync(root)
  return root
}

async function start(t, root) {
  const probe = createServer().listen(0, '127.0.0.1')
  await once(probe, 'listening')
  const address = probe.address()
  assert.ok(address && typeof address !== 'string')
  const { port } = address
  probe.close()
  await once(probe, 'close')
  const child = spawn(dashboard, [root], {
    cwd: tmpdir(),
    env: { ...process.env, PORT: String(port), BMAD_PROJECT_ROOT: tmpdir() },
    stdio: ['ignore', 'pipe', 'inherit'],
  })
  t.after(async () => {
    if (child.exitCode === null && child.kill()) await once(child, 'exit')
  })
  const [message] = await once(child.stdout, 'data', { signal: AbortSignal.timeout(8000) })
  const url = `http://127.0.0.1:${port}`
  assert.ok(message.toString().includes(url))
  const page = await fetch(url)
  const html = await page.text()
  assert.match(html, /<title>BMAD Dashboard<\/title>/)
  assert.doesNotMatch(html, /https:\/\/fonts\./)
  const theme = html.match(/<script>([\s\S]*?)<\/script>/)
  assert.ok(theme)
  const hash = createHash('sha256').update(theme[1]).digest('base64')
  assert.ok(page.headers.get('content-security-policy')?.includes(`'sha256-${hash}'`))
  const state = await (await fetch(url + '/api/bmad-state')).json()
  assert.equal(state.projectRoot, realpathSync(root))
  assert.ok(state.nextSteps.length)
  for (const step of state.nextSteps) {
    assert.match(step.commandDisplay, /^\$bmad-/)
    assert.ok(existsSync(join(root, '.agents/skills', step.commandDisplay.slice(1), 'SKILL.md')))
  }
  return state
}

test('reject invalid targets, unexpected installations and invalid ports', t => {
  const root = project(t, 'Unknown')
  /** @type {import('node:child_process').ExecFileSyncOptions} */
  const quiet = { stdio: 'pipe' }
  assert.throws(() => execFileSync(setup, [join(root, 'absent')], quiet), /does not exist/)
  mkdirSync(join(root, '_bmad'))
  assert.throws(() => execFileSync(setup, [root], quiet), /Unrecognized BMAD/)
  assert.equal(existsSync(join(root, '.agents')), false)
  assert.throws(
    () =>
      execFileSync(dashboard, [root], {
        ...quiet,
        env: { ...process.env, PORT: '65536' },
      }),
    /PORT must be/
  )
})

test('reject a linked dependency directory before npm can replace shared files', t => {
  const root = project(t, 'Linked')
  const shared = project(t, 'Shared')
  const tools = join(root, '.agents/bmad-cli')
  mkdirSync(tools, { recursive: true })
  symlinkSync(shared, join(tools, 'node_modules'), 'dir')
  assert.throws(() => execFileSync(setup, [root], { stdio: 'pipe' }), /found a symlink/)
})

test('Overview and Kanban show BMAD template criteria and preserve existing lists', async t => {
  const root = project(t, 'Story details')
  execFileSync(setup, [root])
  const file = join(root, '_bmad-output/planning-artifacts/epics.md')
  const markdown = `## Epic 1: Learning

### Story 1.1: Read a book in the family workspace

As a learner,
I want to open a book,
So that I can read.

**Acceptance Criteria:**

**Given** a book
**When** I open it
**Then** I see page one
**And** I can turn the page

**Given** a bookmark
**Then** I see the saved page

_References — FR01_

### Integration checks
**Then** exclude this line

### Story 1.10: Close a book

As the reader,
I want to save my place.

**Acceptance Criteria:**
- **Given** an open book
- **Then** the current page is saved

## Epic 2: Practice

### Story 2.1: Start a quiz
`.replaceAll('\n', '\r\n')
  writeFileSync(file, markdown)
  writeFileSync(
    join(root, '_bmad-output/implementation-artifacts/sprint-status.yaml'),
    'development_status:\n  epic-1: in-progress\n  1-1-read: review\n  1-10-close: done\n'
  )
  const { artifactDetails } = await start(t, root)
  for (const epics of [artifactDetails.epics.list, artifactDetails.sprintStatus.epics]) {
    const [readBook, closeBook] = epics[0].stories
    assert.deepEqual(readBook.acceptanceCriteria, [
      { type: 'Given', text: 'a book' },
      { type: 'When', text: 'I open it' },
      { type: 'Then', text: 'I see page one' },
      { type: 'And', text: 'I can turn the page' },
      { type: 'Given', text: 'a bookmark' },
      { type: 'Then', text: 'I see the saved page' },
    ])
    assert.equal(readBook.userStory, 'As a learner, I want to open a book, So that I can read.')
    assert.equal(readBook.status, 'review')
    assert.deepEqual(closeBook.acceptanceCriteria, [
      { type: 'Given', text: 'an open book' },
      { type: 'Then', text: 'the current page is saved' },
    ])
    assert.equal(closeBook.status, 'done')
    assert.equal(closeBook.userStory, 'As the reader, I want to save my place.')
    assert.equal(epics[1].stories[0].acceptanceCriteria, null)
  }
  assert.equal(read(file), markdown)
})

test('fresh install, rerun and clone restore preserve user files and isolate dashboards', async t => {
  const first = project(t, 'Project A')
  const second = project(t, 'Project B')
  execFileSync(setup, [first], { cwd: tmpdir() })
  const config = join(first, '_bmad/bmm/config.yaml')
  const skill = join(first, '.agents/skills/bmad-help/SKILL.md')
  const story = join(first, '_bmad-output/planning-artifacts/epics.md')
  const sprint = join(first, '_bmad-output/implementation-artifacts/sprint-status.yaml')
  const epic = '## Epic 1: Learning\n\n### Story 1.1: Read a book\n'
  assert.match(read(config), /project_knowledge: .*docs-for-dev/)
  writeFileSync(config, read(config) + '\n# Local setting\n')
  writeFileSync(skill, read(skill) + '\nLocal customization\n')
  writeFileSync(story, epic)
  writeFileSync(sprint, 'development_status:\n  epic-1: in-progress\n  1-1-read: review\n')
  const snapshot = [config, skill, story, sprint].map(read)
  execFileSync(setup, [first])
  assert.deepEqual([config, skill, story, sprint].map(read), snapshot)

  // Simulate a checkout containing the framework but no local tools or skills.
  cpSync(join(first, '_bmad'), join(second, '_bmad'), { recursive: true })
  const otherConfig = join(second, '_bmad/bmm/config.yaml')
  const otherSettings = read(otherConfig).replace('Project A', 'Project B')
  writeFileSync(otherConfig, otherSettings)
  execFileSync(setup, [second])
  assert.equal(read(otherConfig), otherSettings)
  assert.ok(existsSync(join(second, '.agents/skills/bmad-document-project/SKILL.md')))
  const a = await start(t, first)
  const b = await start(t, second)
  assert.equal(a.projectName, 'Project A')
  assert.equal(b.projectName, 'Project B')
  assert.ok(a.nextSteps.some(step => step.commandDisplay === '$bmad-qa-generate-e2e-tests'))
  assert.equal(a.artifactDetails.sprintStatus.epics[0].stories[0].status, 'review')
  assert.equal(b.artifacts.hasEpics, false)
  assert.equal(b.artifacts.hasSprintStatus, false)
})
