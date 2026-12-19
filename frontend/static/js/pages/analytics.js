/**
 * Analytics Page Logic
 * Dashboard with statistics and charts
 */

let analyticsChart = null;
let confidenceChart = null;

document.addEventListener('DOMContentLoaded', function() {
    loadAnalytics();
});

async function loadAnalytics() {
    try {
        showLoading(document.body, 'Loading analytics...');
        const data = await getAnalytics();

        // Update metrics
        document.querySelector('[data-total]').textContent = data.total || 0;
        document.querySelector('[data-real]').textContent = data.real || 0;
        document.querySelector('[data-fake]').textContent = data.fake || 0;
        document.querySelector('[data-unverifiable]').textContent = data.unverifiable || 0;
        document.querySelector('[data-verified]').textContent = data.verified || 0;

        // Create verdict pie chart
        const verdictCtx = document.getElementById('verdictChart');
        if (verdictCtx && typeof Chart !== 'undefined') {
            if (analyticsChart) analyticsChart.destroy();

            analyticsChart = new Chart(verdictCtx, {
                type: 'doughnut',
                data: {
                    labels: ['Real', 'Fake', 'Unverifiable'],
                    datasets: [{
                        data: [data.real || 0, data.fake || 0, data.unverifiable || 0],
                        backgroundColor: ['#22c55e', '#ef4444', '#f59e0b'],
                        borderColor: '#0f172a'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }

        // Create confidence chart
        const confCtx = document.getElementById('confidenceChart');
        if (confCtx && typeof Chart !== 'undefined') {
            if (confidenceChart) confidenceChart.destroy();

            confidenceChart = new Chart(confCtx, {
                type: 'line',
                data: {
                    labels: (data.latest || []).map((_, i) => `#${i + 1}`),
                    datasets: [{
                        label: 'Confidence Score',
                        data: data.confidence || [],
                        borderColor: '#4c5df1',
                        backgroundColor: 'rgba(76, 93, 241, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            display: true
                        }
                    },
                    scales: {
                        y: {
                            min: 0,
                            max: 100
                        }
                    }
                }
            });
        }

        // Display recent queries
        displayRecentQueries(data.latest || []);

        // Hide loading
        const loaders = document.querySelectorAll('.spinner');
        loaders.forEach(loader => loader.style.display = 'none');
    } catch (error) {
        showError(document.body, 'Failed to load analytics: ' + error.message);
    }
}

function displayRecentQueries(queries) {
    const table = document.querySelector('table tbody');
    if (!table) return;

    if (!queries || queries.length === 0) {
        table.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No queries yet</td></tr>';
        return;
    }

    table.innerHTML = queries.map((q, i) => `
        <tr>
            <td>${i + 1}</td>
            <td>${escapeHTML(truncateText(q.text, 50))}</td>
            <td>${getPredictionBadge(q.label)}</td>
            <td>${q.confidence}%</td>
        </tr>
    `).join('');
}

// Auto-refresh analytics every 30 seconds
setInterval(loadAnalytics, 30000);
