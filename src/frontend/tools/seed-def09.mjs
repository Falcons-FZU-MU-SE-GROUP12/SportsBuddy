// 给 DEF-09 造演示数据：组织者 + 3 报名者，活动已满员（canAttendance=true），考勤未记录
const BASE = 'http://127.0.0.1:8000'
async function call(path, { method = 'GET', token, body } = {}) {
  const r = await fetch(BASE + path, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) })
  const t = await r.text()
  if (!r.ok) throw new Error(`${method} ${path} -> ${r.status}: ${t}`)
  return t ? JSON.parse(t) : null
}
const iso = (m) => new Date(Date.now() + m * 60000).toISOString()
const users = [
  { username: 'org9d', password: 'sportmate123', nickname: '发起人D', campus: '旗山校区', skill_level: 'any', favorite_sports: ['羽毛球'] },
  { username: 'm9d1', password: 'sportmate123', nickname: '成员D1', campus: '旗山校区', skill_level: 'any', favorite_sports: [] },
  { username: 'm9d2', password: 'sportmate123', nickname: '成员D2', campus: '旗山校区', skill_level: 'any', favorite_sports: [] },
  { username: 'm9d3', password: 'sportmate123', nickname: '成员D3', campus: '旗山校区', skill_level: 'any', favorite_sports: [] },
]
const tokens = {}, ids = {}
for (const u of users) {
  try { tokens[u.username] = (await call('/auth/register', { method: 'POST', body: u })).access_token }
  catch { tokens[u.username] = (await call('/auth/login', { method: 'POST', body: { username: u.username, password: u.password } })).access_token }
  ids[u.username] = (await call('/me', { token: tokens[u.username] })).id
}
const act = await call('/activities', { method: 'POST', token: tokens.org9d, body: {
  title: 'DEF-09 考勤演示场 · 羽毛球', sport: '羽毛球', campus: '旗山校区', location: '旗山校区体育馆 3 号场',
  start_time: iso(26 * 60), end_time: iso(28 * 60), skill_level: 'any', capacity: 3, fee: 0,
} })
for (const u of ['m9d1', 'm9d2', 'm9d3']) await call(`/activities/${act.id}/join`, { method: 'POST', token: tokens[u], body: {} })
const detail = await call(`/activities/${act.id}`, { token: tokens.org9d })
console.log(`activity id=${act.id} status=${detail.status} participants=${detail.participants.length} code=${detail.checkin_code}`)
const { writeFileSync } = await import('node:fs')
writeFileSync(new URL('./seed-def09.json', import.meta.url), JSON.stringify({ tokens, ids, activityId: act.id }, null, 2))
console.log('已写入 tools/seed-def09.json')
