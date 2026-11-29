/**
 * 给 Issue #11/#12/#13/#14 造演示数据（真实后端）
 * ---------------------------------------------------------------------------
 * 3 个用户 + 2 个活动，一次覆盖四个页面：
 *   · actA 篮球（cap 6，+5 分钟开始）：memA/memB/memC 报名，考勤勾 memA/memB → memC 爽约 → 已结束
 *       → #12 考勤管理页（orgA 视角，到场情况/爽约状态可见）
 *       → #14 评价页（memA 视角，可评价已到场的 memB）
 *   · actB 羽毛球（cap 6，+26 小时开放）：memA 报名
 *       → #11 签到页（memA 视角，签到码 + 定位两种方式）
 *   · #13 我的局（orgA 看"我发起的"，memA 看"我报名的"）
 *
 * 用法：node tools/seed1114.mjs  （前提：后端 127.0.0.1:8000 已起；数据库为空）
 * 输出：tools/seed1114.json（ids / tokens / actB 签到码）
 */

const BASE = 'http://127.0.0.1:8000'

async function call(path, { method = 'GET', token, body } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  const res = await fetch(`${BASE}${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) })
  const text = await res.text()
  if (!res.ok) throw new Error(`${method} ${path} -> ${res.status}: ${text}`)
  return text ? JSON.parse(text) : null
}

function iso(minutesFromNow) {
  return new Date(Date.now() + minutesFromNow * 60_000).toISOString()
}

const users = [
  { username: 'orgA', password: 'sportmate123', nickname: '发起人A', campus: '旗山校区', skill_level: 'any', favorite_sports: ['篮球'] },
  { username: 'memA', password: 'sportmate123', nickname: '成员A', campus: '旗山校区', skill_level: 'any', favorite_sports: ['羽毛球'] },
  { username: 'memB', password: 'sportmate123', nickname: '成员B', campus: '旗山校区', skill_level: 'any', favorite_sports: ['跑步'] },
  { username: 'memC', password: 'sportmate123', nickname: '成员C', campus: '旗山校区', skill_level: 'any', favorite_sports: ['篮球'] },
]

const tokens = {}
const ids = {}
for (const u of users) {
  try {
    tokens[u.username] = (await call('/auth/register', { method: 'POST', body: u })).access_token
  } catch {
    tokens[u.username] = (await call('/auth/login', { method: 'POST', body: { username: u.username, password: u.password } })).access_token
  }
  ids[u.username] = (await call('/me', { token: tokens[u.username] })).id
  console.log(`user ${u.username} -> ${ids[u.username]}`)
}

const actA = await call('/activities', { method: 'POST', token: tokens.orgA, body: {
  title: '今晚篮球半场 3v3 · 旗山场',
  sport: '篮球', campus: '旗山校区', location: '旗山校区篮球场',
  start_time: iso(5), end_time: iso(65), skill_level: 'any', capacity: 6, fee: 0,
} })
const actB = await call('/activities', { method: 'POST', token: tokens.orgA, body: {
  title: '周三晚羽毛球双打 · 旗山馆',
  sport: '羽毛球', campus: '旗山校区', location: '旗山校区体育馆 3 号场',
  start_time: iso(26 * 60), end_time: iso(28 * 60), skill_level: 'any', capacity: 6, fee: 0,
} })
console.log(`actA=${actA.id} actB=${actB.id}`)

for (const u of ['memA', 'memB', 'memC']) await call(`/activities/${actA.id}/join`, { method: 'POST', token: tokens[u], body: {} })
await call(`/activities/${actB.id}/join`, { method: 'POST', token: tokens.memA, body: {} })

const aAOrg = await call(`/activities/${actA.id}`, { token: tokens.orgA })
const codeA = aAOrg.checkin_code
const bOrg = await call(`/activities/${actB.id}`, { token: tokens.orgA })
const codeB = bOrg.checkin_code

// memA、memB 签到后，orgA 记考勤：勾 memA/memB → memC 爽约
await call(`/activities/${actA.id}/checkin`, { method: 'POST', token: tokens.memA, body: { code: codeA } })
await call(`/activities/${actA.id}/checkin`, { method: 'POST', token: tokens.memB, body: { code: codeA } })
const att = await call(`/activities/${actA.id}/attendance`, { method: 'POST', token: tokens.orgA, body: [ids.memA, ids.memB] })
console.log(`actA 考勤: ${JSON.stringify(att.score_changes)}`)

const aAfter = await call(`/activities/${actA.id}`, { token: tokens.orgA })
console.log(`actA 状态=${aAfter.status}，参与者: ${aAfter.participants.map((p) => p.nickname + ':' + p.status).join(' / ')}`)
const bAfter = await call(`/activities/${actB.id}`, { token: tokens.memA })
console.log(`actB 状态=${bAfter.status}，我的状态=${bAfter.participants.find((p) => p.user_id === ids.memA)?.status}`)

const { writeFileSync } = await import('node:fs')
writeFileSync(new URL('./seed1114.json', import.meta.url), JSON.stringify({ ids, tokens, codeB, activities: { actA: actA.id, actB: actB.id } }, null, 2))
console.log('已写入 tools/seed1114.json')
