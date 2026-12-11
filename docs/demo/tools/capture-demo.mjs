/**
 * 演示素材抓图器（零依赖：CDP + 本机 Edge 无头浏览器）
 * ---------------------------------------------------------------------------
 * 用途：把 SportsBuddy 前端按"演示剧本"走一遍，逐帧截图，供 Beta 冲刺日志、
 *       PM Report 的「最新项目演示」、答辩 PPT 使用。
 *
 * 前置：静态服务已起
 *   cd src/frontend && node tools/server.mjs 5178
 *
 * 三种剧本：
 *   --set=live-flow   公网后端跑完整用户旅程（推荐，用于博客/PPT 主演示）
 *   --set=def10       DEF-10 前后对照（已结束 / 已开始 / 未开始 三种状态）
 *   --set=mock-flow   离线示意数据补拍（签到、考勤管理等 mock 才有数据的页面）
 *
 * DEF-10 的「修复前」怎么来：加 --revert-leave-guard，脚本会临时把
 * activity.js 里那条状态判断回退成"无条件渲染"，抓完立刻还原。
 * 这是可控、可复现的对比手段，输出文件名自动带 before- 前缀，避免和真机截图混淆。
 *
 * 例：
 *   node capture-demo.mjs --set=live-flow --mock=0 --user=demo_lisi --pwd=demo123456 \
 *        --finished=1 --joinable=2 --out=out/live-flow
 *   node capture-demo.mjs --set=def10 --mock=0 --user=demo_lisi --pwd=demo123456 \
 *        --finished=1 --joinable=2 --out=out/def10
 *   node capture-demo.mjs --set=def10 --mock=0 --revert-leave-guard --user=demo_lisi \
 *        --pwd=demo123456 --finished=1 --joinable=2 --out=out/def10-before
 */

import { spawn } from 'node:child_process'
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { join as pjoin, resolve as presolve } from 'node:path'

/* ---------------- 参数 ---------------- */
const argv = process.argv.slice(2)
const arg = (k, d) => argv.find((a) => a.startsWith(`--${k}=`))?.slice(k.length + 3) ?? d
const has = (k) => argv.includes(`--${k}`)

const OUT = presolve(arg('out', './out'))
const SET = arg('set', 'live-flow')
const MOCK = arg('mock', '0')
const W = Number(arg('w', 390))
const H = Number(arg('h', 844))
const SCALE = Number(arg('scale', 2))
const BASE = arg('base', 'http://127.0.0.1:5178/frontend/')
const API = arg('api', '')
const USER = arg('user', 'demo_lisi')
const PWD = arg('pwd', 'demo123456')
const FINISHED = Number(arg('finished', 1))
const JOINABLE = Number(arg('joinable', 2))
const ONGOING = Number(arg('ongoing', 109)) // 仅 mock 数据里有"进行中"的活动
const EDGE =
  process.env.EDGE_PATH ?? 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe'

mkdirSync(OUT, { recursive: true })

const LOG = pjoin(OUT, 'capture.log')
function log(msg) {
  const line = `[${new Date().toISOString().slice(11, 19)}] ${msg}`
  appendFileSync(LOG, `${line}\n`, 'utf8')
  try {
    process.stdout.write(`${line}\n`)
  } catch {
    /* 管道被关掉时忽略 */
  }
}

/* ---------------- DEF-10 guard 回退（可选） ---------------- */
const ACTIVITY_JS = presolve(arg('activity-js', './activity.js'))
const GUARD_OK =
  '        (d.status === ACT_STATUS.OPEN || d.status === ACT_STATUS.FULL) &&\n' +
  '        !hasStarted(d.start_time)'
const GUARD_BAD = '        true /* 修复前：无条件渲染 */'
let reverted = false

if (has('revert-leave-guard')) {
  const src = readFileSync(ACTIVITY_JS, 'utf8')
  if (!src.includes(GUARD_OK)) throw new Error(`找不到 DEF-10 guard：${ACTIVITY_JS}`)
  writeFileSync(ACTIVITY_JS, src.replace(GUARD_OK, GUARD_BAD), 'utf8')
  reverted = true
  log('[def10] 已临时回退 guard → 修复前状态')
}
function restoreGuard() {
  if (!reverted) return
  const src = readFileSync(ACTIVITY_JS, 'utf8')
  writeFileSync(ACTIVITY_JS, src.replace(GUARD_BAD, GUARD_OK), 'utf8')
  reverted = false
  log('[def10] guard 已还原')
}

/* ---------------- 浏览器 ---------------- */
const PORT = 9500 + Math.floor(Math.random() * 300)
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
    `--user-data-dir=${process.env.TEMP ?? '.'}\\edge-demo-${PORT}`,
    '--window-size=1280,1000',
    'about:blank',
  ],
  { stdio: 'ignore', detached: true }
)
edge.unref()

function connect(urlWs) {
  return new Promise((resolve, reject) => {
    const socket = new WebSocket(urlWs)
    const timer = setTimeout(() => reject(new Error('连接 CDP 超时')), 15000)
    socket.addEventListener('open', () => {
      clearTimeout(timer)
      resolve(socket)
    })
    socket.addEventListener('error', () => reject(new Error('连接 CDP 失败')))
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
  for (let i = 0; i < 300; i += 1) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/version`)
      if (res.ok) return await res.json()
    } catch {
      /* 还在起 */
    }
    await sleep(150)
  }
  throw new Error('Edge 调试端口没打开')
}

let cdp
const shots = []

async function evaluate(expression) {
  const res = await cdp.send('Runtime.evaluate', {
    expression,
    returnByValue: true,
    awaitPromise: true,
  })
  if (res.exceptionDetails) throw new Error(res.exceptionDetails.text ?? '页面脚本报错')
  return res.result.value
}

async function waitFor(expression, label, timeoutMs = 25000) {
  const t0 = Date.now()
  while (Date.now() - t0 < timeoutMs) {
    try {
      if (await evaluate(expression)) return true
    } catch {
      /* 页面还在导航 */
    }
    await sleep(250)
  }
  throw new Error(`等待超时：${label}`)
}

const textIn = (t) => `document.body.innerText.includes(${JSON.stringify(t)})`

function urlOf(hash) {
  const q = API ? `?mock=${MOCK}&api=${encodeURIComponent(API)}` : `?mock=${MOCK}`
  return `${BASE}${q}${hash}`
}

async function goto(hash, expect) {
  await cdp.send('Page.navigate', { url: urlOf(hash) })
  if (expect) await waitFor(textIn(expect), `文本「${expect}」`)
  await sleep(800)
}

/** 按文字点按钮：只找 button（否则会误点包含该文字的整个弹层容器）。 */
async function clickText(labelText) {
  const ok = await evaluate(`(() => {
    const hits = [...document.querySelectorAll('button')]
      .filter((b) => (b.innerText || '').trim().includes(${JSON.stringify(labelText)}))
      .filter((b) => b.offsetParent !== null)
    const el = hits[hits.length - 1]
    if (!el) return false
    el.click()
    return true
  })()`)
  if (!ok) throw new Error(`点不到按钮：${labelText}`)
  await sleep(700)
}

async function click(action) {
  const ok = await evaluate(`(() => {
    const el = document.querySelector('[data-action="${action}"]')
    if (!el) return false
    el.click()
    return true
  })()`)
  if (!ok) throw new Error(`点不到：${action}`)
  await sleep(700)
}

/** 等骨架屏消失、正文有内容（避免截到 loading 占位）。 */
async function waitLoaded(minChars = 30) {
  await waitFor(
    `document.querySelectorAll('.sm-skeleton').length === 0 && document.body.innerText.trim().length > ${minChars}`,
    '页面加载完成'
  )
  await sleep(500)
}

async function shot(name) {
  const png = await cdp.send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: false,
    fromSurface: true,
  })
  writeFileSync(pjoin(OUT, `${name}.png`), Buffer.from(png.data, 'base64'))
  shots.push(name)
  log(`  截图 ${name}.png`)
}

async function fill(selector, value) {
  await evaluate(`(() => {
    const el = document.querySelector(${JSON.stringify(selector)})
    if (!el) return false
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set
    setter.call(el, ${JSON.stringify(value)})
    el.dispatchEvent(new Event('input', { bubbles: true }))
    return true
  })()`)
}

async function login() {
  await goto('#/login', '动搭 SportMate')
  await fill('input[name=username]', USER)
  await fill('input[name=password]', PWD)
  await evaluate(`document.querySelector('form[data-action="submit"]').requestSubmit()`)
  await waitFor(`location.hash.includes('discover')`, '登录后进入找局首页')
  await sleep(1500)
  const who = await evaluate(`document.body.innerText.slice(0, 40)`)
  log(`  已登录 ${USER}（首屏：${String(who).replace(/\s+/g, ' ').slice(0, 24)}…）`)
}

const hasLeave = `Boolean([...document.querySelectorAll('button')].find((b) => b.innerText.trim() === '取消报名'))`

/** 记录关键元素在 CSS 像素下的位置，供后期加高亮框（截图是 2 倍图，用时要乘 SCALE）。 */
const RECTS_JS = `(() => {
  const one = (el) => {
    if (!el) return null
    const b = el.getBoundingClientRect()
    return { x: b.x, y: b.y, w: b.width, h: b.height }
  }
  const leave = [...document.querySelectorAll('button')].find((b) => b.innerText.trim() === '取消报名') || null
  const head = [...document.querySelectorAll('h3')].find((h) => h.innerText.includes('我的参与状态')) || null
  const card = head ? head.closest('section') : null
  const tag = [...document.querySelectorAll('.sm-tag,.sm-badge,span')].find((s) => /已结束|进行中|可报名/.test(s.innerText || '')) || null
  return JSON.stringify({ leave: one(leave), card: one(card), status: one(tag), viewport: { w: innerWidth, h: innerHeight } })
})()`

async function recordRects(name) {
  const raw = await evaluate(RECTS_JS)
  writeFileSync(pjoin(OUT, `${name}.rects.json`), raw, 'utf8')
}

/* ---------------- 剧本：公网后端完整旅程 ---------------- */
async function setLiveFlow() {
  await login()

  await goto('#/discover', '找局')
  await shot('01-discover')

  // 用一句真能匹配到数据的话（公网后端里「周末羽毛球」有 2 场）
  await fill('input[name=sentence]', '周末羽毛球')
  await click('match')
  await waitFor(`document.body.innerText.includes('已识别') || document.body.innerText.includes('时间推给你')`, '一句话找局结果')
  await sleep(1200)
  await shot('02-sentence-match')

  await goto('#/activities', '活动列表')
  await waitLoaded()
  await shot('03-activities')

  await goto(`#/activity/${JOINABLE}`, '参与者')
  await waitLoaded()
  await shot('04-detail')

  const canJoin = await evaluate(`Boolean(document.querySelector('[data-action="open-join"]'))`)
  if (canJoin) {
    await click('open-join')
    await waitFor(textIn('确认报名'), '报名弹层')
    await shot('05-join-sheet')

    await clickText('确认报名')
    await waitFor(textIn('我的参与状态'), '报名后出现「我的参与状态」')
    // 报名成功后弹层不会自己关（join() 没清 state.sheet），像用户一样点空白处关掉
    const sheetOpen = await evaluate(`Boolean(document.querySelector('.sm-sheet'))`)
    if (sheetOpen) {
      await evaluate(`(() => {
        const el = document.querySelector('.sm-sheet [data-action="close-layer"]')
        if (el) el.click()
        return true
      })()`)
      await waitFor(`document.querySelectorAll('.sm-sheet').length === 0`, '报名弹层关闭')
    }
  } else {
    log('   [提示] 该活动已报名，跳过报名步骤（换 --joinable= 另一场活动）')
  }
  await waitLoaded()
  await shot('06-joined')

  await goto(`#/activity/${FINISHED}`, '已结束')
  await waitLoaded()
  await shot('07-finished-detail')

  await goto(`#/review/${FINISHED}`, '评价')
  await shot('08-review')

  await goto('#/manage', '我的局')
  await waitLoaded()
  await clickText('我报名的')
  await waitLoaded()
  await shot('09-my-activities')

  await goto('#/notifications', '通知')
  await shot('10-notifications')

  await goto('#/me', '我的')
  await shot('11-me')

  await goto('#/user/1', '张三')
  await shot('12-user-page')
}

/* ---------------- 剧本：离线数据补拍 ---------------- */
async function setMockFlow() {
  await login()

  await goto(`#/checkin/${ONGOING}`, '签到')
  await shot('20-checkin')
  if (await evaluate(`Boolean(document.querySelector('input[name=code]'))`)) {
    await fill('input[name=code]', '5521')
    await sleep(300)
    await shot('21-checkin-filled')
    await evaluate(`document.querySelector('form[data-action="code"]').requestSubmit()`)
    await sleep(1800)
    await shot('22-checked-in')
  }

  // 考勤管理：发起人是 linhao 的那场（mock 里 107），否则会提示"只有发起人可以进入"
  await goto('#/activity-manage/107', '管理活动')
  await waitLoaded()
  await shot('23-manage-attendance')

  await goto('#/activity-new', '发起活动')
  await shot('24-activity-new')

  // 评价页：离线数据里 107 那场已结束且本人没评过，画面有内容
  await goto('#/review/107', '评价')
  await waitLoaded()
  await shot('26-review')

  await goto(`#/activity/${ONGOING}`, '我的参与状态')
  await shot('25-ongoing-no-cancel')
}

/* ---------------- 剧本：DEF-10 前后对照 ---------------- */
async function setDef10() {
  await login()
  const prefix = has('revert-leave-guard') ? 'before-' : ''

  // 1) 未开始 + 已报名：必须保留「取消报名」（对照，证明没误伤）
  await goto(`#/activity/${JOINABLE}`, '活动详情')
  if (await evaluate(`Boolean(document.querySelector('[data-action="open-join"]'))`)) {
    await click('open-join')
    await waitFor(textIn('确认报名'), '报名弹层')
    await clickText('确认报名')
    await sleep(2000)
  }
  await goto(`#/activity/${JOINABLE}`, '我的参与状态')
  const upcomingHas = await evaluate(hasLeave)
  await recordRects(`${prefix}def10-upcoming-has-cancel`)
  await shot(`${prefix}def10-upcoming-has-cancel`)
  log(`   未开始(已报名) 有「取消报名」= ${upcomingHas}`)
  if (upcomingHas) {
    await click('open-leave')
    await waitFor(textIn('再想想'), '取消报名弹层')
    await recordRects(`${prefix}def10-leave-sheet`)
    await shot(`${prefix}def10-leave-sheet`)
    await clickText('再想想')
  }

  // 2) 已结束：不应出现「取消报名」
  await goto(`#/activity/${FINISHED}`, '活动详情')
  const finishedHas = await evaluate(hasLeave)
  await recordRects(`${prefix}def10-finished-no-cancel`)
  await shot(`${prefix}def10-finished-no-cancel`)
  log(`   已结束 有「取消报名」= ${finishedHas}`)

  // 3) 已开始（仅离线数据里有一场进行中的活动）
  let ongoingHas = null
  if (MOCK === '1') {
    await goto(`#/activity/${ONGOING}`, '我的参与状态')
    ongoingHas = await evaluate(hasLeave)
    await recordRects(`${prefix}def10-ongoing-no-cancel`)
    await shot(`${prefix}def10-ongoing-no-cancel`)
    log(`   已开始 有「取消报名」= ${ongoingHas}`)
  }

  const summary = {
    capturedAt: new Date().toISOString(),
    backend: MOCK === '1' ? 'mock' : API || 'index.html 默认公网后端',
    mode: prefix ? 'guard-reverted(修复前)' : 'current(修复后)',
    hasLeaveButton: { upcomingJoined: upcomingHas, finished: finishedHas, ongoing: ongoingHas },
  }
  writeFileSync(pjoin(OUT, `${prefix}def10-check.json`), JSON.stringify(summary, null, 2), 'utf8')
  log(`   断言 ${JSON.stringify(summary.hasLeaveButton)}`)

  const expectAfter = !prefix
  const ok = upcomingHas === true && finishedHas === false && (ongoingHas === null || ongoingHas === false)
  const okBefore = upcomingHas === true && finishedHas === true
  if ((expectAfter && !ok) || (!expectAfter && !okBefore)) {
    throw new Error(`DEF-10 断言不符合预期（${prefix ? '修复前' : '修复后'}）`)
  }
}

/* ---------------- 主流程 ---------------- */
async function main() {
  await waitForPort()
  const target = await (
    await fetch(`http://127.0.0.1:${PORT}/json/new?${encodeURIComponent('about:blank')}`, {
      method: 'PUT',
    })
  ).json()
  const ws = await connect(target.webSocketDebuggerUrl)
  cdp = client(ws)
  await cdp.send('Page.enable')
  await cdp.send('Runtime.enable')
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: W,
    height: H,
    deviceScaleFactor: SCALE,
    mobile: true,
  })

  if (SET === 'live-flow') await setLiveFlow()
  else if (SET === 'mock-flow') await setMockFlow()
  else if (SET === 'def10') await setDef10()
  else throw new Error(`未知 --set=${SET}`)

  writeFileSync(
    pjoin(OUT, 'manifest.json'),
    JSON.stringify({ set: SET, mock: MOCK, backend: API || 'default', size: [W, H, SCALE], shots }, null, 2),
    'utf8'
  )
  log(`完成：${shots.length} 张 → ${OUT}`)
  try {
    ws.close()
  } catch {
    /* ignore */
  }
  process.exit(0)
}

main().catch((err) => {
  log(`抓图失败：${err.message}`)
  restoreGuard()
  process.exit(1)
})

process.on('exit', restoreGuard)
