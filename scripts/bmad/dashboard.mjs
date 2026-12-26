import { existsSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
import { fail, readConfig, root, tools } from './project.mjs'

const value = process.env.PORT ?? '3000'
const port = Number(value)
if (!/^\d+$/.test(value) || port < 1 || port > 65535)
  fail('PORT must be an integer from 1 to 65535.')

const server = join(tools, 'node_modules/bmad-dashboard/server')
if (!existsSync(join(server, 'routes.js')))
  fail('Run scripts/setup-bmad.sh for this project first.')
const config = readConfig()

// The package resolves its project and module paths at import time.
process.env.BMAD_PROJECT_ROOT = root
const requireDashboard = createRequire(join(server, 'index.js'))
const express = requireDashboard('express')
const helmet = requireDashboard('helmet')
const { registerRoutes } = await import(pathToFileURL(join(server, 'routes.js')).href)
const { startWatching } = await import(pathToFileURL(join(server, 'fileWatch.js')).href)
const { extractFrontmatterAndBody, parseMarkdownSections } = await import(
  pathToFileURL(join(server, 'fileUtils.js')).href
)
const app = express()
// Allow only the pinned dashboard's inline theme initializer alongside local scripts.
const themeHash = "'sha256-4jQK9xy9VCLltuXtYBxihkEYjE42E6nM22wU8AilMhQ='"
app.use(helmet({ contentSecurityPolicy: { directives: { scriptSrc: ["'self'", themeHash] } } }))

// Keep the local dashboard usable offline without contacting a font provider.
const html = readFileSync(join(server, '../dist/index.html'), 'utf8').replace(
  /<link [^>]*href="https:\/\/fonts\.(?:googleapis|gstatic)\.com[^>]*>/g,
  ''
)
app.get(['/', '/index.html'], (req, res) => res.send(html))

// Dashboard 1.0.19 expects list items. BMAD 6.1 writes standalone **Given** lines.
function storyDetails(markdown) {
  const stories = new Map()
  for (const { title, body } of parseMarkdownSections(markdown)) {
    const heading = title.match(/^Story (\d+\.\d+)\s*[:-]/)
    if (!heading) continue
    const [intro, criteria] = body.split(/^\*\*Acceptance Criteria:?\*\*:?[ \t]*$/im, 2)
    if (!criteria) continue

    const details = {}
    const narrative = intro
      .trim()
      .split(/\n\s*\n/)
      .find(p => /^As \S/i.test(p))
    if (narrative) details.userStory = narrative.replace(/\s+/g, ' ')
    const items = []
    for (const line of criteria.split('\n')) {
      const text = line.trim()
      if (text.startsWith('#') || text.startsWith('_References')) break
      const bullet = text.match(/^(?:[-*]|\d+\.)\s+(.+)$/)
      const step = (bullet?.[1] ?? text).match(
        /^(?:\*\*)?(Given|When|Then|And)\b:?(?:\*\*)?:?\s+(.+)$/
      )
      if (step) items.push({ type: step[1], text: step[2] })
      else if (bullet) items.push({ type: null, text: bullet[1] })
    }
    if (items.length) details.acceptanceCriteria = items
    stories.set(heading[1], details)
  }
  return stories
}

app.get('/api/bmad-state', async (req, res, next) => {
  const { body } = await extractFrontmatterAndBody(join(config.planning_artifacts, 'epics.md'))
  const stories = storyDetails(body)
  const send = res.json.bind(res)
  res.json = state => {
    // Overview and Kanban use separate copies of the same stories.
    const details = state.artifactDetails
    const epics = [...(details?.epics?.list ?? []), ...(details?.sprintStatus?.epics ?? [])]
    for (const epic of epics) {
      for (const story of epic.stories) Object.assign(story, stories.get(story.num))
    }
    // BMAD 6.1 supplies prefixed commands. Show the corresponding Codex skills.
    for (const step of state.nextSteps ?? []) {
      step.commandDisplay =
        step.command === 'bmad-bmm-qa-automate'
          ? '$bmad-qa-generate-e2e-tests'
          : '$' + step.command.replace(/^bmad-bmm-/, 'bmad-')
    }
    return send(state)
  }
  next()
})
registerRoutes(app)
const host = '127.0.0.1'
app
  .listen(port, host, () => {
    startWatching(root)
    console.log(`${config.project_name} BMAD Dashboard at http://${host}:${port}`)
  })
  .on('error', error => {
    fail(
      error.code === 'EADDRINUSE' ? `Port ${port} is in use. Choose another PORT.` : error.message
    )
  })
