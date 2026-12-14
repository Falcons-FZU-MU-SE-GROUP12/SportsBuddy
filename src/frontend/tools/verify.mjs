/**
 * 自检脚本（不需要浏览器）
 * ---------------------------------------------------------------------------
 * 界面的正确性用"程序化校验"兜底，不依赖肉眼。校验五件事：
 *
 *   A. 19 个接口全覆盖：逐一调用 api.*，确认 mock 路由真的能响应，且状态码符合预期；
 *   B. 业务规则符合文档：重复报名 409、信用分不足 403、签到码错 403、
 *      超范围 403、临期取消 is_late_cancel、创建活动不含 checkin_code（需二次查询）
 *   C. 每个页面的 view() 能渲染出结构完整的 HTML：标签配平、无 undefined/NaN、
 *      所有 data-action 都有对应处理函数
 *   D. 时区与格式化：UTC 串按本地时间显示（不出现差 8 小时）
 *   E. 一句话找局的中英文解析
 *   F. Issue #5 个人主页验收：昵称 / 信用分 / 完成与爽约次数 / 评价人昵称补全
 *   G. Issue #7 活动列表验收：分页游标 / 去重 / 筛选组合 / 空态 / 时间窗口 / 320px 护栏
 *
 * 运行： node tools/verify.mjs
 */

import { installBrowserStub, enableHashEvents } from './browser-stub.mjs'

installBrowserStub({ useMock: true })
const hashStore = enableHashEvents()

let pass = 0
let fail = 0
const failures = []

function ok(name, extra = '') {
  pass += 1
  console.log(`  \x1b[32m✓\x1b[0m ${name}${extra ? ` \x1b[90m${extra}\x1b[0m` : ''}`)
}

function bad(name, detail) {
  fail += 1
  failures.push({ name, detail })
  console.log(`  \x1b[31m✗\x1b[0m ${name}\n      \x1b[31m${detail}\x1b[0m`)
}

function check(name, cond, detail = '') {
  if (cond) ok(name)
  else bad(name, detail || '断言不成立')
}

function section(title) {
  console.log(`\n\x1b[1m\x1b[36m${title}\x1b[0m`)
}

/* ===================================================================== */
/* 载入应用模块                                                          */
/* ===================================================================== */

const apiMod = await import('../frontend/src/api/index.js')
const { api, ApiError, tokenStore } = apiMod
const { store, setSession, loadSports, TABS } = await import('../frontend/src/store.js')
const { db, resetMock, parseSentence } = await import('../frontend/src/api/mock.js')
const fmt = await import('../frontend/src/shared/format.js')
const { ME_ID } = await import('../frontend/src/fixtures/index.js')

/* ===================================================================== */
/* A. 19 个接口全覆盖                                                    */
/* ===================================================================== */

section('A. 接口清单覆盖（19 个）')

resetMock()
store.sports = []
await loadSports()

// 先登录，后续需要鉴权的接口才有 token
const login = await api.login('linhao', 'secret123')
check('POST /auth/login 返回 access_token', Boolean(login.access_token), JSON.stringify(login))
tokenStore.set(login.access_token)

const endpoints = [
  ['POST /auth/register', () => api.register({ username: `t_${Date.now()}`, password: 'secret123', nickname: '测试号', campus: '旗山校区', skill_level: 'beginner', favorite_sports: ['篮球'] })],
  ['POST /auth/login', async () => (await api.login('linhao', 'secret123'))],
  ['GET /me', () => api.getMe()],
  ['PATCH /me', () => api.updateMe({ nickname: '林浩' })],
  ['GET /sports', () => api.getSports()],
  ['GET /health', () => api.getHealth()],
  ['GET /users/{id}', () => api.getUser(2)],
  ['GET /users/{id}/reviews', () => api.getUserReviews(ME_ID)],
  ['GET /activities', () => api.getActivities({ limit: 5 })],
  ['GET /activities/mine', () => api.getMyActivities()],
  ['GET /activities/{id}', () => api.getActivity(101, true)],
  ['POST /activities/{id}/join', () => api.joinActivity(105, '带我一个')],
  ['DELETE /activities/{id}/join', () => api.leaveActivity(105)],
  ['POST /activities/{id}/checkin', () => api.checkinWithCode(109, '5521')],
  ['POST /activities/{id}/attendance', () => api.recordAttendance(107, [1, 3, 8])],
  ['POST /activities/{id}/reviews', () => api.createReview(107, { reviewee_id: 3, score: 5, tags: ['准时'], comment: '好' })],
  ['GET /match', () => api.match({ sport: '篮球' })],
  ['GET /match/parse', () => api.matchBySentence('今晚想在旗山校区打篮球，新手可以吗')],
]

for (const [name, fn] of endpoints) {
  try {
    await fn()
    ok(name)
  } catch (err) {
    bad(name, `${err.name}: ${err.message}`)
  }
}

// 创建活动要单独测：它不是幂等的，且要验证"返回值不含签到码"
try {
  const created = await api.createActivity({
    title: '自检用活动',
    sport: '羽毛球',
    campus: '旗山校区',
    location: '体育馆 1 号场',
    start_time: new Date(Date.now() + 86400000).toISOString(),
    end_time: new Date(Date.now() + 86400000 + 3600000).toISOString(),
    skill_level: 'any',
    capacity: 4,
    fee: 0,
  })
  ok('POST /activities')
  check(
    'POST /activities 返回值不含 checkin_code（符合文档"坑 2"）',
    !('checkin_code' in created) || created.checkin_code === undefined,
    `实际返回字段：${Object.keys(created).join(',')}`
  )
  const detail = await api.getActivity(created.id, true)
  check('创建后再查详情才能拿到 checkin_code', detail.checkin_code != null, JSON.stringify(detail.checkin_code))
} catch (err) {
  bad('POST /activities', err.message)
}

// POST /auth/logout 会清残留 token，放最后测
try {
  await api.logout()
  ok('POST /auth/logout')
  check('logout 后本地 token 已清除', !tokenStore.has())
} catch (err) {
  bad('POST /auth/logout', err.message)
}

/* ===================================================================== */
/* B. 业务规则                                                           */
/* ===================================================================== */

section('B. 业务规则（对照《前端对接文档》）')

resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)

/** 断言某个调用抛出指定状态码。 */
async function expectStatus(name, fn, status, msgIncludes) {
  try {
    await fn()
    bad(name, `预期抛错（HTTP ${status}），但调用成功了`)
  } catch (err) {
    const isApi = err instanceof ApiError
    const statusOk = isApi && err.status === status
    const msgOk = !msgIncludes || (err.message || '').includes(msgIncludes)
    if (statusOk && msgOk) ok(name, `${status} · ${err.message}`)
    else
      bad(
        name,
        `预期 HTTP ${status}${msgIncludes ? ` 且包含「${msgIncludes}」` : ''}，实际 ${err.name} ${err.status ?? '-'} · ${err.message}`
      )
  }
}

// 重复报名 → 409（101 场已由 me 报名 == 需要先报名一次）
resetMock()
await api.joinActivity(101, '')
await expectStatus('重复报名返回 409「你已经报名过该活动」', () => api.joinActivity(101, ''), 409, '已经报名过')

// 满员 → 409
resetMock()
const full = await api.getActivity(103, true)
check('已满员活动 slots_left 为 0', full.slots_left === 0, `slots_left=${full.slots_left}`)
await expectStatus('满员活动报名返回 409「活动已满员」', () => api.joinActivity(103, ''), 409)

// 信用分不足 → 403（高飞 reliability_score = 58）
resetMock()
tokenStore.set('mock-token-8')
await expectStatus('信用分低于 60 报名返回 403', () => api.joinActivity(105, ''), 403, '低于 60')

// 签到码错误 → 403
resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
await expectStatus('签到码错误返回 403', () => api.checkinWithCode(109, '0000'), 403, '签到码错误')

// 定位超范围 → 403
await expectStatus(
  '定位超出 300 米返回 403',
  () => api.checkinWithLocation(109, 39.9042, 116.4074),
  403,
  '超出 300 米'
)

// 定位在范围内 → 成功
resetMock()
const pos = await api.checkinWithLocation(109, 26.1021, 119.2413)
check('定位在范围内签到成功', pos.success === true, JSON.stringify(pos))

// 临期取消 → is_late_cancel === true（101 场 6 小时后开始 → 不临期；这里造一个临期的）
resetMock()
const soon = db.activities.find((a) => a.id === 109) // -40 分钟开始 → 不适用
const lateOne = db.activities.find((a) => a.id === 101)
lateOne.start_time = new Date(Date.now() + 30 * 60000).toISOString().replace(/\.\d{3}Z$/, '')
await api.joinActivity(101, '')
const left = await api.leaveActivity(101)
check('距开始不足 2 小时取消 → is_late_cancel = true', left.is_late_cancel === true, JSON.stringify(left))
check('临期取消后信用分被扣 2 分', (await api.getMe()).reliability_score === 94, `实际 ${(await api.getMe()).reliability_score}`)

// 考勤：未勾选者记为爽约
resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
const att = await api.recordAttendance(107, [3, 8])
check('考勤返回 attended / no_show / score_changes 三个字段', 
  Array.isArray(att.attended) && Array.isArray(att.no_show) && typeof att.score_changes === 'object',
  JSON.stringify(att))
check('未勾选的人被记为爽约', att.no_show.length > 0, `no_show=${JSON.stringify(att.no_show)}`)

// 只有发起人能拿到签到码
resetMock()
tokenStore.set('mock-token-8') // 高飞，不是 101 的发起人
const other = await api.getActivity(101, true)
check('非发起人拿不到 checkin_code（返回 null）', other.checkin_code === null, JSON.stringify(other.checkin_code))

// 活动已开始不能报名（先确保 me 没在这个活动里，否则会先撞上"已报名"的 409）
resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
const regs = db.registrations
for (let i = regs.length - 1; i >= 0; i--) {
  if (regs[i].activity_id === 109 && regs[i].user_id === ME_ID) regs.splice(i, 1)
}
await expectStatus('进行中的活动报名返回 400', () => api.joinActivity(109, ''), 400, '已开始')

/* ===================================================================== */
/* C. 页面渲染与事件契约                                                 */
/* ===================================================================== */

section('C. 页面渲染与 data-action 契约')

/**
 * 轻量 HTML 结构检查：标签配平 + 明显异常内容。
 * 不追求完整的 HTML 解析，只抓"少个 </div>"这种最致命的问题。
 */
const VOID_TAGS = new Set(['input', 'br', 'hr', 'img', 'meta', 'link', 'source', 'circle', 'path', 'use'])

function checkHtml(pageName, html, actions) {
  const problems = []

  if (/undefined/.test(html)) problems.push('输出里出现 "undefined"')
  if (/NaN/.test(html)) problems.push('输出里出现 "NaN"')
  if (/\[object Object\]/.test(html)) problems.push('输出里出现 "[object Object]"')

  // 标签配平（忽略自闭合与 void 元素）
  const stack = []
  const re = /<(\/?)([a-zA-Z][a-zA-Z0-9-]*)([^>]*?)(\/?)>/g
  let m
  while ((m = re.exec(html))) {
    const [, closing, rawTag, attrs, selfClose] = m
    const tag = rawTag.toLowerCase()
    if (VOID_TAGS.has(tag) || selfClose === '/') continue
    if (!closing) {
      stack.push(tag)
    } else {
      const last = stack.pop()
      if (last !== tag) problems.push(`标签不配平：期望 </${last}>，实际 </${tag}>`)
    }
  }
  if (stack.length) problems.push(`标签未闭合：${stack.join(' > ')}`)

  // data-action 必须都有处理函数
  const used = new Set()
  for (const mm of html.matchAll(/data-action="([a-zA-Z0-9_-]+)"/g)) used.add(mm[1])
  const missing = [...used].filter((a) => typeof actions?.[a] !== 'function')
  if (missing.length) problems.push(`data-action 没有对应处理函数：${missing.join(', ')}`)

  if (problems.length) bad(`页面 ${pageName} 渲染检查`, problems.join('；'))
  else ok(`页面 ${pageName}`, `标签配平、无异常值、${used.size} 个 action 均有处理函数`)
}

/** 构造一个假的 action ctx。 */
function fakeCtx(el = { dataset: {}, closest: () => null }) {
  return {
    data: { ...(el.dataset ?? {}) },
    form: {},
    el,
    root: null,
    rerender: () => {},
  }
}

const pages = [
  { name: 'login', mod: '../frontend/src/pages/login.js', params: {} },
  { name: 'discover', mod: '../frontend/src/pages/discover.js', params: {} },
  { name: 'activities', mod: '../frontend/src/pages/activities.js', params: {} },
  { name: 'activity', mod: '../frontend/src/pages/activity.js', params: { id: '101' } },
  { name: 'activity-new', mod: '../frontend/src/pages/activity-new.js', params: {} },
  { name: 'activity-manage', mod: '../frontend/src/pages/activity-manage.js', params: { id: '101' } },
  { name: 'checkin', mod: '../frontend/src/pages/checkin.js', params: { id: '109' } },
  { name: 'review', mod: '../frontend/src/pages/review.js', params: { activityId: '107' } },
  { name: 'user', mod: '../frontend/src/pages/user.js', params: { id: '2' } },
  { name: 'manage', mod: '../frontend/src/pages/manage.js', params: {} },
  { name: 'me', mod: '../frontend/src/pages/me.js', params: {} },
]

// C-1 已登录状态
resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
setSession(await api.getMe())
store.sports = await api.getSports()

const rendered = {}
for (const p of pages) {
  try {
    const mod = await import(p.mod)
    const page = mod.create(p.params)
    if (typeof page.load === 'function') await page.load()
    const html = page.view()
    rendered[p.name] = { page, html }
    checkHtml(p.name, html, page.actions)
    if (typeof page.appBar === 'function') {
      const bar = page.appBar()
      if (/undefined|NaN/.test(bar)) bad(`页面 ${p.name} 顶栏`, '顶栏出现 undefined/NaN')
    }
  } catch (err) {
    bad(`页面 ${p.name}`, `渲染抛错：${err.message}\n${err.stack?.split('\n').slice(1, 3).join('\n')}`)
  }
}

// C-2 未登录状态（登录页守卫相关）
section('C-2 未登录时的页面（游客可浏览）')
setSession(null)
for (const name of ['discover', 'activities', 'me', 'activity', 'user']) {
  try {
    const p = pages.find((x) => x.name === name)
    const mod = await import(p.mod)
    const page = mod.create(p.params)
    if (typeof page.load === 'function') await page.load()
    checkHtml(`${name}（游客）`, page.view(), page.actions)
  } catch (err) {
    bad(`页面 ${name}（游客）`, `渲染抛错：${err.message}`)
  }
}

// C-3 逐个执行"纯本地"action，确认不会抛错
section('C-3 交互动作执行（本地状态类）')

const localActions = {
  login: [['mode', { value: 'register' }], ['mode', { value: 'login' }], ['pick-sport', { value: '篮球' }]],
  discover: [
    ['use-example', { text: '明早铜盘校区有跑步的吗' }],
    ['filter', { name: 'sport', value: '篮球' }],
    ['filter', { name: 'campus', value: '旗山校区' }],
    ['filter', { name: 'skill_level', value: 'beginner' }],
    ['clear-matches', {}],
  ],
  activities: [['filter', { name: 'status', value: '' }], ['filter', { name: 'date', value: 'today' }]],
  'activity-new': [
    ['dur', { min: '90' }],
    ['switch', { name: 'skill_level', value: 'beginner' }],
    ['switch', { name: 'gender_limit', value: 'female' }],
  ],
  'activity-manage': [['check-none', {}], ['check-all', {}]],
  manage: [['tab', { value: 'joined' }], ['tab', { value: 'organized' }]],
  me: [
    ['toggle-edit', {}],
    ['pick-sport', { value: '足球' }],
    ['switch', { name: 'skill_level', value: 'advanced' }],
    ['toggle-edit', {}],
  ],
  review: [['star', { user: '3', score: '5' }], ['tag', { user: '3', value: '准时' }]],
}

for (const [pageName, list] of Object.entries(localActions)) {
  const rec = rendered[pageName]
  if (!rec) {
    bad(`${pageName} 动作`, '页面未成功渲染，跳过')
    continue
  }
  for (const [action, data] of list) {
    try {
      const fn = rec.page.actions[action]
      if (typeof fn !== 'function') {
        bad(`${pageName}.${action}`, '没有这个 action')
        continue
      }
      await fn({
        data,
        form: {},
        el: { dataset: { ...data }, closest: () => null },
        rerender: () => {},
      })
      ok(`${pageName}.${action}()`)
    } catch (err) {
      bad(`${pageName}.${action}()`, `抛错：${err.message}`)
    }
  }
}

/* ===================================================================== */
/* D. 时区与格式化                                                       */
/* ===================================================================== */

section('D. 时区与格式化')

// 本机时区（实测为 China Standard Time = UTC+8）
const tzOffsetH = -new Date().getTimezoneOffset() / 60

const utc = '2026-10-12T06:14:07.169800'
const base = Date.UTC(2026, 9, 12, 6, 14, 7, 169)
const baseSec = Date.UTC(2026, 9, 12, 6, 14, 7) // 秒级串（无毫秒）
const d = fmt.parseServerTime(utc)
check(
  '不带时区的时间串按 UTC 解析',
  d && d.getTime() === base,
  `期望 ${base}，实际 ${d?.getTime()}`
)
check(
  '格式化后就是本地时间（本机 GMT+' + tzOffsetH + '）',
  fmt.fmtDateTime(utc) ===
    (() => {
      const l = new Date(base)
      const pad = (n) => String(n).padStart(2, '0')
      return `${l.getFullYear()}-${pad(l.getMonth() + 1)}-${pad(l.getDate())} ${pad(l.getHours())}:${pad(l.getMinutes())}`
    })(),
  `fmtDateTime 得到 ${fmt.fmtDateTime(utc)}`
)

// 关键回归：直接用 new Date(原始串) 会犯"少 8 小时"的经典 bug
const naive = new Date(utc)
if (tzOffsetH !== 0) {
  check(
    '确实避开了 new Date(原始串) 的时区偏差',
    naive.getTime() !== base,
    '如果这里相等，说明本机时区恰好是 UTC，该断言无意义'
  )
} else {
  ok('本机时区为 UTC，跳过偏差回归（无法体现差异）')
}

const withZ = fmt.parseServerTime('2026-10-12T06:14:07Z')
check('已经带 Z 的时间串不会被重复补 Z', withZ.getTime() === baseSec, `实际 ${withZ.getTime()}`)

const offset = fmt.parseServerTime('2026-10-12T14:14:07+08:00')
check(
  '带 +08:00 偏移的时间串解析成同一时刻',
  offset.getTime() === baseSec,
  `期望 ${baseSec}，实际 ${offset.getTime()}`
)

const offsetNoColon = fmt.parseServerTime('2026-10-12T14:14:07+0800')
check('带 +0800（无冒号）偏移也能识别', offsetNoColon.getTime() === baseSec, `实际 ${offsetNoColon.getTime()}`)

check(
  'localInputToUtc 把本地时间转成带 Z 的 UTC',
  fmt.localInputToUtc('2026-10-12T14:00').endsWith('Z'),
  fmt.localInputToUtc('2026-10-12T14:00')
)
check('feeText(0) = 免费', fmt.feeText(0) === '免费')
check('feeText(1500) = ¥15/人', fmt.feeText(1500) === '¥15/人', fmt.feeText(1500))
check('feeText(1550) = ¥15.50/人', fmt.feeText(1550) === '¥15.50/人', fmt.feeText(1550))
check('esc() 转义尖括号', fmt.esc('<b>x</b>') === '&lt;b&gt;x&lt;/b&gt;')
check('isLateCancelWindow 对 30 分钟后的活动为 true', fmt.isLateCancelWindow(new Date(Date.now() + 30 * 60000).toISOString()) === true)
check('isLateCancelWindow 对 5 小时后的活动为 false', fmt.isLateCancelWindow(new Date(Date.now() + 5 * 3600000).toISOString()) === false)
check('hasStarted 对过去时间为 true', fmt.hasStarted(new Date(Date.now() - 1000).toISOString()) === true)

/* ===================================================================== */
/* E. 一句话解析（与后端 /match/parse 对齐的规则抽取）                    */
/* ===================================================================== */

section('E. 一句话找局解析')

const cases = [
  ['今晚想在旗山校区打篮球，新手可以吗', { sport: '篮球', campus: '旗山校区', skill_level: 'beginner' }],
  ['明早铜盘校区有跑步的吗', { sport: '跑步', campus: '铜盘校区' }],
  ['这周末羽毛球，水平一般', { sport: '羽毛球', skill_level: 'intermediate' }],
  ['想找人打乒乓球', { sport: '乒乓球' }],
]
for (const [sentence, expect] of cases) {
  const got = parseSentence(sentence)
  const good = Object.entries(expect).every(([k, v]) => got[k] === v)
  check(`解析「${sentence}」`, good, `得到 ${JSON.stringify(got)}`)
}

const matchRes = await api.matchBySentence('今晚想在旗山校区打篮球，新手可以吗')
check('匹配结果含 query / count / items', 
  'query' in matchRes && 'count' in matchRes && Array.isArray(matchRes.items),
  JSON.stringify(Object.keys(matchRes)))
if (matchRes.items[0]) {
  const it = matchRes.items[0]
  check('结果项含 activity / score / reason', 
    it.activity && typeof it.score === 'number' && it.reason,
    JSON.stringify(Object.keys(it)))
  check('reason 含可渲染的推荐理由字段',
    ['sport', 'time', 'skill', 'campus', 'distance_km', 'slots_left'].every((k) => k in it.reason),
    JSON.stringify(it.reason))
  check('匹配结果按分数降序', matchRes.items.every((x, i, arr) => i === 0 || arr[i - 1].score >= x.score))
  check('已满员活动不出现在匹配结果里', matchRes.items.every((x) => x.activity.slots_left > 0))
}

/* ===================================================================== */
/* F. Issue #5 个人主页验收                                              */
/* ===================================================================== */

section('F. Issue #5 个人主页验收（昵称 / 信用分 / 完成与爽约次数）')

resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
const meProfile = await api.getMe()
setSession(meProfile)

const { withReviewers } = await import('../frontend/src/api/reviews.js')

/** 渲染一个页面模块并返回 HTML。 */
async function renderProfilePage(modPath, params = {}) {
  const mod = await import(modPath)
  const page = mod.create(params)
  if (typeof page.load === 'function') await page.load()
  return page.view()
}

const otherId = 2
const otherUser = await api.getUser(otherId)
const userHtml = await renderProfilePage('../frontend/src/pages/user.js', { id: String(otherId) })

check('他人主页渲染昵称', userHtml.includes(otherUser.nickname), otherUser.nickname)
check(
  '他人主页显示信用分',
  userHtml.includes('信用分') && userHtml.includes(`>${otherUser.reliability_score}<`),
  `信用分 ${otherUser.reliability_score}`
)
check(
  '他人主页显示完成次数',
  userHtml.includes('完成次数') && userHtml.includes(`>${otherUser.completed_count}<`),
  `完成次数 ${otherUser.completed_count}`
)
check(
  '他人主页显示爽约次数',
  userHtml.includes('爽约次数') && userHtml.includes(`>${otherUser.no_show_count}<`),
  `爽约次数 ${otherUser.no_show_count}`
)
check(
  '他人主页显示评价均分',
  otherUser.review_average == null || userHtml.includes(`${otherUser.review_average} 分`),
  `均分 ${otherUser.review_average}`
)

const meHtml = await renderProfilePage('../frontend/src/pages/me.js')
check('「我的」页渲染昵称', meHtml.includes(meProfile.nickname), meProfile.nickname)
check('「我的」页显示信用分', meHtml.includes(`>${meProfile.reliability_score}<`), `信用分 ${meProfile.reliability_score}`)
check(
  '「我的」页显示完成次数与爽约次数',
  meHtml.includes('完成次数') && meHtml.includes('爽约次数')
)
check(
  '「我的」页显示评价均分',
  meProfile.review_average == null || meHtml.includes(String(meProfile.review_average)),
  `均分 ${meProfile.review_average}`
)

// 真实后端的 ReviewOut 只有 reviewer_id（没有嵌套 reviewer），这里模拟那种结构
const reviewedId = (await api.getUserReviews(1)).length ? 1 : otherId
const rawReviews = await api.getUserReviews(reviewedId)
const stripped = rawReviews.map((r) => {
  const { reviewer, ...rest } = r
  return rest
})
const hydrated = await withReviewers(stripped)
check(
  '评价只有 reviewer_id 时能补出评价人昵称',
  hydrated.length > 0 && hydrated.every((r) => r.reviewer?.nickname),
  JSON.stringify(hydrated.map((r) => r.reviewer?.nickname ?? null))
)
check(
  '补全后的评价人昵称与用户资料一致',
  hydrated.every((r) => r.reviewer?.nickname === rawReviews.find((x) => x.id === r.id)?.reviewer?.nickname)
)

const degraded = await withReviewers([{ id: 9001, reviewer_id: 999999, score: 5, tags: [], comment: '', created_at: '' }])
check('补不到评价人时降级为 null，不抛错', degraded[0].reviewer === null, JSON.stringify(degraded[0].reviewer))

const { readFileSync } = await import('node:fs')
const cssText = readFileSync(new URL('../frontend/assets/css/app.css', import.meta.url), 'utf8')
check('样式里有 ≤420px 的窄屏适配规则', /@media\s*\(max-width:\s*420px\)/.test(cssText))

/* ===================================================================== */
/* G. Issue #7 活动列表与筛选                                             */
/* ===================================================================== */

section('G. Issue #7 活动列表 + 筛选验收（AC1 列表来自接口 / AC2 组合筛选 / AC3 空态 / AC4 320px）')

resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
setSession(await api.getMe())
store.sports = await api.getSports()

/**
 * 用一份完全可控的假数据替掉 GET /activities，这样可以精确断言
 * "发了什么查询参数" 和 "翻页游标算得对不对"，不受 fixtures 数量变化影响。
 */
const catalog = Array.from({ length: 12 }, (_, i) => {
  const day = 25 + Math.floor(i / 4)
  return {
    id: 900 + i,
    title: `自检活动 ${i + 1}`,
    sport: i % 2 ? '篮球' : '羽毛球',
    campus: i % 3 ? '旗山校区' : '铜盘校区',
    location: '体育馆 1 号场',
    start_time: `2026-11-${day}T02:00:00`,
    end_time: `2026-11-${day}T04:00:00`,
    skill_level: ['beginner', 'intermediate', 'any'][i % 3],
    status: 'open',
    capacity: 6,
    joined_count: i < 3 ? 6 : 2,
    slots_left: i < 3 ? 0 : 4, // 前 3 条满员：用来验证「只看还有空位」
    fee: 0,
    gender_limit: 'any',
    organizer: { id: 1, nickname: '林浩', reliability_score: 88 },
  }
})

const realGetActivities = api.getActivities
let lastQuery = null
let forceFullPage = false

/** 假后端：按真实后端的过滤语义实现（含"先分页后过滤"的 DEF-01 行为）。 */
function fakeList(query = {}) {
  lastQuery = { ...query }
  let list = catalog.slice()
  if (query.sport) list = list.filter((a) => a.sport === query.sport)
  if (query.campus) list = list.filter((a) => a.campus === query.campus)
  if (query.status) list = list.filter((a) => a.status === query.status)
  if (query.skill_level) {
    list = list.filter((a) => a.skill_level === query.skill_level || a.skill_level === 'any')
  }
  const offset = Number(query.offset ?? 0)
  const limit = Number(query.limit ?? 8)
  let page = list.slice(offset, offset + limit)
  // 后端 DEF-01：only_available 在分页之后才过滤。前端若还传这个参数就会踩坑，
  // 因此 G 段专门断言前端已经不再传它（改成前端过滤）。
  if (query.only_available) page = page.filter((a) => a.slots_left > 0)
  if (forceFullPage) page = catalog.slice(0, limit).map((a) => ({ ...a, slots_left: 0, joined_count: 6 }))
  // 模拟"同一活动在相邻两页重复出现"（按 start_time 排序 + offset 的经典问题）
  if (offset === 8) page = page.concat([catalog[0]])
  return page
}

api.getActivities = async (q = {}) => fakeList(q)

const { create: createListPage } = await import('../frontend/src/pages/activities.js')

async function openList() {
  const page = createListPage({})
  await page.load()
  return page
}

const countCards = (html) => (html.match(/data-action="open-activity"/g) ?? []).length

// AC1：列表来自接口，一页 8 条 + 还有更多（先关掉「只看还有空位」，看原始一页）
let listPage = await openList()
await listPage.actions['toggle-available'](fakeCtx())
let listHtml = listPage.view()
check('AC1 列表首屏来自接口且拿满一页', countCards(listHtml) === 8, `实际 ${countCards(listHtml)} 条`)
check('AC1 默认只查「可报名」状态', lastQuery?.status === 'open', JSON.stringify(lastQuery))
check('AC1 默认分页参数 limit=8 / offset=0', lastQuery?.limit === 8 && lastQuery?.offset === 0, JSON.stringify(lastQuery))
check('AC1 有更多数据时出现「加载更多」', listHtml.includes('加载更多'))
check(
  'AC1 不再把 only_available 甩给后端（规避 DEF-01 的提前截断）',
  !('only_available' in (lastQuery ?? {})),
  JSON.stringify(lastQuery)
)

// 翻页：offset 必须等于已取到的原始条数，且重复 id 只保留一条
await listPage.actions.more(fakeCtx())
const page2Html = listPage.view()
check('AC1 第二页 offset=8', lastQuery?.offset === 8, JSON.stringify(lastQuery))
check(
  'AC1 重复出现同一活动时按 id 去重',
  (page2Html.match(/data-action="open-activity" data-id="900"/g) ?? []).length === 1
)
check('AC1 12 条全部取完后显示「已经到底了」', page2Html.includes('已经到底了'), '第二页应无更多')

// AC2：筛选组合正确
listPage = await openList()
await listPage.actions.filter(fakeCtx({ dataset: { name: 'sport', value: '篮球' } }))
let html = listPage.view()
check('AC2 项目筛选生效（6 条篮球里 1 条已满员被隐藏）', countCards(html) === 5, `实际 ${countCards(html)} 条`)
check('AC2 项目参数进查询串', lastQuery?.sport === '篮球', JSON.stringify(lastQuery))

await listPage.actions.filter(fakeCtx({ dataset: { name: 'campus', value: '铜盘校区' } }))
html = listPage.view()
const both = countCards(html)
check('AC2 项目 + 校区两个条件同时生效', both === 2 && lastQuery?.sport === '篮球' && lastQuery?.campus === '铜盘校区',
  `实际 ${both} 条 / ${JSON.stringify(lastQuery)}`)

await listPage.actions.filter(fakeCtx({ dataset: { name: 'skill_level', value: 'beginner' } }))
html = listPage.view()
check(
  'AC2 三个条件叠加后结果仍正确（any 水平也算匹配）',
  countCards(html) === 2 && lastQuery?.skill_level === 'beginner',
  `实际 ${countCards(html)} 条 / ${JSON.stringify(lastQuery)}`
)

// AC2：重置筛选
await listPage.actions.reset(fakeCtx())
html = listPage.view()
check('AC2 重置后回到默认筛选', countCards(html) === 5 && lastQuery?.sport === undefined && lastQuery?.campus === undefined,
  JSON.stringify(lastQuery))

// 「只看还有空位」= 前端过滤，13 条里 3 条满员
listPage = await openList()
await listPage.actions['toggle-available'](fakeCtx())
html = listPage.view()
check('AC2 取消「只看还有空位」后满员活动也显示', countCards(html) === 8, `实际 ${countCards(html)} 条`)
await listPage.actions.more(fakeCtx())
check('AC2 未过滤时 12 条都可见', countCards(listPage.view()) === 12, `实际 ${countCards(listPage.view())} 条`)

listPage = await openList()
html = listPage.view()
check('AC2 默认勾选「只看还有空位」时满员活动被隐藏', countCards(html) === 5, `实际 ${countCards(html)} 条`)
check('AC2 隐藏发生在接口返回之后（一页 8 条里剩 5 条，但仍可继续翻页）', html.includes('加载更多'))

// 整页都满员时不能显示"没有符合条件的活动"
forceFullPage = true
listPage = createListPage({})
await listPage.load()
html = listPage.view()
check(
  'AC3 整页满员时给出「继续加载」提示而不是空态',
  html.includes('都已经满员') && !html.includes('没有符合条件的活动'),
  '满员整页被误判成空列表'
)
forceFullPage = false

// AC3：空态
listPage = await openList()
await listPage.actions.filter(fakeCtx({ dataset: { name: 'sport', value: '攀岩' } }))
html = listPage.view()
check('AC3 无结果时显示空态文案', html.includes('没有符合条件的活动'), '缺少空态')
check('AC3 空态提供「重置筛选」出口', html.includes('data-action="reset"'))

// 时间筛选：必须发 naive UTC（不带宽区后缀），且精确等于本地当天 0 点 / 24 点
listPage = await openList()
await listPage.actions.filter(fakeCtx({ dataset: { name: 'date', value: 'today' } }))
const qFrom = lastQuery?.date_from
const qTo = lastQuery?.date_to
check('AC2 时间筛选带上 date_from / date_to', Boolean(qFrom && qTo), JSON.stringify(lastQuery))
check(
  'AC2 时间参数是 naive UTC（不带 Z），与后端的 naive 存储对齐',
  Boolean(qFrom && qTo && !/Z$/.test(qFrom) && !/Z$/.test(qTo)),
  `${qFrom} ~ ${qTo}`
)
const midnight = new Date(new Date().getFullYear(), new Date().getMonth(), new Date().getDate())
const asUtc = (s) => new Date(/Z$/i.test(s) ? s : `${s}Z`)
const delta = asUtc(qTo).getTime() - asUtc(qFrom).getTime()
check('AC2 时间窗口正好 24 小时', Math.abs(delta - 86400000) < 1000, `${delta} ms`)
check(
  'AC2 时间窗口起点等于本地今天 0 点',
  Math.abs(asUtc(qFrom).getTime() - midnight.getTime()) < 1000,
  `${qFrom} vs ${midnight.toISOString()}`
)

// AC2 竞态防护：快速连续点筛选芯片时，旧请求最后返回也不能覆盖新筛选结果
{
  const pending = []
  api.getActivities = (q = {}) =>
    new Promise((res) => {
      pending.push({ q, res })
    })
  const racePage = createListPage({})
  const first = racePage.load()
  const second = racePage.actions.filter(fakeCtx({ dataset: { name: 'sport', value: '篮球' } }))
  // 先放行新请求（篮球），再放行旧请求（默认筛选），看旧响应会不会把列表打回原形
  pending[1].res(catalog.filter((a) => a.sport === '篮球').slice(0, 8))
  await new Promise((r) => setTimeout(r, 30))
  pending[0].res(catalog.slice(0, 8))
  await new Promise((r) => setTimeout(r, 30))
  await first
  await second
  const raceHtml = racePage.view()
  check(
    'AC2 快速切换筛选时，旧响应不覆盖新结果（stale-response 竞态防护）',
    countCards(raceHtml) === 5 && raceHtml.includes('自检活动 4') && !raceHtml.includes('自检活动 3'),
    `卡片数 ${countCards(raceHtml)}`
  )
}

// AC4：320px 下的静态保障（像素级验收见 docs/issue7-activity-list.md 的复现步骤）
const { readFileSync: readCss } = await import('node:fs')
const listCss = readCss(new URL('../frontend/assets/css/app.css', import.meta.url), 'utf8')
check('AC4 存在 ≤360px 的窄屏护栏规则', /@media\s*\(max-width:\s*360px\)/.test(listCss))
check('AC4 卡片标题允许断词，长标题不会撑破容器', /\.sm-act__title[^}]*overflow-wrap:\s*anywhere/s.test(listCss))
check('AC4 筛选芯片横向滚动而不是撑破页面', /\.sm-filters[^}]*overflow-x:\s*auto/s.test(listCss))

api.getActivities = realGetActivities

/* ===================================================================== */
/* H. Issue #9 报名 / 取消报名                                             */
/* ===================================================================== */

section('H. Issue #9 报名 / 取消验收（AC1 报名更新状态 / AC2 满员不可报 / AC3 信用分<60 不可报 / AC4 开始前可取消）')

// H0：前端规则常量必须与后端 config.py 对齐（本轮同步的正是这几处，加断言防止再漂移）
{
  const { RULES } = await import('../frontend/src/shared/domain.js')
  check('H0 RULES.MIN_CREDIT = 60（对齐后端 RELIABILITY_JOIN_THRESHOLD）', RULES.MIN_CREDIT === 60, String(RULES.MIN_CREDIT))
  check('H0 RULES.DEFAULT_CREDIT = 80（对齐后端 RELIABILITY_INITIAL）', RULES.DEFAULT_CREDIT === 80, String(RULES.DEFAULT_CREDIT))
  check('H0 RULES.LATE_CANCEL_PENALTY = 2（对齐后端 LATE_CANCEL_DELTA）', RULES.LATE_CANCEL_PENALTY === 2, String(RULES.LATE_CANCEL_PENALTY))
  check('H0 RULES.NO_SHOW_PENALTY = 10（对齐后端 RELIABILITY_NO_SHOW_DELTA）', RULES.NO_SHOW_PENALTY === 10, String(RULES.NO_SHOW_PENALTY))
  check('H0 RULES.LATE_CANCEL_HOURS = 2（对齐后端 LATE_CANCEL_WINDOW_MINUTES=120）', RULES.LATE_CANCEL_HOURS === 2, String(RULES.LATE_CANCEL_HOURS))
}

// AC1：报名成功 → 状态与名额随之更新
resetMock()
tokenStore.set((await api.login('linhao', 'secret123')).access_token)
setSession(await api.getMe())
store.sports = await api.getSports()

let mine9 = await api.getMyActivities()
check('AC1 报名前「我报名的」不含 105', !mine9.joined.some((a) => a.id === 105), JSON.stringify(mine9.joined.map((a) => a.id)))
const before105 = await api.getActivity(105, true)
await api.joinActivity(105, '第一次来，多担待')
mine9 = await api.getMyActivities()
check('AC1 报名后出现在「我报名的」里', mine9.joined.some((a) => a.id === 105), JSON.stringify(mine9.joined.map((a) => a.id)))
const after105 = await api.getActivity(105, true)
check('AC1 报名后名额 -1', before105.slots_left - after105.slots_left === 1, `${before105.slots_left} → ${after105.slots_left}`)
check('AC1 详情 participants 含当前用户', after105.participants.some((p) => p.user_id === store.me.id), JSON.stringify(after105.participants))
await expectStatus('AC1 重复报名返回 409', () => api.joinActivity(105), 409, '报名')

const page105 = (await import('../frontend/src/pages/activity.js')).create({ id: '105' })
await page105.load()
const html105 = page105.view()
check('AC1 已报名后详情页出现「取消报名」与「去签到」', html105.includes('取消报名') && html105.includes('去签到'), '缺少按钮')

// AC4：开始前取消 → 释放名额、可重新报名、按钮状态还原
await api.leaveActivity(105)
mine9 = await api.getMyActivities()
check('AC4 取消后从「我报名的」消失', !mine9.joined.some((a) => a.id === 105), JSON.stringify(mine9.joined.map((a) => a.id)))
const afterLeave = await api.getActivity(105, true)
check('AC4 取消后名额恢复到报名前', afterLeave.slots_left === before105.slots_left, `${before105.slots_left} → ${afterLeave.slots_left}`)
await api.joinActivity(105)
check('AC4 取消后可重新报名成功', (await api.getMyActivities()).joined.some((a) => a.id === 105))
const page105b = (await import('../frontend/src/pages/activity.js')).create({ id: '105' })
await page105b.load()
check('AC4 重新报名后按钮回到「取消报名」', page105b.view().includes('取消报名'))

// AC2：满员 → 409，页面按钮禁用（用一个新注册的账号，避免撞上"已报名"的 409）
resetMock()
const h9 = await api.register({
  username: `h9_${Date.now() % 100000}`,
  password: 'secret123',
  nickname: '满员验收',
  campus: '旗山校区',
  skill_level: 'any',
  favorite_sports: [],
})
tokenStore.set(h9.access_token)
setSession(await api.getMe())
const full103 = await api.getActivity(103, true)
let topUp = 900
while (full103.slots_left > 0 && topUp < 910) {
  db.registrations.push({ activity_id: 103, user_id: topUp, status: 'registered', note: '', is_late_cancel: false })
  topUp += 1
  full103.slots_left -= 1
}
await expectStatus('AC2 满员活动报名返回 409', () => api.joinActivity(103), 409, '满员')
const page103 = (await import('../frontend/src/pages/activity.js')).create({ id: '103' })
await page103.load()
const html103 = page103.view()
check('AC2 满员时按钮为「名额已满」且禁用', html103.includes('名额已满') && /disabled/.test(html103.match(/<button[^>]*data-action="open-join"[^>]*>/)?.[0] ?? ''), '按钮状态不对')

// AC3：信用分 < 60 → 403，页面提前禁用并说明原因
resetMock()
tokenStore.set('mock-token-8') // 高飞，信用分 58
const gaofei = await api.getMe()
setSession(gaofei)
await expectStatus('AC3 信用分低于 60 报名返回 403', () => api.joinActivity(102), 403, '信用分')
const page102 = (await import('../frontend/src/pages/activity.js')).create({ id: '102' })
await page102.load()
const html102 = page102.view()
check('AC3 详情页给出信用分不足的说明', html102.includes('暂时无法报名新活动') && html102.includes(String(gaofei.reliability_score)))
check('AC3 「立即报名」按钮被禁用', /disabled/.test(html102.match(/<button[^>]*data-action="open-join"[^>]*>/)?.[0] ?? ''))

// 报名入口在未登录时引导登录
resetMock()
setSession(null)
tokenStore.clear()
const pageGuest = (await import('../frontend/src/pages/activity.js')).create({ id: '105' })
await pageGuest.load()
check('AC1 未登录时详情页引导登录报名', pageGuest.view().includes('登录后即可报名'))

/* ===================================================================== */
/* I. Issue #8 活动详情                                                    */
/* ===================================================================== */

section('I. Issue #8 活动详情验收（AC1 按 id 加载 / AC2 参与者与状态可见 / AC3 发起人看到管理入口）')

// 可控的详情响应：参与者里故意带一条 status='cancelled'，验证前端过滤（DEF-01）
const mkDetail = (over = {}) => ({
  id: 888,
  title: '自检活动 · 详情页',
  sport: '羽毛球',
  description: '联调自检用。',
  campus: '旗山校区',
  location: '体育馆 3 号场',
  start_time: '2026-11-30T10:00:00',
  end_time: '2026-11-30T12:00:00',
  skill_level: 'any',
  capacity: 6,
  gender_limit: 'any',
  fee: 0,
  status: 'open',
  organizer: { id: 1, nickname: '林浩', reliability_score: 88 },
  joined_count: 2,
  slots_left: 4,
  participants: [
    { user_id: 2, nickname: '阿明', skill_level: 'beginner', reliability_score: 80, status: 'attended', note: '', checked_in_at: '2026-11-30T09:50:00', checkin_method: 'code' },
    { user_id: 3, nickname: '阿花', skill_level: 'any', reliability_score: 60, status: 'no_show', note: '下次再来', checked_in_at: null, checkin_method: null },
    { user_id: 4, nickname: '退了', skill_level: 'any', reliability_score: 80, status: 'cancelled', note: '', checked_in_at: null, checkin_method: null },
  ],
  checkin_code: null,
  ...over,
})

const realGetActivity8 = api.getActivity
const realGetMine8 = api.getMyActivities

async function renderDetail(detail, { meId = 1, joinedIds = [] } = {}) {
  api.getActivity = async () => detail
  api.getMyActivities = async () => ({ organized: [], joined: joinedIds.map((id) => ({ id })) })
  setSession({ id: meId, nickname: '我', reliability_score: 80 })
  const page = (await import('../frontend/src/pages/activity.js')).create({ id: '888' })
  await page.load()
  return page.view()
}

// AC1：按 id 加载出完整信息
let html8 = await renderDetail(mkDetail())
check('AC1 详情按 id 渲染出标题', html8.includes('自检活动 · 详情页'))
check('AC1 渲染时间 / 地点 / 人数 / 发起人四个信息块', html8.includes('时间') && html8.includes('地点') && html8.includes('人数') && html8.includes('发起人'))
check('AC1 渲染人数 2/6 与剩余名额', html8.includes('2/6') && html8.includes('还差 4 人'))

// AC2：参与者与状态可见；cancelled 记录被过滤（DEF-01）
check('AC2 参与者昵称可见', html8.includes('阿明') && html8.includes('阿花'))
check('AC2 参与状态标签正确（已到场 / 爽约）', html8.includes('已到场') && html8.includes('爽约'))
check('AC2 已取消的报名不显示在参与者列表', !html8.includes('退了'), 'cancelled 记录泄漏')
check('AC2 参与者计数不含已取消（2/6 而非 3/6）', html8.includes('参与者（2/6）'), '计数与 joined_count 不一致')

// AC3：发起人视图（checkin_code 非 null）vs 普通参与者
html8 = await renderDetail(mkDetail({ checkin_code: '4410', joined_count: 2, slots_left: 4 }), { meId: 1 })
check('AC3 发起人看到「你是发起人」与「记录考勤」「取消活动」', html8.includes('你是发起人') && html8.includes('记录考勤') && html8.includes('取消活动'))
check('AC3 发起人看到 4 位签到码卡片', html8.includes('签到码') && html8.includes('>4<') && html8.includes('>1<'), '签到码未渲染')
html8 = await renderDetail(mkDetail(), { meId: 2, joinedIds: [888] })
check(
  'AC3 普通参与者看不到签到码卡片与管理入口',
  !html8.includes('sm-card--brand') && !html8.includes('记录考勤'),
  '越权可见'
)

// 状态联动：满员 / 进行中 / 已取消 / 已结束
html8 = await renderDetail(mkDetail({ status: 'full', joined_count: 6, slots_left: 0 }), { meId: 5 })
check('AC2 满员状态：按钮「名额已满」且禁用', html8.includes('名额已满') && /disabled/.test(html8.match(/<button[^>]*data-action="open-join"[^>]*>/)?.[0] ?? ''))
html8 = await renderDetail(mkDetail({ status: 'ongoing', joined_count: 2, slots_left: 4 }), { meId: 5 })
check('AC2 进行中状态：徽标与禁用按钮', html8.includes('进行中') && /disabled/.test(html8.match(/<button[^>]*data-action="open-join"[^>]*>/)?.[0] ?? ''))
html8 = await renderDetail(mkDetail({ status: 'cancelled', joined_count: 0, slots_left: 6 }), { meId: 5 })
check('AC2 已取消状态：红色提示且报名按钮禁用', html8.includes('已被发起人取消') && /disabled/.test(html8.match(/<button[^>]*data-action="open-join"[^>]*>/)?.[0] ?? ''))
html8 = await renderDetail(
  mkDetail({ status: 'finished', joined_count: 2, slots_left: 4, participants: [{ user_id: 2, nickname: '阿明', skill_level: 'beginner', reliability_score: 80, status: 'attended', note: '', checked_in_at: '2026-11-30T09:50:00', checkin_method: 'code' }] }),
  { meId: 2, joinedIds: [888] }
)
check('AC2 已结束 + 已到场：出现「评价同场伙伴」', html8.includes('评价同场伙伴') && html8.includes('活动已结束'))
check('AC2 已结束的活动顶部不再显示「开始」倒计时', html8.includes('已结束 · ') && !html8.includes('小时后开始'))
html8 = await renderDetail(mkDetail({ status: 'cancelled', joined_count: 0, slots_left: 6 }), { meId: 5 })
check('AC2 已取消的活动顶部显示「已取消」而非开始倒计时', html8.includes('已取消 · ') && !html8.includes('小时后开始'))

// 404：不存在的活动
api.getActivity = async () => {
  throw { message: '活动不存在', isAuthError: false }
}
api.getMyActivities = async () => ({ organized: [], joined: [] })
const page404 = (await import('../frontend/src/pages/activity.js')).create({ id: '9999' })
await page404.load()
check('AC1 不存在的活动显示错误与「返回活动列表」', page404.view().includes('活动不存在') && page404.view().includes('返回活动列表'))

api.getActivity = realGetActivity8
api.getMyActivities = realGetMine8
setSession(null)

/* ===================================================================== */
/* J. DEF-05 运动图标 emoji 映射                                          */
/* ===================================================================== */

section('J. DEF-05 运动图标 emoji 映射（不再显示英文键名）')

{
  const { sportEmoji: se, sportIconOf: so } = await import('../frontend/src/store.js')
  check('J 英文键名映射到 emoji', se('badminton') === '🏸' && se('basketball') === '🏀' && se('table-tennis') === '🏓')
  check('J 未知键名给兜底 emoji', se('xxx') === '🤸')
  check('J 已是 emoji 的图标原样透传', se('🏀') === '🏀')
  store.sports = [{ name: '篮球', icon: 'basketball' }, { name: '羽毛球', icon: 'badminton' }]
  check('J 后端英文 icon 经 sportIconOf 转 emoji', so('篮球') === '🏀' && so('羽毛球') === '🏸')
  const apg = (await import('../frontend/src/pages/activities.js')).create({})
  await apg.load()
  const apgHtml = apg.view()
  check('J 筛选芯片显示 emoji 而非英文键名', apgHtml.includes('🏀 篮球') && !apgHtml.includes('basketball 篮球'))
  store.sports = []
}

/* ===================================================================== */
/* K. Issue #13 我的活动（Beta #28 走查验收）                             */
/* ===================================================================== */

section('K. Issue #13 我的活动验收（AC1 两个 tab 正确 / AC2 状态与链接正确 / AC3 截图+测试证据）')

{
  const realMine = api.getMyActivities
  const near = new Date(Date.now() + 60 * 60000).toISOString().replace(/\.\d{3}Z$/, '')
  const far = new Date(Date.now() + 26 * 3600 * 1000).toISOString().replace(/\.\d{3}Z$/, '')
  const mkAct = (over) => ({
    id: 900 + Math.floor(Math.random() * 100), title: '自检活动', sport: '羽毛球', campus: '旗山校区',
    location: '体育馆', start_time: far, end_time: far, skill_level: 'any', capacity: 6, fee: 0,
    status: 'open', organizer: { nickname: '林浩' }, joined_count: 1, slots_left: 5, ...over,
  })

  async function renderMine({ organized = [], joined = [] } = {}) {
    api.getMyActivities = async () => ({ organized, joined })
    setSession({ id: 1, nickname: '我', reliability_score: 80 })
    const page = (await import('../frontend/src/pages/manage.js')).create({})
    await page.load()
    return { page, html: page.view() }
  }

  // AC1：两个 tab 与计数
  const organized = [
    mkAct({ id: 1, title: '开放场', status: 'open' }),
    mkAct({ id: 2, title: '进行中场', status: 'ongoing', start_time: near }),
    mkAct({ id: 3, title: '结束场', status: 'finished' }),
    mkAct({ id: 4, title: '取消场', status: 'cancelled' }),
  ]
  const joined = [
    mkAct({ id: 11, title: '我报的开放场', status: 'open' }),
    mkAct({ id: 12, title: '我报的结束场', status: 'finished' }),
    mkAct({ id: 13, title: '我报的满员场', status: 'full' }),
  ]
  let m = await renderMine({ organized, joined })
  const bar = m.page.appBar()
  check('K 顶栏计数 我发起 4 · 我报名 3', bar.includes('我发起 4') && bar.includes('我报名 3'))
  check('K 两个 tab 按钮存在且带计数', m.html.includes('我发起的（4）') && m.html.includes('我报名的（3）'))
  check('K 默认落在「我发起的」tab', m.html.includes('还没有报名任何活动') === false && /我发起的（4）/.test(m.html))

  // AC2：我发起的 状态与按钮
  check('K 开放场显示「看签到码」', m.html.includes('看签到码'))
  check('K 进行中/结束场显示「记录考勤」', (m.html.match(/记录考勤/g) ?? []).length === 2)
  check('K 取消/结束场不显示「取消活动」按钮', (m.html.match(/取消活动/g) ?? []).length === 2) // 仅 open/ongoing 两个
  check('K 状态徽标正确（已结束 / 已取消）', m.html.includes('已结束') && m.html.includes('已取消'))

  // 切到「我报名的」tab
  await m.page.actions.tab(fakeCtx({ dataset: { value: 'joined' } }))
  const jh = m.page.view()
  check('K 我报名的列表渲染 3 张卡片', jh.includes('我报的开放场') && jh.includes('我报的结束场') && jh.includes('我报的满员场'))
  check('K 开放/满员场显示「去签到」', (jh.match(/去签到/g) ?? []).length === 2)
  check('K 开放/满员场显示「取消报名」', (jh.match(/取消报名/g) ?? []).length === 2)
  check('K 结束场显示「评价伙伴」', jh.includes('评价伙伴'))

  // 临近开始标签（open + 2 小时内）
  const nearJoined = [mkAct({ id: 21, title: '临近场', status: 'open', start_time: near })]
  m = await renderMine({ organized: [], joined: nearJoined })
  await m.page.actions.tab(fakeCtx({ dataset: { value: 'joined' } }))
  check('K 临近开始的报名显示「临近开始」标签', m.page.view().includes('临近开始'))

  // 空态
  m = await renderMine({ organized: [], joined: [] })
  check('K 我发起的空态', m.html.includes('还没有发起过活动') && m.html.includes('＋ 发起活动'))
  await m.page.actions.tab(fakeCtx({ dataset: { value: 'joined' } }))
  check('K 我报名的空态', m.page.view().includes('还没有报名任何活动') && m.page.view().includes('去找局'))

  api.getMyActivities = realMine
  setSession(null)
}

/* ===================================================================== */
/* L. Issue #33 通知中心（Beta B8：即将开始提醒 / 排除取消与结束 / 空态）  */
/* ===================================================================== */

section('L. Issue #33 通知中心验收（AC1 列表展示 / AC2 排除已取消与已结束 / AC3 空态与红点兜底）')

{
  const realReminders = api.getReminders
  resetMock()

  // 1) 未登录调用 GET /reminders 返回 401
  tokenStore.clear()
  let unauthStatus = 0
  try {
    await api.getReminders()
  } catch (err) {
    unauthStatus = err?.status ?? 0
  }
  check('L 未登录调 GET /reminders 返回 401', unauthStatus === 401, `status=${unauthStatus}`)

  // 2) 登录后 mock GET /reminders 返回未来活动，且不含 cancelled / finished
  tokenStore.set((await api.login('linhao', 'secret123')).access_token)
  setSession(await api.getMe())
  store.sports = await api.getSports()
  const mockRems = await api.getReminders()
  check('L mock GET /reminders 返回数组且均含 message/urgency/role', Array.isArray(mockRems) && mockRems.every((r) => r.message && r.urgency && r.role))
  check('L mock GET /reminders 不含已取消或已结束活动', mockRems.every((r) => !['cancelled', 'finished'].includes(r.activity.status)))

  // 3) 页面防御过滤：即使接口混入 cancelled / finished，前端也不渲染
  const near = new Date(Date.now() + 50 * 60000).toISOString().replace(/\.\d{3}Z$/, '')
  const far = new Date(Date.now() + 30 * 3600000).toISOString().replace(/\.\d{3}Z$/, '')
  api.getReminders = async () => [
    {
      activity: { id: 801, title: 'B8 临近篮球局', sport: '篮球', campus: '旗山校区', location: '风雨操场', start_time: near, status: 'open', organizer: { id: 1, nickname: '林浩' } },
      starts_in_minutes: 50,
      message: '「B8 临近篮球局」还有约 50 分钟开始',
      urgency: 'imminent',
      role: 'organizer',
    },
    {
      activity: { id: 802, title: 'B8 报名羽毛球局', sport: '羽毛球', campus: '旗山校区', location: '体育馆', start_time: far, status: 'open', organizer: { id: 2, nickname: '张三' } },
      starts_in_minutes: 1800,
      message: '「B8 报名羽毛球局」还有约 1 天开始',
      urgency: 'upcoming',
      role: 'participant',
    },
    {
      activity: { id: 803, title: 'B8 已取消活动不应出现', sport: '足球', campus: '旗山校区', location: '操场', start_time: far, status: 'cancelled', organizer: { id: 2, nickname: '张三' } },
      starts_in_minutes: 1800,
      message: '已取消',
    },
    {
      activity: { id: 804, title: 'B8 已结束活动不应出现', sport: '网球', campus: '旗山校区', location: '球场', start_time: far, status: 'finished', organizer: { id: 2, nickname: '张三' } },
      starts_in_minutes: 1800,
      message: '已结束',
    },
  ]

  const notifMod = await import('../frontend/src/pages/notifications.js')
  const notifPage = notifMod.create({})
  await notifPage.load()
  const notifHtml = notifPage.view()
  check('L 通知中心渲染即将开始的两条活动与文案', notifHtml.includes('B8 临近篮球局') && notifHtml.includes('B8 报名羽毛球局') && notifHtml.includes('还有约 50 分钟开始'))
  check('L 通知中心前端防御排除已取消与已结束活动', !notifHtml.includes('B8 已取消活动不应出现') && !notifHtml.includes('B8 已结束活动不应出现'))
  check('L 区分我发起（去管理）与我报名（去签到）按钮', notifHtml.includes('去管理') && notifHtml.includes('去签到'))
  check(
    'L 通知中心「去管理」「去签到」「详情」按钮均携带有效 data-id（防止跳转 /activities/NaN）',
    /data-action="go-manage"[^>]*data-id="\d+"/.test(notifHtml) &&
      /data-action="go-checkin"[^>]*data-id="\d+"/.test(notifHtml) &&
      /data-action="open-activity"[^>]*data-id="\d+"/.test(notifHtml)
  )
  check('L 同步 store.remindersCount 为有效条数 2', store.remindersCount === 2, `count=${store.remindersCount}`)

  // 4) 找局顶栏铃铛红点展示
  const discPage = (await import('../frontend/src/pages/discover.js')).create({})
  const discBar = discPage.appBar()
  check('L 找局顶栏在有提醒时显示铃铛与红点计数', discBar.includes('go-notifications') && discBar.includes('sm-bell__dot'))

  // 5) 空态与接口异常兜底（不挂假红点）
  api.getReminders = async () => []
  await notifPage.load()
  const emptyHtml = notifPage.view()
  check('L 空态显示友好提示与「去找局」按钮且红点归零', emptyHtml.includes('暂无即将开始的活动提醒') && emptyHtml.includes('去找局') && store.remindersCount === 0)

  api.getReminders = async () => {
    throw new Error('服务暂时不可用')
  }
  await notifPage.load()
  const errHtml = notifPage.view()
  check('L 接口 500 报错时不崩溃且红点归零', errHtml.includes('服务暂时不可用') && store.remindersCount === 0)

  api.getReminders = realReminders
  setSession(null)
  store.sports = []
}

/* ===================================================================== */
/* M. DEF-09 考勤全选/全不选与 state 驱动 checkbox（#38）                 */
/* ===================================================================== */

section('M. DEF-09 考勤全选/全不选与 state 驱动 checkbox（#38）')

{
  const { readFileSync: rf } = await import('node:fs')
  const uiSrc = rf(new URL('../frontend/src/shared/ui.js', import.meta.url), 'utf8')

  resetMock()
  tokenStore.set((await api.login('linhao', 'secret123')).access_token)
  setSession(await api.getMe())
  store.sports = await api.getSports()

  // 1) 考勤勾选框带 data-state，且 checked 由参数驱动
  const { memberRow } = await import('../frontend/src/shared/components.js')
  const p = { user_id: 1, nickname: '阿明', skill_level: 'beginner', reliability_score: 80, status: 'registered' }
  const rowChecked = memberRow(p, { checkbox: true, checked: true })
  const rowUnchecked = memberRow({ ...p, user_id: 2, nickname: '阿花' }, { checkbox: true, checked: false })
  check('M 考勤勾选框带 data-state="1"', rowChecked.includes('data-state="1"') && rowUnchecked.includes('data-state="1"'))
  check(
    'M memberRow checked 由参数驱动（true 勾、false 不勾）',
    rowChecked.match(/name="attended"[^>]*>/)[0].includes('checked') && !rowUnchecked.match(/name="attended"[^>]*>/)[0].includes('checked')
  )

  // 2) 列表 / 找局「只看还有空位」勾选框带 data-state
  const apg = (await import('../frontend/src/pages/activities.js')).create({})
  await apg.load()
  check('M 活动列表勾选框带 data-state', apg.view().includes('name="only_available" data-state="1"'))
  const dpg = (await import('../frontend/src/pages/discover.js')).create({})
  await dpg.load()
  check('M 找局勾选框带 data-state', dpg.view().includes('name="only_available" data-state="1"'))

  // 3) ui.js snapshotForm 跳过 data-state（源码守卫）
  check('M ui.js snapshotForm 跳过 data-state 元素', /dataset\.state === '1'\)\s*continue/.test(uiSrc))

  // 4) toggle-available 后 checked 渲染与 state 一致（这正是 DEF-09 被反向覆盖的场景）
  await apg.actions['toggle-available'](fakeCtx())
  check('M 列表取消勾选后 view 无 checked', !/name="only_available"[^>]*checked/.test(apg.view()))
  await apg.actions['toggle-available'](fakeCtx())
  check('M 列表重新勾选后 view 有 checked', /name="only_available"[^>]*checked/.test(apg.view()))
  await dpg.actions['toggle-available'](fakeCtx())
  check('M 找局取消勾选后 view 无 checked', !/name="only_available"[^>]*checked/.test(dpg.view()))

  // 5) 考勤 check-all / check-none 以 state 为准（渲染出的 checked 数量）
  const realGetActivityM = api.getActivity
  api.getActivity = async () => ({
    id: 888, title: '自检考勤场', sport: '羽毛球', description: '', campus: '旗山校区', location: '体育馆',
    start_time: '2026-12-15T10:00:00', end_time: '2026-12-15T12:00:00', skill_level: 'any', capacity: 6,
    gender_limit: 'any', fee: 0, status: 'ongoing',
    organizer: { id: 1, nickname: '林浩', reliability_score: 88 },
    joined_count: 3, slots_left: 3,
    participants: [
      { user_id: 2, nickname: '阿明', skill_level: 'beginner', reliability_score: 80, status: 'registered', note: '', checked_in_at: null, checkin_method: null },
      { user_id: 3, nickname: '阿花', skill_level: 'any', reliability_score: 80, status: 'registered', note: '', checked_in_at: null, checkin_method: null },
      { user_id: 4, nickname: '阿强', skill_level: 'any', reliability_score: 80, status: 'registered', note: '', checked_in_at: null, checkin_method: null },
    ],
    checkin_code: '1234',
  })
  const mp = (await import('../frontend/src/pages/activity-manage.js')).create({ id: '888' })
  await mp.load()
  await mp.actions['check-all'](fakeCtx())
  check('M 全选到场后渲染 checked 数 == 参与人数', (mp.view().match(/name="attended"[^>]*checked/g) ?? []).length === 3)
  await mp.actions['check-none'](fakeCtx())
  check('M 全不选后渲染 checked 数 == 0', (mp.view().match(/name="attended"[^>]*checked/g) ?? []).length === 0)

  api.getActivity = realGetActivityM
  setSession(null)
  store.sports = []
}

/* ===================================================================== */
/* N. B7 一句话草稿带入发局 & E2E 跨平台浏览器探测守卫                    */
/* ===================================================================== */

section('N. B7 草稿带入发局与 E2E 跨平台守卫')
{
  resetMock()
  tokenStore.set((await api.login('linhao', 'secret123')).access_token)
  setSession(await api.getMe())
  store.sports = await api.getSports()
  store.pendingDraft = null

  const parsed = await api.matchBySentence('明晚想在铜盘校区打网球，新手', 5)
  check(
    'N mock /match/parse 返回 draft 含 title/start_time/end_time',
    Boolean(parsed?.draft?.title && parsed?.draft?.start_time && parsed?.draft?.end_time)
  )

  const discoverPg = (await import('../frontend/src/pages/discover.js')).create({})
  await discoverPg.load()
  await discoverPg.actions.match({ ...fakeCtx(), form: { sentence: '明晚想在铜盘校区打网球，新手' } })
  const dHtml = discoverPg.view()
  check(
    'N discover 匹配结果渲染「带草稿去发局」入口且 action 已注册',
    dHtml.includes('data-action="use-draft"') && typeof discoverPg.actions['use-draft'] === 'function'
  )

  discoverPg.actions['use-draft'](fakeCtx())
  check('N 点击 use-draft 写入 store.pendingDraft', Boolean(store.pendingDraft?.title))

  const newPg = (await import('../frontend/src/pages/activity-new.js')).create({})
  await newPg.load()
  const newHtml = newPg.view()
  check(
    'N activity-new 自动消费 pendingDraft 并预填草稿与校区/水平',
    store.pendingDraft === null &&
      newHtml.includes('铜盘校区') &&
      newHtml.includes('带入发局草稿')
  )

  const e2eSrc = readFileSync(new URL('./e2e.mjs', import.meta.url), 'utf8')
  check(
    'N e2e.mjs 使用 os.tmpdir() 与跨平台 findBrowser()（支持 E2E_BROWSER）',
    e2eSrc.includes('function findBrowser()') &&
      e2eSrc.includes('E2E_BROWSER') &&
      e2eSrc.includes('tmpdir()') &&
      !e2eSrc.includes('process.env.TEMP')
  )

  setSession(null)
  store.sports = []
}

/* ===================================================================== */
/* O. 双窗口会话隔离、一句话词条直搜 & 取消预约弹窗自动关闭回归           */
/* ===================================================================== */

section('O. 双窗口账号隔离、一句话词条点击直搜与取消弹窗关闭')
{
  const makeMemStorage = (seed = {}) => {
    const m = new Map(Object.entries(seed))
    return {
      getItem: (k) => (m.has(k) ? m.get(k) : null),
      setItem: (k, v) => m.set(k, String(v)),
      removeItem: (k) => m.delete(k),
      clear: () => m.clear(),
      snapshot: () => Object.fromEntries(m.entries()),
    }
  }
  const origSession = globalThis.sessionStorage
  const origWinName = globalThis.window.name
  try {
    const tab1 = makeMemStorage()
    const tab2 = makeMemStorage()

    // 遗留旧版共享 localStorage token 应被自动清理，不污染任何窗口
    localStorage.setItem('sportmate.token', 'legacy-shared-tok')

    // 窗口 1 登录账号 A
    globalThis.sessionStorage = tab1
    globalThis.window.name = ''
    tokenStore.set('tok-account-A')
    const tab1Id = globalThis.window.name
    check(
      'O 窗口 1 登录仅写自身 sessionStorage 并清理旧版共享 localStorage',
      tab1.getItem('sportmate.token') === 'tok-account-A' &&
        tab1Id.startsWith('sm_tab_') &&
        localStorage.getItem('sportmate.token') === null
    )

    // 新开窗口 2（Ctrl+N / 新标签页）：绝不继承或回退为窗口 1 的账号
    globalThis.sessionStorage = tab2
    globalThis.window.name = ''
    check('O 新开窗口 2 默认干净未登录（不串号到窗口 1）', tokenStore.get() === null)

    // 右键「复制标签页」打开窗口 3（克隆了 tab1 的 sessionStorage，但 window.name 为空）
    const tab3Cloned = makeMemStorage(tab1.snapshot())
    globalThis.sessionStorage = tab3Cloned
    globalThis.window.name = ''
    check(
      'O 复制标签页克隆 sessionStorage 时自动剥离旧窗口登录态且不踢掉原窗口',
      tokenStore.get() === null && tab3Cloned.getItem('sportmate.token') === null
    )

    // 窗口 2 登录账号 B，窗口 1 刷新仍保持账号 A，互不回退
    globalThis.sessionStorage = tab2
    globalThis.window.name = ''
    tokenStore.set('tok-account-B')
    const tab2Id = globalThis.window.name
    const tab2Ok = tokenStore.get() === 'tok-account-B'
    globalThis.sessionStorage = tab1
    globalThis.window.name = tab1Id
    const tab1Ok = tokenStore.get() === 'tok-account-A'
    globalThis.sessionStorage = tab2
    globalThis.window.name = tab2Id
    const tab2StillOk = tokenStore.get() === 'tok-account-B'
    check('O 双窗口同时在线并各自刷新均保持各自账号（绝不回退/串号）', tab2Ok && tab1Ok && tab2StillOk)
  } finally {
    if (origSession === undefined) delete globalThis.sessionStorage
    else globalThis.sessionStorage = origSession
    if (origWinName === undefined) delete globalThis.window.name
    else globalThis.window.name = origWinName
    localStorage.clear()
  }

  // 验证「一句话找局」点击示例词条：同步更新 DOM input 值（不被 restoreForm 旧快照覆盖）并直接触发匹配搜索
  resetMock()
  setSession(null)
  store.sports = await api.getSports()
  const discPg = (await import('../frontend/src/pages/discover.js')).create({})
  await discPg.load()
  const fakeSentenceInput = { value: '旧的输入框残留文字' }
  const pickedSentence = '周末羽毛球双打，中级左右'
  await discPg.actions['use-example']({
    data: { text: pickedSentence },
    form: { sentence: fakeSentenceInput.value },
    root: {
      querySelectorAll: (sel) => (sel === 'input[name="sentence"]' ? [fakeSentenceInput] : []),
    },
    el: { dataset: { text: pickedSentence }, closest: () => null },
    rerender: () => {},
  })
  const discHtmlAfterChip = discPg.view()
  check(
    'O 点击一句话示例词条同步更新输入框 DOM 值并直接触发匹配结果渲染',
    fakeSentenceInput.value === pickedSentence &&
      discHtmlAfterChip.includes(`value="${pickedSentence}"`) &&
      (discHtmlAfterChip.includes('为你找到') || discHtmlAfterChip.includes('没有匹配的活动'))
  )

  // 验证 activity.js / manage.js 的取消预约与取消活动无论成功/报错都关闭弹窗
  const actSrc = readFileSync(new URL('../frontend/src/pages/activity.js', import.meta.url), 'utf8')
  const mngSrc = readFileSync(new URL('../frontend/src/pages/manage.js', import.meta.url), 'utf8')
  const uiSrcO = readFileSync(new URL('../frontend/src/shared/ui.js', import.meta.url), 'utf8')

  resetMock()
  tokenStore.set((await api.login('linhao', 'secret123')).access_token)
  setSession(await api.getMe())
  store.sports = await api.getSports()
  const actPg = (await import('../frontend/src/pages/activity.js')).create({ id: '105' })
  await actPg.load()
  await api.joinActivity(105, '')
  await actPg.load()
  actPg.actions['open-leave'](fakeCtx())
  await actPg.actions['do-leave'](fakeCtx())
  // 再点一次 do-leave（此时后端返回 404），也必须关闭弹窗并在正文显示错误
  actPg.actions['open-leave'](fakeCtx())
  await actPg.actions['do-leave'](fakeCtx())
  check(
    'O activity.js 取消报名成功与失败均关闭弹窗层并展示反馈',
    actPg.view().includes('没有报名该活动') &&
      /async function cancelActivity[\s\S]*?state\.sheet = null/.test(actSrc) &&
      /async function join\([\s\S]*?state\.sheet = null/.test(actSrc)
  )

  check(
    'O manage.js 取消报名/取消活动均在成功与异常分支关闭弹窗且保留 flash',
    /load\(\{ keepFlash: true \}\)/.test(mngSrc) &&
      /catch \(err\)[\s\S]*?state\.sheet = null/.test(mngSrc) &&
      /in el\.dataset\)\s*return null/.test(uiSrcO)
  )

  check(
    'O ui.js click 事件委托跳过 FORM，防止点击密码框显隐小眼睛误触登录提交',
    /el\.tagName !== 'FORM'/.test(uiSrcO)
  )

  setSession(null)
  store.sports = []
}

/* ===================================================================== */
/* 汇总                                                                  */
/* ===================================================================== */

console.log(`\n${'─'.repeat(64)}`)
if (fail === 0) {
  console.log(`\x1b[32m\x1b[1m全部通过：${pass} 项检查\x1b[0m`)
} else {
  console.log(`\x1b[31m\x1b[1m${fail} 项失败\x1b[0m / 共 ${pass + fail} 项\n`)
  for (const f of failures) console.log(`  \x1b[31m·\x1b[0m ${f.name}\n    ${f.detail}`)
}
process.exit(fail === 0 ? 0 : 1)


