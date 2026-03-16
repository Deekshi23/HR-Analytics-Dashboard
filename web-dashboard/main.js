let employees = [];
let hcGrowthData = [];
let charts = {};

// Chart.js Global Configuration
Chart.defaults.font.family = "'Plus Jakarta Sans', sans-serif";
Chart.defaults.color = "#94a3b8";
Chart.defaults.plugins.tooltip.backgroundColor = "#0f172a";
Chart.defaults.plugins.tooltip.titleFont = { size: 14, weight: 'bold' };
Chart.defaults.plugins.tooltip.padding = 12;
Chart.defaults.plugins.tooltip.cornerRadius = 12;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.padding = 20;

const COLORS = {
    primary: '#6366f1',
    secondary: '#4f46e5',
    accent: '#8b5cf6',
    success: '#10b981',
    warning: '#f59e0b',
    danger: '#ef4444',
    info: '#0ea5e9'
};

// --- Initialization ---
async function init() {
  // --- UI Interactivity (Resilient to data errors) ---
  const reloadBtn = document.getElementById('reloadBtn');
  const settingsBtn = document.getElementById('settingsBtn');

  if (reloadBtn) {
    reloadBtn.addEventListener('click', () => {
      reloadBtn.style.transform = 'rotate(180deg)';
      setTimeout(() => window.location.reload(), 300);
    });
  }

  if (settingsBtn) {
    settingsBtn.addEventListener('click', () => {
      alert("Performance Settings & Theme customization coming soon in Phase 5!");
    });
  }

  // --- Data Loading ---
  try {
    const response = await fetch('/data.json?t=' + new Date().getTime());
    const data = await response.json();
    employees = data.employees;
    hcGrowthData = data.hc_growth;
    
    populateSidebar();
    updateDashboard();

  } catch (err) {
    console.error('Dashboard Engine Error:', err);
  }
}

function animateNumber(id, endValue, duration = 1000) {
    const obj = document.getElementById(id);
    let startValue = 0;
    const startTimestamp = null;
    
    function step(timestamp) {
        if (!startValue) startValue = timestamp;
        const progress = Math.min((timestamp - startValue) / duration, 1);
        const current = Math.floor(progress * endValue);
        
        if (id === 'attritionPct') {
            obj.textContent = (progress * endValue).toFixed(1) + '%';
        } else {
            obj.textContent = current.toLocaleString();
        }
        
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    }
    window.requestAnimationFrame(step);
}

function populateSidebar() {
  const depts = [...new Set(employees.map(e => e.Department))].sort();
  const deptNav = document.getElementById('deptNav');
  const deptNavAll = document.querySelector('#deptNav .sidebar-nav-item[data-value="All"]');
  const reportNav = document.getElementById('reportNav');
  const reportNavAll = document.querySelector('#reportNav .sidebar-nav-item[data-value="All"]');

  deptNavAll.addEventListener('click', function() {
    setActive(deptNav, this);
    setActive(reportNav, reportNavAll);
    updateDashboard();
  });

  reportNavAll.addEventListener('click', function() {
    setActive(reportNav, this);
    setActive(deptNav, deptNavAll);
    updateDashboard();
  });
  
  depts.forEach(dept => {
    const li = document.createElement('li');
    li.className = 'sidebar-nav-item';
    li.innerHTML = `
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg>
      ${dept}
    `;
    li.dataset.value = dept;
    li.addEventListener('click', () => {
      setActive(deptNav, li);
      setActive(reportNav, reportNavAll);
      updateDashboard();
    });
    deptNav.appendChild(li);
  });

  const reportingNames = employees.filter(e => e.ManagerRating >= 4).slice(0, 5).map(e => `${e.FirstName} ${e.LastName}`);
  reportingNames.forEach(name => {
    const li = document.createElement('li');
    li.className = 'sidebar-nav-item';
    li.innerHTML = `
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
      ${name}
    `;
    li.dataset.value = name;
    li.addEventListener('click', () => {
      setActive(reportNav, li);
      setActive(deptNav, deptNavAll);
      updateDashboard();
    });
    reportNav.appendChild(li);
  });
}

function setActive(nav, item) {
  nav.querySelectorAll('.sidebar-nav-item').forEach(li => li.classList.remove('active'));
  item.classList.add('active');
}

function updateDashboard() {
  const activeDeptItem = document.querySelector('#deptNav .active');
  const dept = activeDeptItem ? activeDeptItem.dataset.value : 'All';

  const activeReportItem = document.querySelector('#reportNav .active');
  const person = activeReportItem ? activeReportItem.dataset.value : 'All';

  const filtered = employees.filter(e => {
    let match = true;
    if (dept !== 'All') match = match && (e.Department === dept);
    if (person !== 'All') match = match && (`${e.FirstName} ${e.LastName}` === person);
    return match;
  });

  updateKPIs(filtered);
  renderCharts(filtered);
}

function updateKPIs(data) {
  const total = data.length;
  const attrited = data.filter(e => e.Attrition === 'Yes').length;
  const active = total - attrited;
  const attrRate = total > 0 ? (attrited / total * 100).toFixed(1) : 0;

  animateNumber('overallHC', total);
  animateNumber('activeHC', active);
  animateNumber('attritionCount', attrited);
  animateNumber('attritionPct', parseFloat(attrRate));

  const trendEl = document.getElementById('attritionTrend');
  if (attrRate > 15) {
    trendEl.innerHTML = `<span class="indicator-down">↓ High Attrition</span> Risk`;
  } else {
    trendEl.innerHTML = `<span class="indicator-up">↑ Stable</span> Retention`;
  }

  const avgSatisfaction = data.reduce((acc, e) => acc + (e.JobSatisfaction || 0), 0) / (total || 1);
  const subtext = document.querySelector('#activeHC + .kpi-footer');
  if (subtext) {
    subtext.innerHTML = `<span class="${avgSatisfaction > 3.5 ? 'indicator-up' : 'indicator-down'}">Avg Sat: ${avgSatisfaction.toFixed(1)}/5</span>`;
  }
}

// --- Chart Engines ---

function destroyIfExists(id) {
  if (charts[id]) charts[id].destroy();
}

function getGradient(ctx, color) {
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, color + '66');
    gradient.addColorStop(1, color + '00');
    return gradient;
}

function renderHCGrowth() {
  destroyIfExists('hcGrowthChart');
  const ctx = document.getElementById('hcGrowthChart').getContext('2d');
  
  const gradientLine = ctx.createLinearGradient(0, 0, 0, 300);
  gradientLine.addColorStop(0, 'rgba(99, 102, 241, 0.4)');
  gradientLine.addColorStop(1, 'rgba(99, 102, 241, 0)');

  charts['hcGrowthChart'] = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: hcGrowthData.map(d => d.Hire_Year),
      datasets: [
        {
          label: 'Cumulative',
          data: hcGrowthData.map((d, i) => hcGrowthData.slice(0, i+1).reduce((acc, c) => acc + c.Count, 0)),
          type: 'line',
          borderColor: COLORS.primary,
          borderWidth: 4,
          backgroundColor: gradientLine,
          fill: true,
          tension: 0.4,
          pointRadius: 4,
          pointHoverRadius: 6,
          pointBackgroundColor: COLORS.primary,
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          yAxisID: 'y1',
          order: 1
        },
        {
          label: 'Annual',
          data: hcGrowthData.map(d => d.Count),
          backgroundColor: 'rgba(99, 102, 241, 0.15)',
          hoverBackgroundColor: 'rgba(99, 102, 241, 0.3)',
          borderRadius: 8,
          order: 2,
          barThickness: 30
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'top', align: 'end' }
      },
      scales: {
        y: { 
            beginAtZero: true, 
            grid: { color: 'rgba(255,255,255,0.05)' },
            ticks: { color: '#64748b' }
        },
        y1: { 
            beginAtZero: true, 
            position: 'right', 
            grid: { display: false },
            ticks: { color: '#64748b' }
        },
        x: { 
            grid: { display: false },
            ticks: { color: '#64748b' }
        }
      }
    }
  });
}

function renderDiversity(data) {
  destroyIfExists('diversityChart');
  const counts = {};
  data.forEach(e => { counts[e.Gender] = (counts[e.Gender] || 0) + 1; });

  const ctx = document.getElementById('diversityChart').getContext('2d');
  charts['diversityChart'] = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: Object.keys(counts),
      datasets: [{
        data: Object.values(counts),
        backgroundColor: [COLORS.primary, COLORS.accent, COLORS.success, COLORS.warning],
        borderWidth: 0,
        hoverOffset: 15,
        borderRadius: 10,
        spacing: 5
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '75%',
      plugins: {
        legend: { position: 'bottom', labels: { boxWidth: 12 } }
      }
    }
  });
}

function renderJobLevel(data) {
  destroyIfExists('jobLevelChart');
  const eduCounts = {};
  data.forEach(e => {
    const level = e.EducationLevel || 'Other';
    eduCounts[level] = (eduCounts[level] || 0) + 1;
  });

  const ctx = document.getElementById('jobLevelChart').getContext('2d');
  charts['jobLevelChart'] = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: Object.keys(eduCounts),
      datasets: [{
        data: Object.values(eduCounts),
        backgroundColor: COLORS.primary,
        borderRadius: 10,
        barThickness: 15,
        hoverBackgroundColor: COLORS.secondary
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { 
            grid: { color: 'rgba(255,255,255,0.05)' },
            ticks: { color: '#64748b' }
        },
        y: { 
            grid: { display: false },
            ticks: { color: '#64748b' }
        }
      }
    }
  });
}

function renderDeptHC(data) {
  destroyIfExists('deptHCChart');
  const deptCounts = {};
  data.forEach(e => { deptCounts[e.Department || 'Unknown'] = (deptCounts[e.Department || 'Unknown'] || 0) + 1; });

  const ctx = document.getElementById('deptHCChart').getContext('2d');
  charts['deptHCChart'] = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: Object.keys(deptCounts),
      datasets: [{
        data: Object.values(deptCounts),
        backgroundColor: [COLORS.primary, COLORS.success, COLORS.accent, COLORS.warning, COLORS.danger, COLORS.info],
        borderWidth: 0,
        borderRadius: 10,
        spacing: 5
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'right' }
      },
      cutout: '70%'
    }
  });
}

function renderPerfSat(data) {
  destroyIfExists('reportingChart');
  const ctx = document.getElementById('reportingChart').getContext('2d');
  
  // Sample data if too large for better scatter visibility
  const sampled = data.length > 500 ? data.filter((_, i) => i % 2 === 0) : data;
  const points = sampled.map(e => ({
    x: e.JobSatisfaction,
    y: e.ManagerRating
  }));

  charts['reportingChart'] = new Chart(ctx, {
    type: 'scatter',
    data: {
      datasets: [{
        label: 'Satisfaction vs Performance',
        data: points,
        backgroundColor: 'rgba(99, 102, 241, 0.4)',
        borderColor: COLORS.primary,
        borderWidth: 1,
        pointRadius: 4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { 
            title: { display: true, text: 'Job Sat (1-5)', color: '#64748b', font: { size: 10 } },
            min: 0, max: 6,
            grid: { color: 'rgba(255,255,255,0.05)' },
            ticks: { color: '#64748b' }
        },
        y: { 
            title: { display: true, text: 'Perf Rating (1-5)', color: '#64748b', font: { size: 10 } },
            min: 0, max: 6,
            grid: { color: 'rgba(255,255,255,0.05)' },
            ticks: { color: '#64748b' }
        }
      },
      plugins: {
          legend: { display: false }
      }
    }
  });
}

function renderStability(data) {
  destroyIfExists('stabilityChart');
  const ctx = document.getElementById('stabilityChart').getContext('2d');
  
  const bands = { '<1Y': 0, '1-3Y': 0, '3-5Y': 0, '5+Y': 0 };
  data.forEach(e => {
    const years = e.YearsAtCompany || 0;
    if (years < 1) bands['<1Y']++;
    else if (years < 3) bands['1-3Y']++;
    else if (years < 5) bands['3-5Y']++;
    else bands['5+Y']++;
  });

  const gradientArea = ctx.createLinearGradient(0, 0, 0, 300);
  gradientArea.addColorStop(0, 'rgba(139, 92, 246, 0.4)');
  gradientArea.addColorStop(1, 'rgba(139, 92, 246, 0)');

  charts['stabilityChart'] = new Chart(ctx, {
    type: 'line',
    data: {
      labels: Object.keys(bands),
      datasets: [{
        data: Object.values(bands),
        borderColor: COLORS.accent,
        borderWidth: 4,
        backgroundColor: gradientArea,
        fill: true,
        pointBackgroundColor: '#fff',
        pointBorderColor: COLORS.accent,
        pointBorderWidth: 3,
        pointRadius: 5,
        tension: 0.4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { 
            beginAtZero: true, 
            grid: { color: 'rgba(255,255,255,0.05)' },
            ticks: { color: '#64748b' }
        },
        x: { 
            grid: { display: false },
            ticks: { color: '#64748b' }
        }
      }
    }
  });
}

function renderEmpType(data) {
  destroyIfExists('empTypeChart');
  const ratingCounts = {};
  data.forEach(e => {
    const r = e.RatingLevel || 'Unknown';
    ratingCounts[r] = (ratingCounts[r] || 0) + 1;
  });

  const ctx = document.getElementById('empTypeChart').getContext('2d');
  charts['empTypeChart'] = new Chart(ctx, {
    type: 'pie',
    data: {
      labels: Object.keys(ratingCounts),
      datasets: [{
        data: Object.values(ratingCounts),
        backgroundColor: [COLORS.primary, COLORS.success, COLORS.accent, COLORS.warning, COLORS.danger],
        borderWidth: 0,
        borderRadius: 5,
        hoverOffset: 10
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { 
        legend: { position: 'bottom' } 
      }
    }
  });
}

function renderCharts(data) {
  renderHCGrowth();
  renderDiversity(data);
  renderJobLevel(data);
  renderDeptHC(data);
  renderPerfSat(data);
  renderStability(data);
  renderEmpType(data);
}

init();
