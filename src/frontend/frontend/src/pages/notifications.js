/**
 * P-12 通知中心（Issue #33 / B8）
 * ---------------------------------------------------------------------------
 * 对应接口：GET /reminders（可选 within_hours / limit）
 * 展示用户发起或报名且即将开始的活动提醒：
 *   · 后端已过滤 past / cancelled / finished，前端再加防御过滤；
 *   · 按紧迫度展示徽标（临近开始 ≤2h / 今日 ≤24h / 即将开始）；
 *   · 区分发起人（「去管理」）与参与者（「去签到」）；
 *   · 空态、未登录、接口异常均有明确兜底展示。
 */

import { api } from '../api/index.js'
import { alert, appBar, button, chipRow, empty, tag } from '../shared/components.js'
import { esc, fmtShort } from '../shared/format.js'
import { back, navigate } from '../router.js'
import { clearFlash, sportIconOf, store } from '../store.js'
import { setShell } from '../shared/ui.js'

const URGENCY_META = {
  imminent: { label: '临近开始', tone: 'warn' },
  today: { label: '24 小时内', tone: 'brand' },
  upcoming: { label: '即将开始', tone: 'ok' },
}

export function create() {
  const state = {
    filter: 'all', // all | 24h | imminent
    items: [],
    loading: true,
    error: '',
  }

  const rerender = () => setShell({ appBar: appBarOf(), body: view() })

  function visibleItems() {
    const active = state.items.filter(
      (it) => it?.activity && !['cancelled', 'finished'].includes(it.activity.status)
    )
    if (state.filter === 'imminent') {
      return active.filter((it) => (it.urgency ?? '') === 'imminent' || it.starts_in_minutes <= 120)
    }
    if (state.filter === '24h') {
      return active.filter((it) => it.starts_in_minutes <= 24 * 60)
    }
    return active
  }

  async function load() {
    clearFlash()
    state.loading = true
    state.error = ''
    rerender()
    try {
      const raw = await api.getReminders()
      const clean = Array.isArray(raw)
        ? raw.filter((it) => it?.activity && !['cancelled', 'finished'].includes(it.activity.status))
        : []
      state.items = clean
      store.remindersCount = clean.length
    } catch (err) {
      state.items = []
      store.remindersCount = 0
      state.error = err?.message ?? '提醒加载失败，请稍后重试。'
    } finally {
      state.loading = false
      rerender()
    }
  }

  function appBarOf() {
    const count = state.items.length
    return appBar({
      title: '通知中心',
      sub: state.loading ? '正在同步提醒…' : `即将开始 ${count} 条`,
      back: true,
      right: button('刷新', { action: 'refresh', size: 'sm', variant: 'ghost' }),
    })
  }

  function reminderCard(item) {
    const a = item.activity
    const urgencyKey =
      item.urgency || (item.starts_in_minutes <= 120 ? 'imminent' : item.starts_in_minutes <= 1440 ? 'today' : 'upcoming')
    const urgency = URGENCY_META[urgencyKey] ?? URGENCY_META.upcoming
    const isOrg =
      item.role === 'organizer' || (store.me && a.organizer && Number(a.organizer.id) === Number(store.me.id))
    const primaryBtn = isOrg
      ? button('去管理', { action: 'go-manage', size: 'sm', variant: 'primary', data: `data-id="${esc(a.id)}"` })
      : button('去签到', { action: 'go-checkin', size: 'sm', variant: 'primary', data: `data-id="${esc(a.id)}"` })

    return `<article class="sm-card sm-rem-card ${urgencyKey === 'imminent' ? 'sm-rem-card--imminent' : ''}">
      <div class="sm-row sm-row--between" style="gap:8px;align-items:flex-start">
        <div class="sm-row" style="gap:10px;min-width:0;flex:1;cursor:pointer" role="button" tabindex="0" data-action="open-activity" data-id="${esc(a.id)}">
          <span class="sm-act__sport" aria-hidden="true" style="width:38px;height:38px;font-size:19px">${sportIconOf(a.sport)}</span>
          <div style="min-width:0;flex:1">
            <div class="sm-act__title">${esc(a.title)}</div>
            <div class="sm-card__hint" style="margin-top:2px">${esc(fmtShort(a.start_time))} · ${esc(a.campus)} ${esc(a.location || '')}</div>
          </div>
        </div>
        ${tag(urgency.label, urgency.tone)}
      </div>
      <p class="sm-rem-card__msg">${esc(item.message || `「${a.title}」即将开始`)}</p>
      <div class="sm-row sm-row--between" style="gap:8px;margin-top:10px;flex-wrap:wrap">
        <div class="sm-act__tags">
          ${tag(isOrg ? '我发起' : '我报名', isOrg ? 'brand' : 'neutral')}
          ${tag(a.sport)}
        </div>
        <div class="sm-row" style="gap:6px">
          ${primaryBtn}
          ${button('详情', { action: 'open-activity', size: 'sm', variant: 'ghost', data: `data-id="${esc(a.id)}"` })}
        </div>
      </div>
    </article>`
  }

  function view() {
    const list = visibleItems()
    return `<main class="sm-main sm-stack">
      ${chipRow({
        name: 'filter',
        value: state.filter,
        options: [
          { value: 'all', label: `全部（${state.items.length}）` },
          { value: '24h', label: '24 小时内' },
          { value: 'imminent', label: '临近开始' },
        ],
      })}

      ${state.error ? alert('error', state.error) : ''}

      ${
        state.loading
          ? `<div class="sm-card"><p class="sm-card__hint">正在拉取即将开始的活动提醒…</p></div>`
          : list.length
            ? `<section class="sm-stack">${list.map(reminderCard).join('')}</section>`
            : empty({
                icon: '🔔',
                title: state.items.length ? '当前筛选下没有提醒' : '暂无即将开始的活动提醒',
                desc: state.items.length
                  ? '切换「全部」查看后续行程。'
                  : '已取消或已结束的活动不会出现在这里；报名或发起新活动后会自动提醒。',
                action: state.items.length
                  ? button('查看全部提醒', { action: 'reset-filter', variant: 'ghost' })
                  : button('去找局', { action: 'go-discover', variant: 'primary' }),
              })
      }
    </main>`
  }

  return {
    appBar: appBarOf,
    view,
    load,
    actions: {
      back() {
        back()
      },
      refresh() {
        return load()
      },
      filter(ctx) {
        state.filter = ctx.data.value || 'all'
        rerender()
      },
      'reset-filter'() {
        state.filter = 'all'
        rerender()
      },
      'go-manage'(ctx) {
        if (!ctx.data.id) return
        navigate('activity-manage', { id: ctx.data.id })
      },
      'go-checkin'(ctx) {
        if (!ctx.data.id) return
        navigate('checkin', { id: ctx.data.id })
      },
      'open-activity'(ctx) {
        if (!ctx.data.id) return
        navigate('activity', { id: ctx.data.id })
      },
      'go-discover'() {
        navigate('discover')
      },
    },
  }
}
