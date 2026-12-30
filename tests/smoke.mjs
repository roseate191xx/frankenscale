// Enlarges a picture and a folder of pictures through the app's own buttons.
// Usage: node smoke.mjs <app executable> <new work folder>
import { _electron } from 'playwright-core'
import { mkdirSync, copyFileSync, existsSync, readFileSync, writeFileSync } from 'node:fs'
import { join, dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const exe = process.argv[2], work = resolve(process.argv[3]), here = dirname(fileURLToPath(import.meta.url))
const icon = join(here, '..', 'branding', '64x64.png')
mkdirSync(join(work, 'folder'), { recursive: true })
for (const f of ['picked.png', 'dropped.png', 'folder/a.png', 'folder/b.png']) copyFileSync(icon, join(work, f))
const size = (f) => { const b = readFileSync(f); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}` }
const ok = (what, good, more = '') => { console.log(`${good ? 'PASS' : 'FAIL'} ${what} ${more}`); if (!good) throw new Error(what) }
const until = async (what, test, ms = 300_000) => { for (const end = Date.now() + ms; Date.now() < end; await new Promise((r) => setTimeout(r, 500))) if (await test()) return; throw new Error(`waited too long for ${what}`) }

const env = { ...process.env, XDG_CONFIG_HOME: join(work, 'profile') }
delete env.ELECTRON_RUN_AS_NODE
const app = await _electron.launch({ executablePath: exe, args: [`--log-net-log=${join(work, 'net.json')}`], env, chromiumSandbox: true, timeout: 60_000 })
let page
try {
  page = await app.firstWindow()
  page.setDefaultTimeout(60_000)
  const outside = [], errors = []
  app.context().on('request', (r) => /^(https?|wss?):/.test(r.url()) && outside.push(r.url()))
  page.on('pageerror', (e) => errors.push(e.message))
  // Notifications are recorded instead of shown, and file windows answer by themselves.
  await app.evaluate(({ dialog, Notification }) => {
    globalThis.notes = []
    Notification.prototype.show = function () { globalThis.notes.push(`${this.title}: ${this.body}`) }
    dialog.showOpenDialog = async () => ({ canceled: false, filePaths: [globalThis.pick] })
  })
  const pick = (f) => app.evaluate((_, v) => { globalThis.pick = v }, f)
  const button = (name) => page.getByRole('button', { name, exact: true }).first()
  const start = () => page.getByRole('button', { name: /^Upscale 🚀/ }).click()
  const steps = []
  for (const name of ['Next', 'Next', 'Get Started']) { steps.push(await page.getByRole('dialog').innerText()); await button(name).click() }
  ok('welcome', steps[0].includes('Welcome to FrankenScale'))
  const text = await page.locator('body').innerText()
  ok('name', text.includes('FrankenScale') && text.includes('Unofficial, based on') && (text.match(/upscayl/gi) || []).length === 2, `(Upscayl is named ${(text.match(/upscayl/gi) || []).length} times, both as credit)`)

  await button('Standard').click()
  const list = await page.getByRole('dialog').innerText()
  ok('models', ['Standard', 'Lite', 'High Fidelity', 'Digital Art'].every((m) => list.includes(m)) && !/remacri|ultra/i.test(list))
  ok('sample pictures', await page.getByRole('dialog').locator('img').evaluateAll(async (all) => { await Promise.all(all.map((i) => i.decode())); return all.length === 8 && all.every((i) => i.naturalWidth > 300) }))
  await page.getByRole('dialog').getByRole('button', { name: /^Lite/ }).click()

  const out = (n) => join(work, `${n}_frankenscale_4x_upscayl-lite-4x.png`)
  await pick(join(work, 'picked.png')); await button('Select Image').click(); await page.locator('img[src*="picked.png"]').first().waitFor()
  await start(); await page.locator('img[src*="picked_frankenscale"]').first().waitFor({ timeout: 300_000 })
  ok('one picture', size(out('picked')) === '256x256', size(out('picked')))

  const cdp = await app.context().newCDPSession(page)
  for (const type of ['dragEnter', 'dragOver', 'drop']) await cdp.send('Input.dispatchDragEvent', { type, x: 900, y: 400, data: { items: [], files: [join(work, 'dropped.png')], dragOperationsMask: 1 } })
  await page.locator('img[src*="dropped.png"]').first().waitFor()
  await start(); await page.locator('img[src*="dropped_frankenscale"]').first().waitFor({ timeout: 300_000 })
  ok('dropped picture', size(out('dropped')) === '256x256', size(out('dropped')))

  // Twice in a row: 64 to 256 to 1024.
  await page.locator('input[type=checkbox]').nth(1).click()
  await start()
  await until('the second pass', async () => (await app.evaluate(() => globalThis.notes.length)) >= 3)
  ok('double', size(out('dropped')) === '1024x1024', size(out('dropped')))

  await page.locator('input[type=checkbox]').first().click()
  await pick(join(work, 'folder')); await button('Select Folder').click(); await page.getByText(join(work, 'folder')).first().waitFor()
  await start(); await page.getByText('All done!').waitFor({ timeout: 300_000 })
  const made = ['a', 'b'].map((n) => join(work, 'folder/frankenscale_png_upscayl-lite-4x_4x', `${n}.png`))
  ok('folder', made.every((f) => existsSync(f) && size(f) === '256x256'))
  await until('notifications', async () => (await app.evaluate(() => globalThis.notes.length)) >= 4, 10_000)
  const notes = await app.evaluate(() => globalThis.notes)
  ok('notifications', notes.length === 4 && notes.every((n) => /^FrankenScale: Images? upscaled successfully!$/.test(n)), JSON.stringify(notes))
  ok('no outside connections from the window', outside.length === 0, outside.join(' '))
  ok('no script errors', errors.length === 0, errors.join(' | '))
  await page.screenshot({ path: join(work, 'app.png') })
} catch (e) {
  await page?.screenshot({ path: join(work, 'failed.png') }).catch(() => {})
  console.error(e); process.exitCode = 1
} finally {
  await app.close()
}
// The whole app's own record of its connections, from the moment it started.
const net = readFileSync(join(work, 'net.json'), 'utf8')
const hosts = [...new Set(net.match(/\b(https?|wss?):\/\/[^/"\s]+/g) || [])]
console.log(`${hosts.length || net.length < 1000 ? 'FAIL' : 'PASS'} no connections at all ${hosts.join(' ')}`)
if (hosts.length || net.length < 1000) process.exitCode = 1
