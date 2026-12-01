/**
 * Beta Sprint 真实后端自动化截图脚本（9 张高清 PNG 证据）
 * ---------------------------------------------------------------------------
 * 沿用 tools/shot7.mjs 与 tools/e2e.mjs 的无头 Edge CDP 模式，连接真实 FastAPI（?mock=0），
 * 使用 seed_demo.py 初始化的 demo_lisi / demo_org 账号自动采集 9 张 Beta 功能截图：
 *   01-beta-discover-reminders.png
 *   02-beta-nlp-match.png
 *   03-beta-activities-search.png
 *   04-beta-activity-new.png
 *   05-beta-me-stats-credit.png
 *   06-beta-manage-reminders.png
 *   07-beta-checkin-page.png
 *   08-beta-attendance-manage.png
 *   09-beta-swagger-docs.png
 *
 * 用法：
 *   node tools/shot_beta.mjs --out=../../assignment6/evidence/shots --api=http://127.0.0.1:8000 --web=http://127.0.0.1:5178
 */

import { spawn } from 'node:child_process'
import { mkdirSync, statSync, writeFileSync } from 'node:fs'
import { join as pjoin, resolve as presolve } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'
import { fileURLToPath } from 'node:url'

const args = Object.fromEntries(
  process.argv.slice(2).map((a) => {
    const [k, ...v] = a.replace(/^--/, '').split('=')
    return [k, v.join('=')]
  })
)

const DEFAULT_OUT = fileURLToPath(new URL('../../../assignment6/evidence/shots', import.meta.url))
const OUT = args.out ? presolve(args.out) : DEFAULT_OUT
const API = String(args.api ?? 'http://127.0.0.1:8000').replace(/\/+$/, '')
const WEB_ROOT = String(args.web ?? 'http://127.0.0.1:5178').replace(/\/+$/, '')
const WEB_APP = WEB_ROOT.endsWith('/frontend') ? `${WEB_ROOT}/` : `${WEB_ROOT}/frontend/`
const PWD = args.password ?? 'demo123456'

const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe'
const PORT = 9500 + Math.floor(Math.random() * 200)
const profileDir = `${process.env.TEMP ?? '.'}\\edge-shot-beta-${PORT}`

mkdirSync(OUT, { recursive: true })

/* ------------------------------------------------------------------------ */
/* HTTP 助手（登录 demo 账号 & 获取真实活动 ID）                             */
/* ------------------------------------------------------------------------ */
async function apiReq(method, path, { token, body } = {}) {
  const res = await fetch(`${API}${path}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  const text = await res.text()
  let parsed = text
  try {
    parsed = JSON.parse(text)
  } catch {
    /* keep raw text */
  }
  return { status: res.status, body: parsed }
}

async function loginDemo(username) {
  const r = await apiReq('POST', '/auth/login', { body: { username, password: PWD } })
  if (r.status !== 200 || !r.body?.access_token) {
    throw new Error(`登录 ${username} 失败（HTTP ${r.status}）：${JSON.stringify(r.body)}`)
  }
  return r.body.access_token
}

/* ------------------------------------------------------------------------ */
/* CDP 底座（复用 tools/shot7.mjs / tools/e2e.mjs 写法）                      */
/* ------------------------------------------------------------------------ */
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
  const events = []
  socket.addEventListener('message', (ev) => {
    const msg = JSON.parse(ev.data)
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id)
      pending.delete(msg.id)
      if (msg.error) reject(new Error(msg.error.message))
      else resolve(msg.result)
    } else if (msg.method) {
      events.push(msg)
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
    events,
  }
}

async function waitForPort() {
  for (let i = 0; i < 200; i += 1) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/version`)
      if (res.ok) return await res.json()
    } catch {
      /* 浏览器尚未就绪 */
    }
    await sleep(150)
  }
  throw new Error('无头浏览器端口始终未打开')
}

async function evaluate(cdp, expression) {
  const res = await cdp.send('Runtime.evaluate', {
    expression,
    returnByValue: true,
    awaitPromise: true,
  })
  if (res.exceptionDetails) {
    throw new Error(res.exceptionDetails.text ?? '页面脚本报错')
  }
  return res.result?.value
}

async function waitFor(cdp, expression, label, timeoutMs = 15000) {
  const t0 = Date.now()
  while (Date.now() - t0 < timeoutMs) {
    try {
      if (await evaluate(cdp, expression)) return true
    } catch {
      /* 页面切换中，继续等待 */
    }
    await sleep(250)
  }
  console.warn(`警告：等待超时 (${label})，将继续截图`)
  return false
}

async function setViewport(cdp, width, height, mobile = true, scale = 2) {
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width,
    height,
    deviceScaleFactor: scale,
    mobile,
  })
}

async function openWithToken(cdp, token, hash) {
  await cdp.send('Page.navigate', { url: `${WEB_APP}?mock=0` })
  await sleep(900)
  await evaluate(cdp, `localStorage.setItem('sportmate.token', ${JSON.stringify(token)})`)
  await cdp.send('Page.navigate', { url: 'about:blank' })
  await sleep(300)
  await cdp.send('Page.navigate', { url: `${WEB_APP}?mock=0${hash}` })
  await sleep(1200)
  await waitFor(
    cdp,
    `Boolean(document.querySelector('.sm-main')) && !document.querySelector('.sm-skel')`,
    hash
  )
  await sleep(600)
}

async function gotoHash(cdp, hash) {
  await evaluate(cdp, `location.hash = ${JSON.stringify(hash)}`)
  await sleep(800)
  await waitFor(
    cdp,
    `Boolean(document.querySelector('.sm-main')) && !document.querySelector('.sm-skel')`,
    hash
  )
  await sleep(500)
}

async function saveShot(cdp, filename) {
  const shot = await cdp.send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: false,
  })
  const full = pjoin(OUT, filename)
  writeFileSync(full, Buffer.from(shot.data, 'base64'))
  const bytes = statSync(full).size
  console.log(`✓ ${filename} (${Math.round(bytes / 1024)} KB)`)
  return full
}

/* ------------------------------------------------------------------------ */
/* 主流程                                                                    */
/* ------------------------------------------------------------------------ */
async function main() {
  console.log(`Beta 截图开始 | API=${API} | WEB=${WEB_APP} | OUT=${OUT}`)

  const [lisiToken, orgToken] = await Promise.all([loginDemo('demo_lisi'), loginDemo('demo_org')])
  const [lisiMine, orgMine, allActs] = await Promise.all([
    apiReq('GET', '/activities/mine', { token: lisiToken }),
    apiReq('GET', '/activities/mine', { token: orgToken }),
    apiReq('GET', '/activities?limit=10'),
  ])

  const fallbackId = allActs.body?.[0]?.id ?? 1
  const activeStatuses = new Set(['open', 'full', 'ongoing'])
  const lisiJoinedList = lisiMine.body?.joined ?? []
  const orgList = orgMine.body?.organized ?? []
  const lisiCheckinId =
    lisiJoinedList.find((a) => activeStatuses.has(a.status))?.id ??
    lisiJoinedList[0]?.id ??
    lisiMine.body?.organized?.[0]?.id ??
    fallbackId
  const orgManageId =
    orgList.find((a) => activeStatuses.has(a.status) && (a.joined_count ?? 0) >= 2)?.id ??
    orgList.find((a) => activeStatuses.has(a.status))?.id ??
    orgList[0]?.id ??
    fallbackId
  console.log(`目标活动：demo_lisi 签到 id=${lisiCheckinId} | demo_org 考勤管理 id=${orgManageId}`)

  await waitForPort()
  const target = await (
    await fetch(`http://127.0.0.1:${PORT}/json/new?${encodeURIComponent('about:blank')}`, {
      method: 'PUT',
    })
  ).json()
  ws = await connect(target.webSocketDebuggerUrl)
  const cdp = client(ws)

  await cdp.send('Page.enable')
  await cdp.send('Runtime.enable')
  await setViewport(cdp, 390, 844, true, 2)

  // 01. 找局首页 + 站内提醒（demo_lisi）
  await openWithToken(cdp, lisiToken, '#/discover')
  await saveShot(cdp, '01-beta-discover-reminders.png')

  // 02. 一句话 NLP 时间解析 + 推荐理由
  await evaluate(
    cdp,
    `(() => {
       const inp = document.querySelector('input[name="sentence"]');
       if (inp) inp.value = '这周末羽毛球，水平一般';
       const btn = document.querySelector('[data-action="match"]');
       if (btn) btn.click();
     })()`
  )
  await waitFor(
    cdp,
    `document.body.innerText.includes('为你找到') || document.body.innerText.includes('已识别')`,
    'NLP 匹配结果'
  )
  await sleep(600)
  await evaluate(
    cdp,
    `(() => {
       const nlp = document.querySelector('.sm-nlp');
       if (nlp) nlp.scrollIntoView({ block: 'start' });
     })()`
  )
  await sleep(300)
  await saveShot(cdp, '02-beta-nlp-match.png')

  // 03. 活动列表 + 关键词搜索 + Emoji 芯片（DEF-05 修复验证）
  await gotoHash(cdp, '#/activities')
  await evaluate(
    cdp,
    `(() => {
       const inp = document.querySelector('input[name="q"]');
       if (inp) inp.value = '篮球';
       const form = document.querySelector('form[data-action="search"]');
       if (form) form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
     })()`
  )
  await sleep(1000)
  await waitFor(cdp, `!document.querySelector('.sm-skel')`, '关键词搜索结果')
  await sleep(400)
  await saveShot(cdp, '03-beta-activities-search.png')

  // 04. 发起活动页（运动项目下拉 Emoji）
  await gotoHash(cdp, '#/activity-new')
  await saveShot(cdp, '04-beta-activity-new.png')

  // 05. 我的页面：运动统计 + 信用分变动记录
  await gotoHash(cdp, '#/me')
  await waitFor(
    cdp,
    `document.body.innerText.includes('我的运动统计') || document.body.innerText.includes('信用分变动记录')`,
    '我的统计与信用日志'
  )
  await sleep(500)
  await evaluate(
    cdp,
    `(() => {
       const credit = document.querySelector('.sm-credit');
       if (credit) credit.scrollIntoView({ block: 'start' });
     })()`
  )
  await sleep(300)
  await saveShot(cdp, '05-beta-me-stats-credit.png')

  // 06. 我的局 + 顶部提醒（切换到「我报名的」展示报名活动与提醒）
  await gotoHash(cdp, '#/manage')
  await evaluate(
    cdp,
    `(() => {
       const btn = document.querySelector('[data-action="tab"][data-value="joined"]');
       if (btn) btn.click();
     })()`
  )
  await sleep(500)
  await saveShot(cdp, '06-beta-manage-reminders.png')

  // 07. 签到页（demo_lisi）
  await gotoHash(cdp, `#/checkin/${lisiCheckinId}`)
  await saveShot(cdp, '07-beta-checkin-page.png')

  // 08. 发起人考勤管理页（切换 demo_org）
  await openWithToken(cdp, orgToken, `#/activity-manage/${orgManageId}`)
  await saveShot(cdp, '08-beta-attendance-manage.png')

  // 09. Swagger / OpenAPI 接口文档（桌面视口 1280x800）
  await setViewport(cdp, 1280, 800, false, 2)
  await cdp.send('Page.navigate', { url: `${API}/docs` })
  await waitFor(cdp, `Boolean(document.querySelector('.swagger-ui .opblock'))`, 'Swagger UI', 20000)
  await sleep(800)
  await saveShot(cdp, '09-beta-swagger-docs.png')

  const runtimeErrors = cdp.events
    .filter((e) => e.method === 'Runtime.exceptionThrown')
    .map((e) => e.params.exceptionDetails?.text ?? '')
    .filter(Boolean)
  if (runtimeErrors.length) {
    console.warn(`页面运行异常：${runtimeErrors.join(' | ')}`)
  }
  console.log('全部 9 张 Beta 截图已完成。')
}

try {
  await main()
} catch (err) {
  console.error(`截图失败：${err.message}`)
  process.exitCode = 1
} finally {
  try {
    ws?.close()
  } catch {
    /* ignore */
  }
  edge.kill()
}
