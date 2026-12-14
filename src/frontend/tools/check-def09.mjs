// DEF-09 真机验证：管理页点「全选到场」后，DOM 勾选框必须真的勾上
// 用法：node tools/check-def09.mjs --base=<含 ?mock=0&api= 的前端地址> --id=<活动id> --token=<组织者token> --out=... --w=390 --h=844
import { spawn } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { dirname } from 'node:path'

const args = Object.fromEntries(process.argv.slice(2).map(a => { const [k, ...v] = a.replace(/^--/, '').split('='); return [k, v.join('=')] }))
const base = args.base, id = args.id, out = args.out ?? 'def09.png', token = args.token ?? ''
const width = Number(args.w ?? 390), height = Number(args.h ?? 844), scale = Number(args.scale ?? 2)

const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe'
const PORT = 9700 + Math.floor(Math.random() * 200)
const edge = spawn(EDGE, ['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--hide-scrollbars','--disable-extensions',`--remote-debugging-port=${PORT}`,`--user-data-dir=${process.env.TEMP}\\edge-d09-${PORT}`,'about:blank'], { stdio: 'ignore', detached: true })
edge.unref()

async function waitPort(){ for(let i=0;i<200;i++){ try{ if((await fetch(`http://127.0.0.1:${PORT}/json/version`)).ok) return } catch{} await sleep(150) } throw new Error('port timeout') }
function client(ws){ let seq=0; const p=new Map(); ws.addEventListener('message',e=>{ const m=JSON.parse(e.data); if(m.id&&p.has(m.id)){ const q=p.get(m.id); p.delete(m.id); m.error?q.reject(new Error(m.error.message)):q.resolve(m.result) } }); return { send(method,params={}){ const id=++seq; return new Promise((res,rej)=>{ p.set(id,{resolve:res,reject:rej}); ws.send(JSON.stringify({id,method,params})) }) } } }
async function evaluate(cdp, expr){ const r=await cdp.send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true}); return r.result?.value }

await waitPort()
const tgt = await (await fetch(`http://127.0.0.1:${PORT}/json/new?${encodeURIComponent('about:blank')}`, { method: 'PUT' })).json()
const ws = new WebSocket(tgt.webSocketDebuggerUrl)
await new Promise(r => ws.addEventListener('open', r))
const cdp = client(ws)
await cdp.send('Page.enable'); await cdp.send('Runtime.enable')
await cdp.send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: width < 600 })

// 第一步：先到找局页（游客可进），设 token 后 reload，等登录态出现（我的统计卡片）
await cdp.send('Page.navigate', { url: base + '#/discover' })
await sleep(2500)
if (token) {
  await evaluate(cdp, `sessionStorage.setItem('sportmate.token', ${JSON.stringify(token)}); location.reload()`)
  await sleep(3000)
  for (let i = 0; i < 80; i++) {
    if (await evaluate(cdp, `(document.body.innerText||'').includes('完成次数')`)) break
    await sleep(500)
  }
}
// 第二步：切到管理页
await evaluate(cdp, `location.hash = '#/activity-manage/${id}'`)
await sleep(2500)
for (let i = 0; i < 80; i++) {
  if (await evaluate(cdp, `document.querySelectorAll('input[name=attended]').length > 0`)) break
  await sleep(500)
}

const before = await evaluate(cdp, `JSON.stringify({
  text: (document.body.innerText||'').slice(0,140),
  checked: document.querySelectorAll('input[name=attended]:checked').length,
  total: document.querySelectorAll('input[name=attended]').length,
  btn: (document.querySelector('[data-action=check-all]')?.innerText||'').trim()
})`)
await evaluate(cdp, `document.querySelector('[data-action=check-all]')?.click()`)
await sleep(800)
const after = await evaluate(cdp, `JSON.stringify({
  checked: document.querySelectorAll('input[name=attended]:checked').length,
  total: document.querySelectorAll('input[name=attended]').length,
  btn: (document.querySelector('[data-action=attendance]')?.innerText||'').trim()
})`)
const shot = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false })
mkdirSync(dirname(out), { recursive: true }); writeFileSync(out, Buffer.from(shot.data, 'base64'))
console.log('点击前', before)
console.log('点击全选后', after)
console.log('已保存', out)
ws.close(); edge.kill(); process.exit(0)
