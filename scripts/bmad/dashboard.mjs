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

// BMAD 6.1 supplies prefixed commands. Show the corresponding Codex skills.
app.get('/api/bmad-state', (req, res, next) => {
  const send = res.json.bind(res)
  res.json = state => {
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
