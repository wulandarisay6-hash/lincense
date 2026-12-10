const API_BASE = '/api';
const token = localStorage.getItem('access_token');

if (!token) window.location.href = '/';

// === NAVIGATION ===
function switchTab(tabId) {
    document.getElementById('tab-devices').style.display = tabId === 'devices' ? 'block' : 'none';
    document.getElementById('tab-license').style.display = tabId === 'license' ? 'block' : 'none';
    
    document.getElementById('nav-devices').classList.toggle('active', tabId === 'devices');
    document.getElementById('nav-license').classList.toggle('active', tabId === 'license');

    if (tabId === 'license') fetchLicenses();
}

// === DEVICES ===
async function fetchDevices() {
    try {
        const res = await fetch(`${API_BASE}/devices`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.status === 401) return logout();
        
        const devices = await res.json();
        const tbody = document.getElementById('device-list');
        tbody.innerHTML = devices.length === 0 ? '<tr><td colspan="4" style="text-align: center;">Belum ada perangkat.</td></tr>' : '';

        devices.forEach(dev => {
            const statusClass = dev.is_online ? 'online' : 'offline';
            const statusText = dev.is_online ? 'Online' : 'Offline';
            const lastSeen = dev.last_seen ? new Date(dev.last_seen).toLocaleString('id-ID') : '-';
            
            tbody.innerHTML += `
                <tr>
                    <td style="font-weight: bold; color: white;">${dev.name}</td>
                    <td>${dev.model || 'Unknown'}</td>
                    <td><span class="badge ${statusClass}">${statusText}</span></td>
                    <td style="color: #aaa;">${lastSeen}</td>
                </tr>
            `;
        });
    } catch (err) { console.error(err); }
}

async function generatePairingCode() {
    const btn = document.getElementById('pair-btn');
    btn.innerText = 'Generating...'; btn.disabled = true;
    try {
        const res = await fetch(`${API_BASE}/devices/pairing-code`, {
            method: 'POST', headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await res.json();
        if (res.ok) {
            document.getElementById('pairing-box').style.display = 'block';
            document.getElementById('pairing-code').innerText = data.code;
        } else alert('Gagal: ' + data.detail);
    } catch (err) { alert('Kesalahan jaringan.'); }
    finally { btn.innerText = '+ Pair New Device'; btn.disabled = false; }
}

// === LICENSES ===
async function fetchLicenses() {
    try {
        const res = await fetch(`${API_BASE}/licenses/me`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const licenses = await res.json();
        const tbody = document.getElementById('license-list');
        tbody.innerHTML = licenses.length === 0 ? '<tr><td colspan="4" style="text-align: center;">Belum ada lisensi aktif.</td></tr>' : '';

        licenses.forEach(lic => {
            const exp = lic.expires_at ? new Date(lic.expires_at).toLocaleDateString('id-ID') : 'Lifetime';
            tbody.innerHTML += `
                <tr>
                    <td><span class="badge premium">${lic.plan}</span></td>
                    <td style="font-family: monospace; color: var(--neon-blue);">${lic.key}</td>
                    <td style="color: #00ff88;">Aktif</td>
                    <td>${exp}</td>
                </tr>
            `;
        });
    } catch (err) { console.error(err); }
}

async function activateLicense() {
    const key = document.getElementById('license-key').value.trim();
    const btn = document.getElementById('activate-btn');
    if (!key) return alert('Masukkan License Key!');

    btn.innerText = 'Memproses...'; btn.disabled = true;
    try {
        const res = await fetch(`${API_BASE}/licenses/activate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
            body: JSON.stringify({ key: key })
        });
        const data = await res.json();
        
        if (res.ok) {
            alert('Lisensi Berhasil Diaktifkan!');
            document.getElementById('license-key').value = '';
            fetchLicenses();
        } else {
            alert('Gagal: ' + data.detail);
        }
    } catch (err) { alert('Kesalahan jaringan.'); }
    finally { btn.innerText = 'Aktivasi'; btn.disabled = false; }
}

function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    window.location.href = '/';
}

// Init
fetchDevices();
setInterval(fetchDevices, 10000);
