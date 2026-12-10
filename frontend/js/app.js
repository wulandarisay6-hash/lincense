const API_BASE = '/api';
let isLoginMode = true;

const authTitle = document.getElementById('auth-title');
const authSubmit = document.getElementById('auth-submit');
const toggleLink = document.getElementById('toggle-auth-link');
const usernameGroup = document.getElementById('username-group');
const authForm = document.getElementById('auth-form');

toggleLink.addEventListener('click', (e) => {
    e.preventDefault();
    isLoginMode = !isLoginMode;
    
    if (isLoginMode) {
        authTitle.innerText = 'Login to Dashboard';
        authSubmit.innerText = 'Login';
        usernameGroup.style.display = 'none';
        toggleLink.innerText = 'Register';
        document.querySelector('.toggle-auth').innerHTML = 'Belum punya akun? <a href="#" id="toggle-auth-link">Register</a>';
    } else {
        authTitle.innerText = 'Create Account';
        authSubmit.innerText = 'Register';
        usernameGroup.style.display = 'block';
        document.querySelector('.toggle-auth').innerHTML = 'Sudah punya akun? <a href="#" id="toggle-auth-link">Login</a>';
    }
    attachToggleEvent();
});

function attachToggleEvent() {
    document.getElementById('toggle-auth-link').addEventListener('click', (e) => {
        e.preventDefault();
        isLoginMode = !isLoginMode;
        if (isLoginMode) {
            authTitle.innerText = 'Login to Dashboard';
            authSubmit.innerText = 'Login';
            usernameGroup.style.display = 'none';
            document.querySelector('.toggle-auth').innerHTML = 'Belum punya akun? <a href="#" id="toggle-auth-link">Register</a>';
        } else {
            authTitle.innerText = 'Create Account';
            authSubmit.innerText = 'Register';
            usernameGroup.style.display = 'block';
            document.querySelector('.toggle-auth').innerHTML = 'Sudah punya akun? <a href="#" id="toggle-auth-link">Login</a>';
        }
        attachToggleEvent();
    });
}

authForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const username = document.getElementById('username').value;

    const endpoint = isLoginMode ? '/auth/login' : '/auth/register';
    const payload = isLoginMode ? { email, password } : { email, password, username };

    try {
        const res = await fetch(`${API_BASE}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (!res.ok) {
            alert(`Error: ${data.detail || 'Terjadi kesalahan'}`);
            return;
        }

        if (isLoginMode) {
            // Simpan token
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('refresh_token', data.refresh_token);
            alert('Login Berhasil! Mengarahkan ke Dashboard...');
            window.location.href = '/dashboard'; // Akan dibuat di PART berikutnya
        } else {
            alert('Registrasi Berhasil! Silakan Login.');
            toggleLink.click(); // Pindah ke mode login
        }
    } catch (err) {
        console.error(err);
        alert('Gagal terhubung ke server backend.');
    }
});
