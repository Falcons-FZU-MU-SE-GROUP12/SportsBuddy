/**
 * 请求层（唯一出口）
 * ---------------------------------------------------------------------------
 * 所有网络请求都必须经过 http()，它统一负责四件事：
 *   1. 拼 query —— 中文参数必须过 URLSearchParams，否则后端会直接失败；
 *   2. 带 token —— 从 localStorage 读，401 时自动清除（登录过期不用页面判断）；
 *   3. 归一化错误 —— 后端约定 detail 永远是字符串，直接拿来当 err.message 展示；
 *   4. 交给 mock 中转 —— 离线/纯前端演示时由 mock 提供数据（见 mock.js）。
 *
 * 页面里【不要】自己写 fetch。
 */

import { mockFetch } from './mock.js'

/** 存 token 的键（每个标签页优先隔离存在 sessionStorage，避免双窗口串号）。 */
export const TOKEN_KEY = 'sportmate.token'
const SESSION_LOGGED_OUT_KEY = 'sportmate.logged_out'
const SESSION_OWNED_KEY = 'sportmate.session_owned'

/**
 * 读地址栏里的运行时开关。
 *
 * 演示 / 验收时不想改源码：直接加查询参数即可。
 *   ?mock=0                      接真实后端
 *   ?mock=1                      强制回离线数据（对比 mock 界面用）
 *   ?api=http://192.168.1.9:8000 临时改后端地址
 * 查询参数只影响当前这一次打开，刷新或去掉参数即恢复 index.html 里的配置。
 */
function searchParam(name) {
  if (typeof location === 'undefined') return null
  try {
    return new URLSearchParams(location.search).get(name)
  } catch {
    return null
  }
}

/**
 * 后端地址解析顺序：
 *   1. 地址栏 ?api= 临时指定
 *   2. 构建时注入的 window.__SPORTMATE_CONFIG__.apiBaseUrl
 *   3. 当前站点同源（配合反向代理）
 *   4. 本地后端
 */
function resolveBaseUrl() {
  const fromQuery = searchParam('api')
  if (fromQuery) return fromQuery.replace(/\/+$/, '')
  const injected = typeof window !== 'undefined' ? window.__SPORTMATE_CONFIG__?.apiBaseUrl : null
  if (injected) return String(injected).replace(/\/+$/, '')
  return 'http://127.0.0.1:8000'
}

export const BASE_URL = resolveBaseUrl()

/**
 * 是否使用内置离线数据。默认开，保证"打开就能看"。
 *
 * 优先级：地址栏 ?mock=0 / ?mock=1 > index.html 的 useMock > 默认 true。
 */
function resolveUseMock() {
  const fromQuery = searchParam('mock')
  if (fromQuery === '0' || fromQuery === 'false') return false
  if (fromQuery === '1' || fromQuery === 'true') return true
  return (typeof window !== 'undefined' ? window.__SPORTMATE_CONFIG__?.useMock : null) ?? true
}

export const USE_MOCK = resolveUseMock()

/* ---------------- token ---------------- */

function getSessionStore() {
  try {
    return typeof sessionStorage !== 'undefined' ? sessionStorage : null
  } catch {
    return null
  }
}

export const tokenStore = {
  get() {
    const ss = getSessionStore()
    if (ss) {
      try {
        const own = ss.getItem(TOKEN_KEY)
        if (own) return own
        // 当前标签页主动退出后，不再从 localStorage 回拉其他窗口的账号
        if (ss.getItem(SESSION_LOGGED_OUT_KEY) === '1') return null
      } catch {
        /* 隐私模式下读不了 sessionStorage，回退 localStorage */
      }
    }
    try {
      const shared = localStorage.getItem(TOKEN_KEY)
      // 首次打开新标签页（或验收脚本注入 localStorage 后重载）：锁定到当前标签页的 sessionStorage，
      // 后续其他窗口切换账号不再覆盖本窗口登录态。
      if (shared && ss) {
        try {
          ss.setItem(TOKEN_KEY, shared)
          ss.setItem(SESSION_OWNED_KEY, '0')
        } catch {
          /* 忽略 */
        }
      }
      return shared
    } catch {
      return null
    }
  },
  set(token) {
    const ss = getSessionStore()
    if (ss) {
      try {
        ss.setItem(TOKEN_KEY, token)
        ss.setItem(SESSION_OWNED_KEY, '1')
        ss.removeItem(SESSION_LOGGED_OUT_KEY)
      } catch {
        /* 忽略 */
      }
    }
    try {
      localStorage.setItem(TOKEN_KEY, token)
    } catch {
      /* 隐私模式下写不了，忽略 */
    }
  },
  clear() {
    const ss = getSessionStore()
    let own = null
    if (ss) {
      try {
        own = ss.getItem(TOKEN_KEY)
        ss.removeItem(TOKEN_KEY)
        ss.removeItem(SESSION_OWNED_KEY)
        ss.setItem(SESSION_LOGGED_OUT_KEY, '1')
      } catch {
        /* 忽略 */
      }
    }
    try {
      // 仅当 localStorage 中仍是本标签页的 token（或无 sessionStorage）时清除，
      // 避免一个窗口退出把另一窗口持久化的 token 一并清空。
      if (!ss || !own || localStorage.getItem(TOKEN_KEY) === own) {
        localStorage.removeItem(TOKEN_KEY)
      }
    } catch {
      /* 同上 */
    }
  },
  /** 本标签页 token 是否仅从 localStorage 继承（用于退出时不误吊销其他窗口的活跃 token）。 */
  isInherited() {
    const ss = getSessionStore()
    if (!ss) return false
    try {
      return ss.getItem(SESSION_OWNED_KEY) === '0'
    } catch {
      return false
    }
  },
  has() {
    return Boolean(this.get())
  },
}

/* ---------------- 错误 ---------------- */

/**
 * 统一错误类型。err.message 就是后端返回的中文提示，可以直接显示给用户。
 */
export class ApiError extends Error {
  constructor(message, status = 0, payload = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.payload = payload
  }
  /** 登录态问题（需要回登录页）。 */
  get isAuthError() {
    return this.status === 401
  }
  /** 权限/规则不通过（信用分不足、签到码错、超范围）。 */
  get isForbidden() {
    return this.status === 403
  }
  /** 冲突（重复报名、已满员、已开始）。 */
  get isConflict() {
    return this.status === 409
  }
}

/* ---------------- 请求 ---------------- */

function buildUrl(path, query) {
  let url = `${BASE_URL}${path}`
  if (query && typeof query === 'object') {
    const usable = Object.fromEntries(
      Object.entries(query).filter(([, v]) => v !== undefined && v !== null && v !== '')
    )
    const qs = new URLSearchParams(usable).toString()
    if (qs) url += `?${qs}`
  }
  return url
}

/**
 * 底层请求。
 * @param {string} path 形如 '/activities/1'
 * @param {{method?:string, body?:any, query?:object, auth?:boolean}} options
 */
export async function http(path, { method = 'GET', body, query, auth = true } = {}) {
  const url = buildUrl(path, query)
  const headers = { 'Content-Type': 'application/json' }
  const token = tokenStore.get()
  if (auth && token) headers.Authorization = `Bearer ${token}`

  const init = {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  }

  let res
  if (USE_MOCK) {
    res = await mockFetch(url, init)
  } else {
    try {
      res = await fetch(url, init)
    } catch (networkError) {
      // 网络层失败：后端没起来、断网、或云上免费实例正在冷启动
      throw new ApiError(
        '连接不上服务器：后端可能没启动，或云实例正在唤醒（首次约 30~60 秒），请稍后重试。',
        0,
        networkError
      )
    }
  }

  if (res.status === 204) return null

  const text = await res.text()
  let payload = null
  if (text) {
    try {
      payload = JSON.parse(text)
    } catch {
      payload = text
    }
  }

  if (!res.ok) {
    const detail =
      payload && typeof payload === 'object' && typeof payload.detail === 'string'
        ? payload.detail
        : `请求失败（HTTP ${res.status}）`
    if (res.status === 401) tokenStore.clear()
    throw new ApiError(detail, res.status, payload)
  }

  return payload
}
