/**
 * hoot-news 预测分析系统 — 前端主逻辑
 */

// ==================== 全局状态 ====================
const state = {
    currentPage: 'dashboard',
    events: [],
    latestReport: null,
    latestBtcSignal: null,
    history: [],
    config: null,
    schedulerStatus: null,
    tradingStatus: null,
    loading: false
};

// ==================== API 封装 ====================
const api = {
    async get(url) {
        const resp = await fetch(url);
        return resp.json();
    },
    async post(url, data = {}) {
        const resp = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return resp.json();
    }
};

// ==================== Toast 通知 ====================
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
    toast.innerHTML = `<span>${icons[type] || ''}</span><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// ==================== 导航路由 ====================
function navigate(page) {
    if (page === 'settings') {
        const pwd = prompt('请输入密码以访问系统设置:');
        if (pwd !== '886') {
            showToast('密码错误，无法进入系统设置', 'error');
            return;
        }
    }

    state.currentPage = page;

    // 更新导航高亮
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.page === page);
    });

    // 切换页面
    document.querySelectorAll('.page-view').forEach(view => {
        view.classList.toggle('active', view.id === `page-${page}`);
    });

    // 加载页面数据
    switch (page) {
        case 'dashboard': loadDashboard(); break;
        case 'events': loadEvents(); break;
        case 'futures': loadFutures(); break;
        case 'sectors': loadSectors(); break;
        case 'history': loadHistory(); break;
        case 'trading': loadTradingControl(); break;
        case 'settings': loadSettings(); break;
    }
}

// ==================== Dashboard 页面 ====================
async function loadDashboard() {
    try {
        const [eventsRes, reportRes, schedulerRes, btcSignalRes, tradingStatusRes] = await Promise.all([
            api.get('/api/events'),
            api.get('/api/analysis/latest'),
            api.get('/api/scheduler/status'),
            api.get('/api/btc-signal/latest'),
            api.get('/api/trading/status')
        ]);

        if (eventsRes.success) {
            state.events = eventsRes.events;
            renderDashboardStats(eventsRes);
        }

        if (reportRes.success && reportRes.report) {
            state.latestReport = reportRes.report;
            renderDashboardReport(reportRes.report);
        } else {
            document.getElementById('dashboard-report').innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">🔮</div>
                    <h3>暂无分析报告</h3>
                    <p>点击「开始分析」获取第一份预测报告</p>
                    <button class="btn btn-primary" style="margin-top:16px" onclick="triggerAnalysis()">
                        🚀 开始分析
                    </button>
                </div>`;
        }

        if (schedulerRes.success) {
            state.schedulerStatus = schedulerRes.scheduler;
            renderSchedulerStatus(schedulerRes.scheduler);
        }

        if (btcSignalRes.success) {
            state.latestBtcSignal = btcSignalRes.signal;
        }

        if (tradingStatusRes.success) {
            state.tradingStatus = tradingStatusRes.trading;
        }
    } catch (e) {
        console.error('Dashboard 加载失败:', e);
    }
}

function renderDashboardStats(eventsRes) {
    const events = eventsRes.events || [];
    const totalVolume24h = events.reduce((s, e) => s + (e.volume_24hr || 0), 0);
    const totalVolume = events.reduce((s, e) => s + (e.volume || 0), 0);
    const avgLiquidity = events.length ?
        (events.reduce((s, e) => s + (e.liquidity || 0), 0) / events.length) : 0;

    document.getElementById('stat-events').textContent = events.length;
    document.getElementById('stat-volume').textContent = '$' + formatNumber(totalVolume);
    document.getElementById('stat-volume-24h').textContent = '$' + formatNumber(totalVolume24h);
    document.getElementById('stat-liquidity').textContent = '$' + formatNumber(avgLiquidity);
    document.getElementById('stat-reports').textContent = state.latestReport ?
        new Date(state.latestReport.created_at).toLocaleString('zh-CN', {
            month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
        }) : '暂无';
}

function renderDashboardReport(report) {
    const container = document.getElementById('dashboard-report');
    let html = '';

    // 全局摘要
    if (report.overall_summary) {
        html += `
            <div class="analysis-summary">
                <h3>📊 宏观分析摘要</h3>
                <div class="summary-text">${escapeHtml(report.overall_summary)}</div>
                ${report.risk_assessment ? `<div class="risk-text">⚠️ ${escapeHtml(report.risk_assessment)}</div>` : ''}
            </div>`;
    }

    // 关键事件
    const keyEvents = report.key_events || report.events_summary || [];
    if (keyEvents.length && typeof keyEvents[0] === 'object' && keyEvents[0].title) {
        html += `<div class="card" style="margin-bottom:20px">
            <div class="card-header"><h3>🎯 关键事件</h3></div>
            <div class="card-body" style="padding:0">
                <table class="key-events-table">
                    <thead><tr>
                        <th>事件</th><th>概率</th><th>趋势</th><th>影响</th>
                    </tr></thead>
                    <tbody>`;
        for (const evt of keyEvents.slice(0, 10)) {
            const trend = evt.trend || '';
            const trendIcon = trend.includes('上') ? '📈' : (trend.includes('下') ? '📉' : '➡️');
            const impact = evt.impact_level || evt.impact || '';
            const impactClass = impact.includes('高') ? 'high' : (impact.includes('低') ? 'low' : 'medium');
            html += `<tr>
                <td style="max-width:300px">${escapeHtml(evt.title || '')}</td>
                <td>${escapeHtml(evt.probability || '')}</td>
                <td>${trendIcon} ${escapeHtml(trend)}</td>
                <td><span class="impact-dot ${impactClass}"></span>${escapeHtml(impact)}</td>
            </tr>`;
        }
        html += '</tbody></table></div></div>';
    }

    // 期货预测摘要（前6个）
    const futures = report.futures_predictions || [];
    if (futures.length) {
        html += `<div class="card" style="margin-bottom:20px">
            <div class="card-header">
                <h3>📈 期货走势预测</h3>
                <button class="btn btn-outline btn-sm" onclick="navigate('futures')">查看全部 →</button>
            </div>
            <div class="card-body"><div class="futures-list">`;
        for (const f of futures.slice(0, 6)) {
            html += renderFuturesCard(f);
        }
        html += '</div></div></div>';
    }

    // 板块分析摘要（前4个）
    const sectors = report.sector_analysis || [];
    if (sectors.length) {
        html += `<div class="card" style="margin-bottom:20px">
            <div class="card-header">
                <h3>🏭 中国板块影响</h3>
                <button class="btn btn-outline btn-sm" onclick="navigate('sectors')">查看全部 →</button>
            </div>
            <div class="card-body"><div class="sector-grid">`;
        for (const s of sectors.slice(0, 4)) {
            html += renderSectorCard(s);
        }
        html += '</div></div></div>';
    }

    // 交易思路
    const ideas = report.trade_ideas || report.stock_recommendations || [];
    if (ideas.length && typeof ideas[0] === 'object' && ideas[0].idea) {
        html += `<div class="card">
            <div class="card-header"><h3>💡 交易思路</h3></div>
            <div class="card-body"><div class="trade-ideas-list">`;
        for (const idea of ideas.slice(0, 5)) {
            const riskClass = (idea.risk_level || '').includes('高') ? 'high' :
                ((idea.risk_level || '').includes('低') ? 'low' : 'medium');
            html += `<div class="trade-idea-card">
                <div class="idea-title">
                    ${escapeHtml(idea.idea || '')}
                    <span class="risk-tag ${riskClass}">${escapeHtml(idea.risk_level || '')}</span>
                </div>
                <div class="idea-desc">${escapeHtml(idea.description || '')}</div>
            </div>`;
        }
        html += '</div></div></div>';
    }

    container.innerHTML = html || '<div class="empty-state"><div class="empty-icon">📊</div><h3>暂无详细数据</h3></div>';
}

function renderSchedulerStatus(scheduler) {
    const el = document.getElementById('scheduler-indicator');
    if (scheduler.running) {
        el.innerHTML = `<span class="pulse-dot"></span> 自动分析已开启 | 下次运行: ${scheduler.next_run ? new Date(scheduler.next_run).toLocaleString('zh-CN') : '等待中'
            }`;
        el.style.display = 'flex';
    } else {
        el.style.display = 'none';
    }
}

// ==================== 事件页面 ====================
async function loadEvents() {
    const container = document.getElementById('events-container');
    container.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>正在获取 hoot-news 数据...</p></div>';

    try {
        const res = await api.get('/api/events');
        if (res.success && res.events.length) {
            state.events = res.events;
            let html = '';
            for (const evt of res.events) {
                html += renderEventCard(evt);
            }
            container.innerHTML = `<div class="events-grid">${html}</div>`;
            document.getElementById('events-count').textContent = res.events.length;
        } else {
            container.innerHTML = '<div class="empty-state"><div class="empty-icon">🌐</div><h3>暂无事件数据</h3><p>请检查网络连接或稍后重试</p></div>';
        }
    } catch (e) {
        container.innerHTML = `<div class="empty-state"><div class="empty-icon">❌</div><h3>加载失败</h3><p>${e.message}</p></div>`;
    }
}

function renderEventCard(evt) {
    const market = evt.markets && evt.markets[0];
    const prob = market && market.prices && market.prices[0] ? (market.prices[0] * 100) : 0;
    const probClass = prob > 70 ? 'high' : (prob < 30 ? 'low' : 'mid');

    const dayChange = market ? market.one_day_change : 0;
    const changeClass = dayChange > 0 ? 'positive' : (dayChange < 0 ? 'negative' : 'neutral');
    const changeText = dayChange ? `${(dayChange * 100).toFixed(1)}%` : '-';

    let tagsHtml = '';
    if (evt.tags) {
        for (const tag of evt.tags.slice(0, 4)) {
            tagsHtml += `<span class="event-tag">${escapeHtml(tag)}</span>`;
        }
    }

    return `<div class="event-card">
        <div class="event-title">${escapeHtml(evt.title)}</div>
        <div class="event-meta">
            <span>💰 $${formatNumber(evt.volume_24hr)}/24h</span>
            <span>📊 $${formatNumber(evt.volume)} 总量</span>
            <span class="price-change ${changeClass}">${dayChange > 0 ? '▲' : (dayChange < 0 ? '▼' : '')} ${changeText}</span>
        </div>
        <div class="event-tags">${tagsHtml}</div>
        ${market && !market.closed ? `
            <div class="prob-bar-container">
                <div class="prob-bar-label">
                    <span>${escapeHtml(market.question || 'Yes')}</span>
                    <span>${prob.toFixed(1)}%</span>
                </div>
                <div class="prob-bar">
                    <div class="prob-bar-fill ${probClass}" style="width:${prob}%"></div>
                </div>
            </div>` : ''}
    </div>`;
}

// ==================== 期货预测页面 ====================
async function loadFutures() {
    const container = document.getElementById('futures-container');

    if (state.latestReport && state.latestReport.futures_predictions) {
        const futures = state.latestReport.futures_predictions;
        if (futures.length) {
            let html = '';
            for (const f of futures) {
                html += renderFuturesCard(f);
            }
            container.innerHTML = `<div class="futures-list">${html}</div>`;
            return;
        }
    }

    container.innerHTML = `<div class="empty-state">
        <div class="empty-icon">📈</div>
        <h3>暂无期货预测数据</h3>
        <p>请先执行一次分析以获取预测结果</p>
        <button class="btn btn-primary" style="margin-top:16px" onclick="triggerAnalysis()">🚀 开始分析</button>
    </div>`;
}

function renderFuturesCard(f) {
    const direction = f.direction || '';
    const dirClass = direction.includes('涨') ? 'bullish' :
        (direction.includes('跌') ? 'bearish' : 'neutral');
    const confidence = f.confidence || 50;
    const confColor = confidence > 70 ? 'var(--accent-green)' :
        (confidence > 40 ? 'var(--accent-yellow)' : 'var(--accent-red)');

    let factorsHtml = '';
    if (f.key_factors) {
        for (const factor of f.key_factors) {
            factorsHtml += `<span class="factor-tag">${escapeHtml(factor)}</span>`;
        }
    }

    return `<div class="futures-card">
        <div class="futures-header">
            <div>
                <div class="futures-name">${escapeHtml(f.name || '')}</div>
                <div class="futures-name-en">${escapeHtml(f.name_en || '')}</div>
            </div>
            <span class="direction-badge ${dirClass}">${escapeHtml(direction)}</span>
        </div>
        <div style="display:flex;justify-content:space-between;font-size:0.8rem;color:var(--text-muted);margin-bottom:4px">
            <span>信心指数</span>
            <span style="color:${confColor};font-weight:600">${confidence}%</span>
        </div>
        <div class="confidence-bar">
            <div class="confidence-bar-fill" style="width:${confidence}%;background:${confColor}"></div>
        </div>
        ${f.time_horizon ? `<div style="font-size:0.78rem;color:var(--text-muted);margin-top:4px">⏱ ${escapeHtml(f.time_horizon)}</div>` : ''}
        <div class="reasoning">${escapeHtml(f.reasoning || '')}</div>
        ${factorsHtml ? `<div class="key-factors">${factorsHtml}</div>` : ''}
    </div>`;
}

// ==================== 板块分析页面 ====================
async function loadSectors() {
    const container = document.getElementById('sectors-container');

    if (state.latestReport && state.latestReport.sector_analysis) {
        const sectors = state.latestReport.sector_analysis;
        if (sectors.length) {
            let html = '';
            for (const s of sectors) {
                html += renderSectorCard(s);
            }
            container.innerHTML = `<div class="sector-grid">${html}</div>`;
            return;
        }
    }

    container.innerHTML = `<div class="empty-state">
        <div class="empty-icon">🏭</div>
        <h3>暂无板块分析数据</h3>
        <p>请先执行一次分析以获取板块影响评估</p>
        <button class="btn btn-primary" style="margin-top:16px" onclick="triggerAnalysis()">🚀 开始分析</button>
    </div>`;
}

function renderSectorCard(s) {
    const impact = s.impact || '';
    const impactClass = impact.includes('利好') ? 'positive' :
        (impact.includes('利空') ? 'negative' : 'neutral');
    const impactIcon = impact.includes('利好') ? '🟢' :
        (impact.includes('利空') ? '🔴' : '🟡');

    let stocksHtml = '';
    if (s.stocks && s.stocks.length) {
        stocksHtml = '<div class="stock-list">';
        for (const st of s.stocks.slice(0, 5)) {
            const actionClass = (st.action || '').includes('关注') ? 'buy' :
                ((st.action || '').includes('回避') ? 'sell' : 'watch');
            stocksHtml += `<div class="stock-item">
                <span><span class="stock-code">${escapeHtml(st.code || '')}</span> ${escapeHtml(st.name || '')}</span>
                <span class="stock-action ${actionClass}">${escapeHtml(st.action || '')}</span>
            </div>`;
        }
        stocksHtml += '</div>';
    }

    const related = s.related_futures ? s.related_futures.join(', ') : '';

    return `<div class="sector-card">
        <div class="sector-header">
            <span class="sector-name">${impactIcon} ${escapeHtml(s.sector || '')}</span>
            <span class="impact-badge ${impactClass}">${escapeHtml(impact)} ${escapeHtml(s.direction || '')}</span>
        </div>
        ${related ? `<div style="font-size:0.78rem;color:var(--text-muted);margin-bottom:8px">📦 关联期货: ${escapeHtml(related)}</div>` : ''}
        <div class="reasoning" style="margin-bottom:8px">${escapeHtml(s.reasoning || '')}</div>
        ${stocksHtml}
    </div>`;
}

// ==================== 历史记录页面 ====================
async function loadHistory() {
    const container = document.getElementById('history-container');
    container.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>加载中...</p></div>';

    try {
        const res = await api.get('/api/analysis/history?per_page=30');
        if (res.success && res.reports && res.reports.length) {
            state.history = res.reports;
            let html = '<div class="timeline">';
            for (const r of res.reports) {
                const date = new Date(r.created_at);
                const futuresCount = (r.futures_predictions || []).length;
                const sectorsCount = (r.sector_analysis || []).length;
                html += `<div class="timeline-item" onclick="viewReport(${r.id})">
                    <div class="timeline-date">${date.toLocaleString('zh-CN')}</div>
                    <div class="timeline-title">分析报告 #${r.id} — ${r.events_count || 0} 个事件</div>
                    <div class="timeline-preview">
                        📈 ${futuresCount} 个期货品种预测 | 🏭 ${sectorsCount} 个板块分析
                        ${r.dingtalk_sent ? ' | ✅ 已推送钉钉' : ''}
                    </div>
                    <div class="timeline-preview" style="margin-top:4px">${escapeHtml((r.overall_summary || '').substring(0, 100))}...</div>
                </div>`;
            }
            html += '</div>';
            container.innerHTML = html;
        } else {
            container.innerHTML = '<div class="empty-state"><div class="empty-icon">📜</div><h3>暂无历史记录</h3><p>执行分析后将在这里显示历史记录</p></div>';
        }
    } catch (e) {
        container.innerHTML = `<div class="empty-state"><div class="empty-icon">❌</div><h3>加载失败</h3><p>${e.message}</p></div>`;
    }
}

async function viewReport(reportId) {
    try {
        const res = await api.get(`/api/analysis/${reportId}`);
        if (res.success && res.report) {
            state.latestReport = res.report;
            navigate('dashboard');
            showToast(`已加载报告 #${reportId}`, 'info');
        }
    } catch (e) {
        showToast('加载报告失败', 'error');
    }
}

// ==================== 设置页面 ====================
async function loadSettings() {
    try {
        const [configRes, schedulerRes, tradingRes] = await Promise.all([
            api.get('/api/config'),
            api.get('/api/scheduler/status'),
            api.get('/api/trading/status')
        ]);

        if (configRes.success) {
            state.config = configRes.config;
            fillSettingsForm(configRes.config);
        }

        if (schedulerRes.success) {
            state.schedulerStatus = schedulerRes.scheduler;
            document.getElementById('scheduler-toggle').checked = schedulerRes.scheduler.running;
        }

        if (tradingRes.success) {
            state.tradingStatus = tradingRes.trading;
        }
    } catch (e) {
        showToast('加载配置失败', 'error');
    }
}

function fillSettingsForm(config) {
    const llm = config.llm || {};
    document.getElementById('llm-base-url').value = llm.base_url || '';
    document.getElementById('llm-api-key').value = llm.api_key || '';
    document.getElementById('llm-model').value = llm.model || 'gpt-4o-mini';
    document.getElementById('llm-temperature').value = llm.temperature || 0.7;
    document.getElementById('llm-max-tokens').value = llm.max_tokens || 4096;

    const dt = config.dingtalk || {};
    document.getElementById('dingtalk-url').value = dt.webhook_url || '';
    document.getElementById('dingtalk-secret').value = dt.secret || '';
    document.getElementById('dingtalk-enabled').checked = dt.enabled || false;

    const sched = config.scheduler || {};
    document.getElementById('scheduler-interval').value = sched.interval_minutes || 60;

    const trading = config.trading_automation || {};
    document.getElementById('trading-enabled').checked = trading.enabled || false;
    document.getElementById('trading-symbol').value = trading.symbol || 'BTC';
    document.getElementById('trading-confidence-threshold').value = trading.confidence_threshold ?? 0;
    document.getElementById('trading-okx-path').value = trading.okx_project_path || '';
    document.getElementById('trading-flatten-switch').checked = trading.flatten_on_switch ?? true;
    document.getElementById('trading-flatten-neutral').checked = trading.flatten_on_neutral ?? true;
}

async function saveSettings(section) {
    try {
        let updates = {};
        if (section === 'llm') {
            const apiKey = document.getElementById('llm-api-key').value;
            updates = {
                llm: {
                    base_url: document.getElementById('llm-base-url').value,
                    model: document.getElementById('llm-model').value,
                    temperature: parseFloat(document.getElementById('llm-temperature').value),
                    max_tokens: parseInt(document.getElementById('llm-max-tokens').value)
                }
            };
            // 只在非掩码时更新 API Key
            if (apiKey && !apiKey.includes('***')) {
                updates.llm.api_key = apiKey;
            }
        } else if (section === 'dingtalk') {
            const secret = document.getElementById('dingtalk-secret').value;
            updates = {
                dingtalk: {
                    webhook_url: document.getElementById('dingtalk-url').value,
                    enabled: document.getElementById('dingtalk-enabled').checked
                }
            };
            if (secret && !secret.includes('***')) {
                updates.dingtalk.secret = secret;
            }
        } else if (section === 'scheduler') {
            const interval = parseInt(document.getElementById('scheduler-interval').value);
            updates = {
                scheduler: { interval_minutes: interval }
            };
        } else if (section === 'trading') {
            updates = {
                trading_automation: {
                    enabled: document.getElementById('trading-enabled').checked,
                    symbol: document.getElementById('trading-symbol').value || 'BTC',
                    confidence_threshold: parseInt(document.getElementById('trading-confidence-threshold').value) || 0,
                    okx_project_path: document.getElementById('trading-okx-path').value.trim(),
                    flatten_on_switch: document.getElementById('trading-flatten-switch').checked,
                    flatten_on_neutral: document.getElementById('trading-flatten-neutral').checked
                }
            };
        }

        const res = await api.post('/api/config', updates);
        if (res.success) {
            showToast('配置已保存', 'success');
            await Promise.all([loadSettings(), refreshTradingControl(true)]);
        } else {
            showToast(res.error || '保存失败', 'error');
        }
    } catch (e) {
        showToast('保存失败: ' + e.message, 'error');
    }
}

async function toggleScheduler() {
    try {
        const enabled = document.getElementById('scheduler-toggle').checked;
        const interval = parseInt(document.getElementById('scheduler-interval').value) || 60;

        const res = await api.post('/api/scheduler/toggle', { enabled, interval_minutes: interval });
        if (res.success) {
            showToast(enabled ? '定时分析已开启' : '定时分析已关闭', 'success');
            state.schedulerStatus = res.scheduler;
            renderSchedulerStatus(res.scheduler);
        } else {
            showToast(res.error || '操作失败', 'error');
        }
    } catch (e) {
        showToast('操作失败: ' + e.message, 'error');
    }
}

async function testDingtalk() {
    try {
        const res = await api.post('/api/dingtalk/test');
        showToast(res.message || (res.success ? '发送成功' : '发送失败'), res.success ? 'success' : 'error');
    } catch (e) {
        showToast('测试失败: ' + e.message, 'error');
    }
}

// ==================== 交易控制页面 ====================
async function loadTradingControl() {
    await refreshTradingControl(true);
}

async function refreshTradingControl(silent = false) {
    const statusPanel = document.getElementById('trading-status-panel');
    const signalPanel = document.getElementById('trading-signal-panel');
    const runtimePanel = document.getElementById('trading-runtime-panel');

    if (!silent) {
        statusPanel.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>刷新交易状态中...</p></div>';
        signalPanel.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>刷新信号中...</p></div>';
        runtimePanel.innerHTML = '<div class="empty-state"><div class="loading-spinner"></div><p>刷新运行信息中...</p></div>';
    }

    try {
        const [signalRes, tradingRes] = await Promise.all([
            api.get('/api/btc-signal/latest'),
            api.get('/api/trading/status')
        ]);

        if (signalRes.success) {
            state.latestBtcSignal = signalRes.signal;
        }

        if (tradingRes.success) {
            state.tradingStatus = tradingRes.trading;
        }

        renderTradingSummary(state.latestBtcSignal, state.tradingStatus);
        renderTradingStatusPanel(state.tradingStatus);
        renderTradingSignalPanel(state.latestBtcSignal);
        renderTradingRuntimePanel(state.tradingStatus);
    } catch (e) {
        statusPanel.innerHTML = `<div class="empty-state"><div class="empty-icon">❌</div><h3>状态加载失败</h3><p>${escapeHtml(e.message)}</p></div>`;
        signalPanel.innerHTML = `<div class="empty-state"><div class="empty-icon">❌</div><h3>信号加载失败</h3><p>${escapeHtml(e.message)}</p></div>`;
        runtimePanel.innerHTML = `<div class="empty-state"><div class="empty-icon">❌</div><h3>运行信息加载失败</h3><p>${escapeHtml(e.message)}</p></div>`;
    }
}

function renderTradingSummary(signal, trading) {
    const directionMap = {
        bullish: '看涨',
        bearish: '看跌',
        neutral: '震荡'
    };
    const modeMap = {
        long: '做多',
        short: '做空',
        stopped: '停止'
    };

    document.getElementById('trading-btc-direction').textContent =
        directionMap[signal?.normalized_direction] || '暂无';
    document.getElementById('trading-current-mode').textContent =
        modeMap[trading?.current_mode] || '未知';
    document.getElementById('trading-confidence').textContent =
        signal ? `${signal.confidence || 0}%` : '暂无';
    document.getElementById('trading-automation-enabled').textContent =
        trading?.automation_enabled ? '已开启' : '关闭';
}

function renderTradingStatusPanel(trading) {
    const panel = document.getElementById('trading-status-panel');
    if (!trading) {
        panel.innerHTML = '<div class="empty-state"><div class="empty-icon">🎛️</div><h3>暂无交易状态</h3></div>';
        return;
    }

    const processPids = trading.process_pids || {};
    const currentMode = trading.current_mode || 'stopped';
    const currentModeLabel = currentMode === 'long' ? '做多运行中' :
        (currentMode === 'short' ? '做空运行中' : '全部停止');
    const modeClass = currentMode === 'long' ? 'positive' :
        (currentMode === 'short' ? 'negative' : 'neutral');

    panel.innerHTML = `
        <div class="trading-status-grid">
            <div class="status-chip ${modeClass}">${currentModeLabel}</div>
            <div class="status-chip ${trading.automation_enabled ? 'positive' : 'neutral'}">
                自动交易 ${trading.automation_enabled ? '开启' : '关闭'}
            </div>
            <div class="status-chip neutral">最低置信度 ${trading.confidence_threshold ?? 0}%</div>
        </div>
        <div class="runtime-list">
            <div class="runtime-item"><span>做多进程 PID</span><strong>${processPids.long || '-'}</strong></div>
            <div class="runtime-item"><span>做空进程 PID</span><strong>${processPids.short || '-'}</strong></div>
            <div class="runtime-item"><span>最后动作</span><strong>${escapeHtml(trading.last_action || '-')}</strong></div>
            <div class="runtime-item"><span>最后动作时间</span><strong>${formatDateTime(trading.last_action_at)}</strong></div>
        </div>
    `;
}

function renderTradingSignalPanel(signal) {
    const panel = document.getElementById('trading-signal-panel');
    if (!signal) {
        panel.innerHTML = '<div class="empty-state"><div class="empty-icon">🪙</div><h3>暂无 BTC 信号</h3></div>';
        return;
    }

    const directionMap = {
        bullish: { label: '看涨', className: 'bullish' },
        bearish: { label: '看跌', className: 'bearish' },
        neutral: { label: '震荡', className: 'neutral' }
    };
    const direction = directionMap[signal.normalized_direction] || directionMap.neutral;
    const factors = signal.key_factors || [];

    panel.innerHTML = `
        <div class="trading-signal-header">
            <div>
                <div class="futures-name">${escapeHtml(signal.source_name || 'BTC')}</div>
                <div class="futures-name-en">${escapeHtml(signal.source_name_en || 'Bitcoin')}</div>
            </div>
            <span class="direction-badge ${direction.className}">${direction.label}</span>
        </div>
        <div class="confidence-bar">
            <div class="confidence-bar-fill" style="width:${signal.confidence || 0}%;background:${signal.normalized_direction === 'bullish' ? 'var(--accent-green)' : (signal.normalized_direction === 'bearish' ? 'var(--accent-red)' : 'var(--accent-yellow)')}"></div>
        </div>
        <div class="runtime-list">
            <div class="runtime-item"><span>原始方向</span><strong>${escapeHtml(signal.direction_raw || '-')}</strong></div>
            <div class="runtime-item"><span>信心值</span><strong>${signal.confidence || 0}%</strong></div>
            <div class="runtime-item"><span>周期</span><strong>${escapeHtml(signal.time_horizon || '-')}</strong></div>
            <div class="runtime-item"><span>报告 ID</span><strong>${signal.report_id || '-'}</strong></div>
        </div>
        <div class="reasoning trading-reasoning">${escapeHtml(signal.reasoning || '暂无推理说明')}</div>
        ${factors.length ? `<div class="key-factors">${factors.map((factor) => `<span class="factor-tag">${escapeHtml(factor)}</span>`).join('')}</div>` : ''}
    `;
}

function renderTradingRuntimePanel(trading) {
    const panel = document.getElementById('trading-runtime-panel');
    if (!trading) {
        panel.innerHTML = '<div class="empty-state"><div class="empty-icon">🧾</div><h3>暂无运行信息</h3></div>';
        return;
    }

    panel.innerHTML = `
        <div class="runtime-list">
            <div class="runtime-item"><span>OKX 项目路径</span><strong class="runtime-path">${escapeHtml(trading.okx_project_path || '-')}</strong></div>
            <div class="runtime-item"><span>当前模式</span><strong>${escapeHtml(trading.current_mode || '-')}</strong></div>
            <div class="runtime-item"><span>最后报告 ID</span><strong>${trading.last_report_id || '-'}</strong></div>
            <div class="runtime-item"><span>自动交易</span><strong>${trading.automation_enabled ? '开启' : '关闭'}</strong></div>
        </div>
        <div class="trading-note">
            当前页的操作会直接调用后端交易联动 API。若 OKX 项目是实盘配置，按钮操作可能影响真实仓位。
        </div>
    `;
}

async function syncTrading(force = false) {
    const btnText = force ? '已强制同步交易状态' : '已按当前开关同步交易状态';
    try {
        const res = await api.post('/api/trading/sync', { force });
        if (res.success) {
            state.latestBtcSignal = res.signal || state.latestBtcSignal;
            state.tradingStatus = res.trading?.state || state.tradingStatus;
            showToast(btnText, 'success');
            await refreshTradingControl(true);
        } else {
            showToast(res.error || '同步失败', 'error');
        }
    } catch (e) {
        showToast('同步失败: ' + e.message, 'error');
    }
}

async function stopTrading(flatten = false) {
    try {
        const res = await api.post('/api/trading/stop', { flatten });
        if (res.success) {
            state.tradingStatus = res.trading?.state || state.tradingStatus;
            showToast(flatten ? '已停止交易程序，并尝试平仓' : '已停止全部交易程序', 'success');
            await refreshTradingControl(true);
        } else {
            showToast(res.error || '停止失败', 'error');
        }
    } catch (e) {
        showToast('停止失败: ' + e.message, 'error');
    }
}

// ==================== 核心操作 ====================
async function triggerAnalysis() {
    const btn = document.getElementById('btn-analyze');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner"></span> 分析中...';
    }

    showToast('正在获取数据并调用 AI 分析，请稍候...', 'info');

    try {
        const res = await api.post('/api/analyze');
        if (res.success) {
            state.latestReport = res.report;
            state.latestBtcSignal = res.btc_signal || state.latestBtcSignal;
            state.tradingStatus = res.trading?.state || state.tradingStatus;
            const btcDirection = res.btc_signal?.normalized_direction;
            const btcLabel = btcDirection === 'bullish' ? 'BTC 看涨' :
                (btcDirection === 'bearish' ? 'BTC 看跌' : 'BTC 震荡');
            showToast(`分析完成，${btcLabel}`, 'success');

            if (state.currentPage === 'dashboard') {
                renderDashboardReport(res.report);
                renderDashboardStats({ events: state.events });
            }
            if (state.currentPage === 'trading') {
                await refreshTradingControl(true);
            }
        } else {
            showToast(res.error || '分析失败', 'error');
        }
    } catch (e) {
        showToast('分析请求失败: ' + e.message, 'error');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '🚀 开始分析';
        }
    }
}

async function refreshEvents() {
    const btn = document.querySelector('.btn-refresh');
    if (btn) btn.classList.add('refreshing');

    try {
        await loadEvents();
        showToast('事件数据已刷新', 'success');
    } catch (e) {
        showToast('刷新失败', 'error');
    } finally {
        if (btn) btn.classList.remove('refreshing');
    }
}

async function sendReportDingtalk() {
    if (!state.latestReport) {
        showToast('暂无报告可推送', 'warning');
        return;
    }

    try {
        const res = await api.post(`/api/dingtalk/send/${state.latestReport.id}`);
        showToast(res.success ? '报告已推送到钉钉' : '推送失败', res.success ? 'success' : 'error');
    } catch (e) {
        showToast('推送失败: ' + e.message, 'error');
    }
}

// ==================== 工具函数 ====================
function formatNumber(num) {
    if (!num) return '0';
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toFixed(0);
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDateTime(value) {
    if (!value) return '-';
    try {
        return new Date(value).toLocaleString('zh-CN');
    } catch {
        return value;
    }
}

// ==================== 初始化 ====================
document.addEventListener('DOMContentLoaded', () => {
    // 绑定导航事件
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => navigate(item.dataset.page));
    });

    // 初始加载
    navigate('dashboard');
});
