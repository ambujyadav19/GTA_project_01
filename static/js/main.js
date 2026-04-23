// ============================================================
//                    GLOBAL STATE
// ============================================================
let selectedAuctionType = 'first_price';
let selectedStrategies = ['truthful', 'shaded'];
let strategies = {};
let charts = {};

// ============================================================
//                    INITIALIZATION
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    fetchStrategies();
    setupAuctionTypeButtons();
});

async function fetchStrategies() {
    try {
        const res = await fetch('/api/strategies');
        strategies = await res.json();
        renderStrategyCheckboxes();
    } catch (e) {
        console.error('Failed to fetch strategies:', e);
        // Fallback
        strategies = {
            truthful: { label: 'Truthful', color: '#3b82f6' },
            shaded: { label: 'BNE Optimal (Shaded)', color: '#f59e0b' },
            random: { label: 'Random', color: '#ef4444' },
            aggressive: { label: 'Aggressive', color: '#8b5cf6' },
            conservative: { label: 'Conservative', color: '#10b981' },
            risk_averse: { label: 'Risk Averse', color: '#ec4899' },
        };
        renderStrategyCheckboxes();
    }
}

function renderStrategyCheckboxes() {
    const container = document.getElementById('strategyCheckboxes');
    container.innerHTML = '';
    
    for (const [key, val] of Object.entries(strategies)) {
        const isSelected = selectedStrategies.includes(key);
        const div = document.createElement('div');
        div.className = `strategy-check ${isSelected ? 'selected' : ''}`;
        div.dataset.strategy = key;
        div.innerHTML = `
            <span class="strategy-dot" style="background: ${val.color}"></span>
            <span>${val.label}</span>
            <input type="checkbox" ${isSelected ? 'checked' : ''}>
        `;
        div.addEventListener('click', () => toggleStrategy(key, div));
        container.appendChild(div);
    }
}

function toggleStrategy(key, div) {
    const idx = selectedStrategies.indexOf(key);
    if (idx > -1) {
        if (selectedStrategies.length <= 2) return; // Min 2 strategies
        selectedStrategies.splice(idx, 1);
        div.classList.remove('selected');
    } else {
        if (selectedStrategies.length >= 6) return; // Max 6
        selectedStrategies.push(key);
        div.classList.add('selected');
    }
}

function setupAuctionTypeButtons() {
    document.querySelectorAll('.auction-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.auction-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            selectedAuctionType = btn.dataset.type;
        });
    });
}

// ============================================================
//                    RUN SIMULATION
// ============================================================
async function runSimulation() {
    const loading = document.getElementById('loading');
    const resultsSection = document.getElementById('resultsSection');
    const comparisonSection = document.getElementById('comparisonSection');
    const theoryPanel = document.getElementById('theoryPanel');
    
    loading.classList.add('active');
    resultsSection.style.display = 'none';
    comparisonSection.style.display = 'none';
    theoryPanel.style.display = 'none';
    
    const params = {
        auction_type: selectedAuctionType,
        strategies: selectedStrategies,
        n_bidders: parseInt(document.getElementById('nBidders').value),
        n_rounds: parseInt(document.getElementById('nRounds').value),
        val_min: 0,
        val_max: parseInt(document.getElementById('valMax').value),
    };
    
    try {
        const res = await fetch('/api/simulate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params),
        });
        const data = await res.json();
        
        loading.classList.remove('active');
        displayTheory(data.theory, params);
        displayResults(data, params);
        
        theoryPanel.style.display = 'block';
        resultsSection.style.display = 'block';
        
        // Smooth scroll
        theoryPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (e) {
        loading.classList.remove('active');
        alert('Simulation failed. Check console for details.');
        console.error(e);
    }
}

// ============================================================
//                    COMPARE AUCTIONS
// ============================================================
async function compareAuctions() {
    const loading = document.getElementById('loading');
    const resultsSection = document.getElementById('resultsSection');
    const comparisonSection = document.getElementById('comparisonSection');
    const theoryPanel = document.getElementById('theoryPanel');
    
    loading.classList.add('active');
    resultsSection.style.display = 'none';
    comparisonSection.style.display = 'none';
    theoryPanel.style.display = 'none';
    
    const params = {
        strategies: selectedStrategies,
        n_bidders: parseInt(document.getElementById('nBidders').value),
        n_rounds: parseInt(document.getElementById('nRounds').value),
        val_min: 0,
        val_max: parseInt(document.getElementById('valMax').value),
    };
    
    try {
        const res = await fetch('/api/compare', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params),
        });
        const data = await res.json();
        
        loading.classList.remove('active');
        displayComparison(data, params);
        
        comparisonSection.style.display = 'block';
        comparisonSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (e) {
        loading.classList.remove('active');
        alert('Comparison failed.');
        console.error(e);
    }
}

// ============================================================
//                    DISPLAY THEORY
// ============================================================
function displayTheory(theory, params) {
    const grid = document.getElementById('theoryGrid');
    const n = params.n_bidders;
    const auctionLabels = {
        first_price: 'First-Price Sealed-Bid',
        second_price: 'Second-Price (Vickrey)',
        english: 'English (Ascending)',
    };
    
    grid.innerHTML = `
        <div class="theory-card">
            <div class="theory-label">Auction Format</div>
            <div class="theory-value" style="font-size:1.1rem;">${auctionLabels[params.auction_type]}</div>
        </div>
        <div class="theory-card">
            <div class="theory-label">Expected Revenue (Theory)</div>
            <div class="theory-value">${theory.expected_revenue}</div>
            <div class="theory-formula">E[R] = V_max × (n-1)/(n+1)</div>
        </div>
        <div class="theory-card">
            <div class="theory-label">Optimal Bid Shade (FPSB)</div>
            <div class="theory-value">${(theory.shade_factor * 100).toFixed(1)}%</div>
            <div class="theory-formula">β(v) = (${n-1}/${n}) × v</div>
        </div>
        <div class="theory-card">
            <div class="theory-label">Expected Winner Value</div>
            <div class="theory-value">${theory.expected_winner_valuation}</div>
            <div class="theory-formula">E[V₍ₙ₎] = V_max × n/(n+1)</div>
        </div>
        <div class="theory-card">
            <div class="theory-label">Expected Winner Profit</div>
            <div class="theory-value">${theory.expected_winner_profit}</div>
            <div class="theory-formula">E[π] = V_max / [n(n+1)]</div>
        </div>
    `;
}

// ============================================================
//                    DISPLAY RESULTS
// ============================================================
function displayResults(data, params) {
    displayKPIs(data);
    renderWinRateChart(data.summary);
    renderProfitChart(data.summary);
    renderRevenueChart(data.revenue);
    renderProfitPieChart(data.summary);
    renderResultsTable(data.summary, data.n_rounds);
    renderSampleRounds(data.sample_rounds);
}

function displayKPIs(data) {
    const row = document.getElementById('kpiRow');
    const auctionLabels = {
        first_price: '🔒 First-Price',
        second_price: '🏆 Vickrey',
        english: '⬆️ English',
    };
    
    row.innerHTML = `
        <div class="kpi-card blue">
            <div class="kpi-icon"><i class="fas fa-gavel"></i></div>
            <div class="kpi-value">${auctionLabels[data.auction_type]}</div>
            <div class="kpi-label">Auction Type</div>
        </div>
        <div class="kpi-card green">
            <div class="kpi-icon"><i class="fas fa-dollar-sign"></i></div>
            <div class="kpi-value">${data.revenue.average}</div>
            <div class="kpi-label">Avg Revenue</div>
        </div>
        <div class="kpi-card yellow">
            <div class="kpi-icon"><i class="fas fa-bullseye"></i></div>
            <div class="kpi-value">${data.efficiency}%</div>
            <div class="kpi-label">Efficiency</div>
        </div>
        <div class="kpi-card purple">
            <div class="kpi-icon"><i class="fas fa-sync-alt"></i></div>
            <div class="kpi-value">${data.n_rounds}</div>
            <div class="kpi-label">Rounds Simulated</div>
        </div>
    `;
}

// ============================================================
//                    CHART RENDERERS
// ============================================================
function destroyChart(id) {
    if (charts[id]) {
        charts[id].destroy();
        delete charts[id];
    }
}

function getChartDefaults() {
    return {
        color: '#94a3b8',
        borderColor: '#334155',
        font: { family: "'Inter', sans-serif" },
    };
}

function renderWinRateChart(summary) {
    destroyChart('winRate');
    const ctx = document.getElementById('winRateChart').getContext('2d');
    
    const labels = [];
    const values = [];
    const colors = [];
    
    for (const [key, val] of Object.entries(summary)) {
        labels.push(val.label);
        values.push(val.win_rate);
        colors.push(val.color);
    }
    
    charts['winRate'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Win Rate (%)',
                data: values,
                backgroundColor: colors.map(c => c + '88'),
                borderColor: colors,
                borderWidth: 2,
                borderRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#1e293b' },
                },
                x: {
                    ticks: { color: '#94a3b8', font: { size: 11 } },
                    grid: { display: false },
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                }
            }
        }
    });
}

function renderProfitChart(summary) {
    destroyChart('profit');
    const ctx = document.getElementById('profitChart').getContext('2d');
    
    const labels = [];
    const avgProfits = [];
    const totalProfits = [];
    const colors = [];
    
    for (const [key, val] of Object.entries(summary)) {
        labels.push(val.label);
        avgProfits.push(val.avg_profit);
        totalProfits.push(val.total_profit);
        colors.push(val.color);
    }
    
    charts['profit'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Avg Profit (when winning)',
                    data: avgProfits,
                    backgroundColor: colors.map(c => c + '88'),
                    borderColor: colors,
                    borderWidth: 2,
                    borderRadius: 6,
                },
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#1e293b' },
                },
                x: {
                    ticks: { color: '#94a3b8', font: { size: 11 } },
                    grid: { display: false },
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                }
            }
        }
    });
}

function renderRevenueChart(revenue) {
    destroyChart('revenue');
    const ctx = document.getElementById('revenueChart').getContext('2d');
    
    const labels = revenue.per_round.map((_, i) => i + 1);
    
    charts['revenue'] = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label: 'Revenue',
                data: revenue.per_round,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                borderWidth: 2,
            }, {
                label: 'Average',
                data: Array(revenue.per_round.length).fill(revenue.average),
                borderColor: '#f59e0b',
                borderDash: [8, 4],
                pointRadius: 0,
                borderWidth: 2,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#1e293b' },
                },
                x: {
                    ticks: { color: '#94a3b8', maxTicksLimit: 10 },
                    grid: { display: false },
                    title: { display: true, text: 'Round', color: '#64748b' }
                }
            },
            plugins: {
                legend: {
                    labels: { color: '#94a3b8' }
                },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                }
            }
        }
    });
}

function renderProfitPieChart(summary) {
    destroyChart('profitPie');
    const ctx = document.getElementById('profitPieChart').getContext('2d');
    
    const labels = [];
    const values = [];
    const colors = [];
    
    for (const [key, val] of Object.entries(summary)) {
        labels.push(val.label);
        values.push(Math.max(val.total_profit, 0)); // Avoid negative in pie
        colors.push(val.color);
    }
    
    charts['profitPie'] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: colors.map(c => c + 'cc'),
                borderColor: colors,
                borderWidth: 2,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', padding: 15, font: { size: 12 } }
                },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                }
            }
        }
    });
}

// ============================================================
//                    TABLES
// ============================================================
function renderResultsTable(summary, nRounds) {
    const tbody = document.getElementById('resultsTableBody');
    tbody.innerHTML = '';
    
    for (const [key, val] of Object.entries(summary)) {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>
                <div class="strategy-label-cell">
                    <span class="strategy-dot" style="background: ${val.color}"></span>
                    ${val.label}
                </div>
            </td>
            <td><strong>${val.wins}</strong></td>
            <td><strong>${val.win_rate}%</strong></td>
            <td>${val.avg_bid}</td>
            <td>${val.avg_profit}</td>
            <td style="font-weight:700; color: ${val.total_profit >= 0 ? '#10b981' : '#ef4444'}">
                ${val.total_profit}
            </td>
        `;
        tbody.appendChild(tr);
    }
}

function renderSampleRounds(rounds) {
    const container = document.getElementById('roundsContainer');
    container.innerHTML = '';
    
    rounds.forEach((round, idx) => {
        const card = document.createElement('div');
        card.className = 'round-card';
        
        const biddersHtml = round.map(b => {
            const strat = strategies[b.strategy] || { label: b.strategy, color: '#666' };
            const isWinner = b.is_winner;
            return `
                <div class="bidder-chip ${isWinner ? 'winner' : ''}">
                    <span class="strategy-dot" style="background: ${strat.color}; width:8px; height:8px;"></span>
                    <span>${strat.label}</span>
                    <span class="chip-val">v:${b.valuation} → b:${b.bid}</span>
                    ${isWinner ? `<span class="winner-badge">WON → paid ${b.price_paid} (π=${b.profit})</span>` : ''}
                </div>
            `;
        }).join('');
        
        card.innerHTML = `
            <div class="round-header">
                <i class="fas fa-play-circle"></i> Round ${idx + 1}
            </div>
            <div class="round-bidders">${biddersHtml}</div>
        `;
        container.appendChild(card);
    });
}

// ============================================================
//                    COMPARISON DISPLAY
// ============================================================
function displayComparison(data, params) {
    renderCompareRevenueChart(data);
    renderCompareEfficiencyChart(data);
    renderComparisonTable(data, params);
}

function renderCompareRevenueChart(data) {
    destroyChart('compareRevenue');
    const ctx = document.getElementById('compareRevenueChart').getContext('2d');
    
    const labels = ['First-Price', 'Second-Price (Vickrey)', 'English'];
    const keys = ['first_price', 'second_price', 'english'];
    const colors = ['#3b82f6', '#f59e0b', '#10b981'];
    
    const revenues = keys.map(k => data[k].revenue.average);
    const theoryRev = data['first_price'].theory.expected_revenue;
    
    charts['compareRevenue'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Simulated Revenue',
                    data: revenues,
                    backgroundColor: colors.map(c => c + '88'),
                    borderColor: colors,
                    borderWidth: 2,
                    borderRadius: 6,
                },
                {
                    label: 'Theory (Revenue Equivalence)',
                    data: [theoryRev, theoryRev, theoryRev],
                    backgroundColor: 'rgba(239, 68, 68, 0.2)',
                    borderColor: '#ef4444',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    borderRadius: 6,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#1e293b' },
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { display: false },
                }
            },
            plugins: {
                legend: { labels: { color: '#94a3b8' } },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                }
            }
        }
    });
}

function renderCompareEfficiencyChart(data) {
    destroyChart('compareEfficiency');
    const ctx = document.getElementById('compareEfficiencyChart').getContext('2d');
    
    const labels = ['First-Price', 'Second-Price', 'English'];
    const keys = ['first_price', 'second_price', 'english'];
    const colors = ['#3b82f6', '#f59e0b', '#10b981'];
    
    const efficiencies = keys.map(k => data[k].efficiency);
    
    charts['compareEfficiency'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Efficiency (%)',
                data: efficiencies,
                backgroundColor: colors.map(c => c + '88'),
                borderColor: colors,
                borderWidth: 2,
                borderRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#1e293b' },
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { display: false },
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                }
            }
        }
    });
}

function renderComparisonTable(data, params) {
    const tbody = document.getElementById('comparisonTableBody');
    const keys = ['first_price', 'second_price', 'english'];
    const theory = data['first_price'].theory;
    
    const rows = [
        {
            metric: 'Average Revenue',
            values: keys.map(k => data[k].revenue.average),
            theory: theory.expected_revenue,
        },
        {
            metric: 'Revenue Std Dev',
            values: keys.map(k => data[k].revenue.std),
            theory: '—',
        },
        {
            metric: 'Efficiency (%)',
            values: keys.map(k => data[k].efficiency + '%'),
            theory: '100%',
        },
    ];
    
    // Add per-strategy win rates
    for (const s of selectedStrategies) {
        const label = strategies[s]?.label || s;
        rows.push({
            metric: `${label} — Win Rate`,
            values: keys.map(k => {
                const summary = data[k].summary[s];
                return summary ? summary.win_rate + '%' : '—';
            }),
            theory: '—',
        });
        rows.push({
            metric: `${label} — Avg Profit`,
            values: keys.map(k => {
                const summary = data[k].summary[s];
                return summary ? summary.avg_profit : '—';
            }),
            theory: '—',
        });
    }
    
    tbody.innerHTML = rows.map(row => `
        <tr>
            <td>${row.metric}</td>
            ${row.values.map(v => `<td>${v}</td>`).join('')}
            <td style="color: #f59e0b;">${row.theory}</td>
        </tr>
    `).join('');
}