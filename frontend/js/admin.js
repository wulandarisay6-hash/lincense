const API_BASE = '/api';
const token = localStorage.getItem('access_token');

if (!token) window.location.href = '/';

async function generateLicense() {
    const plan = document.getElementById('plan').value;
    const deviceLimit = parseInt(document.getElementById('device-limit').value);
    let expiresDays = document.getElementById('expires-days').value;
    
    // Jika LIFETIME, expires_days harus null
    if (plan === 'LIFETIME') expiresDays = null;
    else expiresDays = parseInt(expiresDays) || 30;

    const btn = document.getElementById('gen-btn');
    btn.innerText = 'Generating...'; btn.disabled = true;

    try {
        const res = await fetch(`${API_BASE}/licenses`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
            body: JSON.stringify({
                plan: plan,
                device_limit: deviceLimit,
                expires_days: expiresDays
            })
        });
        const data = await res.json();
        
        if (res.ok) {
            document.getElementById('gen-result').innerText = `Key: ${data.key}`;
            fetchAllLicenses(); // Refresh tabel
        } else {
            alert('Gagal: ' + (data.detail || 'Akses Ditolak. Anda bukan Admin?'));
        }
    } catch (err) {
        alert('Kesalahan jaringan.');
    } finally {
        btn.innerText = 'Generate'; btn.disabled = false;
    }
}

async function fetchAllLicenses() {
    try {
        const res = await fetch(`${API_BASE}/licenses/admin/all`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (res.status === 403) {
            document.getElementById('license-table').innerHTML = '<tr><td colspan="5" style="color: #ff3366;">Akses Ditolak: Anda bukan Admin.</td></tr>';
            return;
        }

        const licenses = await res.json();
        const tbody = document.getElementById('license-table');
        tbody.innerHTML = '';

        licenses.forEach(lic => {
            const user = lic.user_id ? `ID: ${lic.user_id}` : 'Belum dipakai';
            tbody.innerHTML += `
                <tr>
                    <td><span style="color: var(--neon-purple); font-weight: bold;">${lic.plan}</span></td>
                    <td class="key-text">${lic.key}</td>
                    <td>${user}</td>
                    <td>${lic.device_limit} HP</td>
                    <td>${lic.activated_at ? '<span style="color:#00ff88;">Aktif</span>' : '<span style="color:#aaa;">Pending</span>'}</td>
                </tr>
            `;
        });
    } catch (err) { console.error(err); }
}

fetchAllLicenses();
