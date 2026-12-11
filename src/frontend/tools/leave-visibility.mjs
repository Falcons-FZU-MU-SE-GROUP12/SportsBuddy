/**
 * DEF-10 前端走查（Issue #39）：按状态隐藏「取消报名」
 * ---------------------------------------------------------------------------
 * 验收标准：
 *   1. 已结束活动（status=finished）的详情页不再出现「取消报名」；
 *   2. 未开始且已报名的活动仍保留「取消报名」（对照，证明没有误伤）。
 *
 * 用法（后端 :8000、静态服务 :5178 已起）：
 *   node leave-visibility.mjs --out=<目录>
 */

import { spawn } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { join as pjoin } from 'node:path'

const WEB = process.env.E2E_WEB ?? 'http://127.0.0.1:5178/frontend/'
const OUT = process.argv.find((a) => a.startsWith('--out='))?.slice('--out='.length) ?? '.'
const FINISHED_ID = process.env.FINISHED_ID ?? '1'
const UPCOMING_ID = process.env.UPCOMING_ID ?? '3'
const WIDTH = 390
const HEIGHT = 844
const SCALE = 2
const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe'
const PWD = 'demo123456'

mkdirSync(OUT, { recursive: true })

const results = []
function record(name, ok, detail = '') {
  results.push({ name, ok, detail })
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? `  —  ${detail}` : ''}`)
}

const PORT = 9400 + Math.floor(Math.random() * 200)
const profileDir = `${process.env.TEMP ?? '.'}\\edge-def10-${PORT}`
const edge = spawn(
  EDGE,
  [
    '--headless=new',
    '--disable-gpu',
    '--no-first-run',
    '--no-default-browser-check',
    '--hide-scrollbars',
    '--disable-extensions',
    `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${profileDir}`,
    '--window-size=1280,900',
    'about:blank',
  ],
  { stdio: 'ignore', detached: true }
)
edge.unref()

let ws
function connect(urlWs) {
  return new Promise((resolve, reject) => {
    const socket = new WebSocket(urlWs)
    const timer = setTimeout(() => reject(new Error('连接 CDP 超时')), 15000)
    socket.addEventListener('open', () => {
      clearTimeout(timer)
      resolve(socket)
    })
    socket.addEventListener('error', () => {
      clearTimeout(timer)
      reject(new Error(`连接 CDP 失败：${urlWs}`))
    })
  })
}

function client(socket) {
  let seq = 0
  const pending = new Map()
  socket.addEventListener('message', (ev) => {
    const msg = JSON.parse(ev.data)
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id)
      pending.delete(msg.id)
      if (msg.error) reject(new Error(msg.error.message))
      else resolve(msg.result)
    }
  })
  return {
    send(method, params = {}) {
      const id = ++seq
      return new Promise((resolve, reject) => {
        pending.set(id, { resolve, reject })
        socket.send(JSON.stringify({ id, method, params }))
      })
    },
  }
}

async function waitForPort() {
  for (let i = 0; i < 240; i += 1) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/version`)
      if (res.ok) return await res.json()
    } catch {
      /* 还没起来 */
    }
    await sleep(150)
  }
  throw new Error('浏览器端口始终没打开')
}

async function evaluate(cdp, expression) {
  const res = await cdp.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
  if (res.exceptionDetails) throw new Error(res.exceptionDetails.text ?? '页面脚本报错')
  return res.result.value
}

async function waitFor(cdp, expression, label, timeoutMs = 25000) {
  const t0 = Date.now()
  while (Date.now() - t0 < timeoutMs) {
    if (await evaluate(cdp, expression)) return true
    await sleep(300)
  }
  throw new Error(`等待超时：${label}`)
}

async function shot(cdp, name) {
  const png = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false })
  const file = pjoin(OUT, name)
  writeFileSync(file, Buffer.from(png.data, 'base64'))
  console.log(`  截图 ${file}`)
  return file
}

async function uiLogin(cdp, username) {
  await cdp.send('Page.navigate', { url: `${WEB}?mock=0#/login` })
  await waitFor(cdp, `Boolean(document.querySelector('input[name=username]'))`, '登录表单渲染')
  await evaluate(
    cdp,
    `(() => {
      const u = document.querySelector('input[name=username]')
      const p = document.querySelector('input[name=password]')
      u.value = ${JSON.stringify(username)}
      u.dispatchEvent(new Event('input', { bubbles: true }))
      p.value = ${JSON.stringify(PWD)}
      p.dispatchEvent(new Event('input', { bubbles: true }))
      return true
    })()`
  )
  await evaluate(cdp, `document.querySelector('form[data-action="submit"]').requestSubmit()`)
  await waitFor(cdp, `location.hash.includes('discover')`, `登录 ${username}`)
  await sleep(800)
}

const hasLeaveButton = `Boolean([...document.querySelectorAll('button')].find((b) => b.innerText.includes('取消报名')))`

async function openActivity(cdp, id, expectText) {
  await cdp.send('Page.navigate', { url: `${WEB}?mock=0#/activity/${id}` })
  await waitFor(cdp, `document.body.innerText.includes(${JSON.stringify(expectText)})`, `活动 ${id} 渲染`)
  await sleep(900)
}

async function main() {
  await waitForPort()
  const target = await (
    await fetch(`http://127.0.0.1:${PORT}/json/new?${encodeURIComponent('about:blank')}`, { method: 'PUT' })
  ).json()
  ws = await connect(target.webSocketDebuggerUrl)
  const cdp = client(ws)
  await cdp.send('Page.enable')
  await cdp.send('Runtime.enable')
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: WIDTH,
    height: HEIGHT,
    deviceScaleFactor: SCALE,
    mobile: true,
  })

  await uiLogin(cdp, 'demo_lisi')

  // 1. 已结束活动：不应出现「取消报名」
  await openActivity(cdp, FINISHED_ID, '我的参与状态')
  const finishedHas = await evaluate(cdp, hasLeaveButton)
  await shot(cdp, 'issue39-01-finished-no-cancel.png')
  record('已结束活动隐藏「取消报名」', finishedHas === false, `按钮存在=${finishedHas}`)

  // 2. 未开始且已报名：仍应出现「取消报名」
  await openActivity(cdp, UPCOMING_ID, '我的参与状态')
  const upcomingHas = await evaluate(cdp, hasLeaveButton)
  await shot(cdp, 'issue39-02-upcoming-has-cancel.png')
  record('未开始活动保留「取消报名」', upcomingHas === true, `按钮存在=${upcomingHas}`)

  const failed = results.filter((r) => !r.ok)
  console.log(`\n结果：${results.length - failed.length}/${results.length} 通过`)
  process.exitCode = failed.length ? 1 : 0
  try {
    ws.close()
  } catch {
    /* ignore */
  }
  process.exit(process.exitCode)
}

main().catch((err) => {
  console.error('走查失败：', err.message)
  process.exit(1)
})