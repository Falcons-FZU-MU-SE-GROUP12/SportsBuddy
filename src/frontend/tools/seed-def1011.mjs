// 给 DEF-10 / DEF-11 造演示数据（真实后端）
// 组织者 org1011 + 成员 mem1011：
//   actF 已结束（成员到场）→ DEF-10：详情无「取消报名」，显示「评价伙伴」
//   act3 3 小时后开始（成员报名）→ DEF-11：详情有「取消报名」，无扣分警告
//   act30 30 分钟后开始（成员报名）→ DEF-11：详情有「取消报名」+ 扣 2 分警告
const BASE = 'http://127.0.0.1:8000'
async function call(path, { method = 'GET', token, body } = {}) {
  const r = await fetch(BASE + path, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) })
  const t = await r.text()
  if (!r.ok) throw new Error(`${method} ${path} -> ${r.status}: ${t}`)
  return t ? JSON.parse(t) : null
}
const iso = (m) => new Date(Date.now() + m * 60000).toISOString()
const users = [
  { username: 'org1011', password: 'sportmate123', nickname: '发起人X', campus: '旗山校区', skill_level: 'any', favorite_sports: ['羽毛球'] },
  { username: 'mem1011', password: 'sportmate123', nickname: '成员X', campus: '旗山校区', skill_level: 'any', favorite_sports: [] },
]
const tokens = {}, ids = {}
for (const u of users) {
  try { tokens[u.username] = (await call('/auth/register', { method: 'POST', body: u })).access_token }
  catch { tokens[u.username] = (await call('/auth/login', { method: 'POST', body: { username: u.username, password: u.password } })).access_token }
  ids[u.username] = (await call('/me', { token: tokens[u.username] })).id
}

const actF = await call('/activities', { method: 'POST', token: tokens.org1011, body: {
  title: 'DEF-10 已结束场 · 篮球', sport: '篮球', campus: '旗山校区', location: '旗山校区篮球场',
  start_time: iso(5), end_time: iso(65), skill_level: 'any', capacity: 4, fee: 0,
} })
const act3 = await call('/activities', { method: 'POST', token: tokens.org1011, body: {
  title: 'DEF-11 三小时后场 · 羽毛球', sport: '羽毛球', campus: '旗山校区', location: '体育馆 3 号场',
  start_time: iso(3 * 60), end_time: iso(5 * 60), skill_level: 'any', capacity: 6, fee: 0,
} })
const act30 = await call('/activities', { method: 'POST', token: tokens.org1011, body: {
  title: 'DEF-11 三十分钟后场 · 跑步', sport: '跑步', campus: '旗山校区', location: '东操场',
  start_time: iso(30), end_time: iso(90), skill_level: 'any', capacity: 6, fee: 0,
} })

await call(`/activities/${actF.id}/join`, { method: 'POST', token: tokens.mem1011, body: {} })
const fOrg = await call(`/activities/${actF.id}`, { token: tokens.org1011 })
await call(`/activities/${actF.id}/checkin`, { method: 'POST', token: tokens.mem1011, body: { code: fOrg.checkin_code } })
await call(`/activities/${actF.id}/attendance`, { method: 'POST', token: tokens.org1011, body: [ids.mem1011] })
const fAfter = await call(`/activities/${actF.id}`, { token: tokens.mem1011 })
await call(`/activities/${act3.id}/join`, { method: 'POST', token: tokens.mem1011, body: {} })
await call(`/activities/${act30.id}/join`, { method: 'POST', token: tokens.mem1011, body: {} })

console.log(`actF=${actF.id} status=${fAfter.status} | act3=${act3.id} | act30=${act30.id}`)
const { writeFileSync } = await import('node:fs')
writeFileSync(new URL('./seed-def1011.json', import.meta.url), JSON.stringify({ tokens, ids, activities: { actF: actF.id, act3: act3.id, act30: act30.id } }, null, 2))
console.log('已写入 tools/seed-def1011.json')
