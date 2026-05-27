"""
KLAUS SOFTWARE - Python Admin Panel
Flask ile çalışan admin paneli - Şifre Korumalı
"""
from flask import Flask, render_template_string, request, jsonify, redirect, url_for, session
import json
import os
from datetime import datetime, timedelta
import base64
import secrets

app = Flask(__name__)
app.secret_key = 'klaus_secret_key_2025_ultra_secure_💀🐆'  # Session için secret key

# Admin şifresi
ADMIN_PASSWORD = "13061309Es13061309Ed25130613061309Es13061309Ed251306"

# Dosya yolları
USERS_FILE = "users.json"
KEYS_FILE = "web_keys.json"

# ═══════════════════════════════════════════════════════════════
# LOGIN SISTEMI
# ═══════════════════════════════════════════════════════════════

def login_required(f):
    """Login kontrolü için decorator"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>KLAUS Admin Login</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #000000 0%, #0a0015 50%, #1a0030 100%);
            color: #f8fafc;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            animation: backgroundPulse 10s ease-in-out infinite;
        }

        @keyframes backgroundPulse {
            0%, 100% { background: linear-gradient(135deg, #000000 0%, #0a0015 50%, #1a0030 100%); }
            50% { background: linear-gradient(135deg, #0a0015 0%, #1a0030 50%, #2a0050 100%); }
        }

        .login-container {
            background: linear-gradient(135deg, #0a0015 0%, #1a0030 100%);
            border: 3px solid #a855f7;
            border-radius: 20px;
            padding: 50px;
            box-shadow: 0 20px 60px rgba(168, 85, 247, 0.5);
            animation: cardPulse 4s ease-in-out infinite;
            max-width: 450px;
            width: 100%;
        }

        @keyframes cardPulse {
            0%, 100% { box-shadow: 0 20px 60px rgba(168, 85, 247, 0.5); }
            50% { box-shadow: 0 25px 80px rgba(168, 85, 247, 0.8); }
        }

        .login-header {
            text-align: center;
            margin-bottom: 40px;
        }

        .login-header h1 {
            font-size: 2.5em;
            background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }

        .login-header p {
            color: #8b5cf6;
            font-size: 1.1em;
        }

        .form-group {
            margin-bottom: 25px;
        }

        .form-group label {
            display: block;
            margin-bottom: 10px;
            color: #a855f7;
            font-weight: 600;
            font-size: 1.1em;
        }

        .form-group input {
            width: 100%;
            padding: 15px;
            background: #000000;
            border: 2px solid #4a0080;
            border-radius: 10px;
            color: #f8fafc;
            font-size: 1.1em;
            transition: all 0.3s;
        }

        .form-group input:focus {
            outline: none;
            border-color: #a855f7;
            box-shadow: 0 0 20px rgba(168, 85, 247, 0.5);
            background: #0a0015;
        }

        .btn-login {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
            border: none;
            border-radius: 10px;
            color: #fff;
            font-size: 1.2em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 5px 20px rgba(168, 85, 247, 0.5);
        }

        .btn-login:hover {
            transform: translateY(-3px) scale(1.02);
            box-shadow: 0 10px 30px rgba(168, 85, 247, 0.7);
        }

        .error-message {
            background: rgba(239, 68, 68, 0.2);
            border: 2px solid #ef4444;
            color: #ef4444;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
            animation: shake 0.5s;
        }

        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-10px); }
            75% { transform: translateX(10px); }
        }

        .emoji-float {
            font-size: 3em;
            animation: float 3s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }
    </style>
</head>
<body>
    <div class="login-container">
        <div class="login-header">
            <div class="emoji-float">💀 🐆</div>
            <h1>KLAUS ADMIN</h1>
            <p>Control Panel Login</p>
        </div>

        {% if error %}
        <div class="error-message">
            ✘ {{ error }}
        </div>
        {% endif %}

        <form method="POST" action="/login">
            <div class="form-group">
                <label>🔐 Admin Password</label>
                <input type="password" name="password" placeholder="Enter admin password" required autofocus>
            </div>
            <button type="submit" class="btn-login">🚀 LOGIN</button>
        </form>
    </div>
</body>
</html>
"""

# ═══════════════════════════════════════════════════════════════
# ROUTES - LOGIN
# ═══════════════════════════════════════════════════════════════

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login sayfası"""
    if request.method == 'POST':
        password = request.form.get('password')
        if password == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            return render_template_string(LOGIN_TEMPLATE, error="Hatalı şifre! Tekrar deneyin.")
    return render_template_string(LOGIN_TEMPLATE, error=None)

@app.route('/logout')
def logout():
    """Logout"""
    session.pop('logged_in', None)
    return redirect(url_for('login'))

# ═══════════════════════════════════════════════════════════════
# YARDIMCI FONKSİYONLAR
# ═══════════════════════════════════════════════════════════════

def load_users():
    """Kullanıcıları yükle"""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def load_keys():
    """Keyleri yükle"""
    if os.path.exists(KEYS_FILE):
        try:
            with open(KEYS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_keys(keys):
    """Keyleri kaydet"""
    with open(KEYS_FILE, 'w', encoding='utf-8') as f:
        json.dump(keys, f, indent=2, ensure_ascii=False)

def decode_password(encoded):
    """Base64 şifreyi decode et"""
    try:
        return base64.b64decode(encoded.encode()).decode()
    except:
        return "***"

def generate_key():
    """Rastgele key oluştur"""
    chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    key = 'KLAUS-'
    for i in range(20):
        if i > 0 and i % 5 == 0:
            key += '-'
        key += secrets.choice(chars)
    return key

def format_date(date_str):
    """Tarihi formatla"""
    if not date_str:
        return "Yok"
    try:
        # Timezone bilgisini temizle
        clean_date = date_str.replace('Z', '').replace('+00:00', '')
        date = datetime.fromisoformat(clean_date)
        return date.strftime('%d.%m.%Y %H:%M')
    except:
        return str(date_str)

# ═══════════════════════════════════════════════════════════════
# HTML TEMPLATE
# ═══════════════════════════════════════════════════════════════

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>KLAUS Admin Panel</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #000000 0%, #0a0015 50%, #1a0030 100%);
            color: #f8fafc;
            min-height: 100vh;
            animation: backgroundPulse 10s ease-in-out infinite;
        }

        @keyframes backgroundPulse {
            0%, 100% { background: linear-gradient(135deg, #000000 0%, #0a0015 50%, #1a0030 100%); }
            50% { background: linear-gradient(135deg, #0a0015 0%, #1a0030 50%, #2a0050 100%); }
        }

        .header {
            background: linear-gradient(135deg, #1a0030 0%, #2d0050 50%, #4a0080 100%);
            padding: 30px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(120, 20, 180, 0.5);
            animation: headerGlow 3s ease-in-out infinite;
            position: relative;
            overflow: hidden;
        }

        .header::before {
            content: '💀';
            position: absolute;
            left: 50px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 3em;
            animation: float 3s ease-in-out infinite;
        }

        .header::after {
            content: '🐆';
            position: absolute;
            right: 50px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 3em;
            animation: float 3s ease-in-out infinite 1.5s;
        }

        @keyframes headerGlow {
            0%, 100% { box-shadow: 0 10px 40px rgba(120, 20, 180, 0.5); }
            50% { box-shadow: 0 10px 60px rgba(150, 40, 220, 0.8); }
        }

        @keyframes float {
            0%, 100% { transform: translateY(-50%) translateX(0); }
            50% { transform: translateY(-50%) translateX(10px); }
        }

        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .container {
            max-width: 1400px;
            margin: 30px auto;
            padding: 0 20px;
            position: relative;
            z-index: 1;
        }

        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }

        .tab {
            padding: 15px 30px;
            background: linear-gradient(135deg, #0a0015 0%, #1a0030 100%);
            border: 2px solid #4a0080;
            color: #8b5cf6;
            cursor: pointer;
            font-size: 1.1em;
            transition: all 0.3s;
            border-radius: 10px;
            font-weight: 600;
            text-decoration: none;
            position: relative;
            overflow: hidden;
        }

        .tab::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(168, 85, 247, 0.3), transparent);
            transition: left 0.5s;
        }

        .tab:hover::before {
            left: 100%;
        }

        .tab:hover {
            background: linear-gradient(135deg, #1a0030 0%, #2a0050 100%);
            color: #f8fafc;
            border-color: #a855f7;
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(168, 85, 247, 0.4);
        }

        .tab.active {
            background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
            color: #fff;
            border-color: transparent;
            box-shadow: 0 5px 25px rgba(168, 85, 247, 0.6);
            animation: tabGlow 2s ease-in-out infinite;
        }

        @keyframes tabGlow {
            0%, 100% { box-shadow: 0 5px 25px rgba(168, 85, 247, 0.6); }
            50% { box-shadow: 0 8px 35px rgba(168, 85, 247, 0.9); }
        }

        .card {
            background: linear-gradient(135deg, #0a0015 0%, #1a0030 100%);
            border: 2px solid #4a0080;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 40px rgba(74, 0, 128, 0.4);
            animation: cardPulse 4s ease-in-out infinite;
            position: relative;
            overflow: hidden;
        }

        .card::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(168, 85, 247, 0.1) 0%, transparent 70%);
            animation: rotate 10s linear infinite;
        }

        @keyframes cardPulse {
            0%, 100% { box-shadow: 0 10px 40px rgba(74, 0, 128, 0.4); }
            50% { box-shadow: 0 15px 50px rgba(120, 20, 180, 0.6); }
        }

        @keyframes rotate {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .card h2 {
            color: #a855f7;
            margin-bottom: 20px;
            font-size: 1.8em;
            text-shadow: 0 0 20px rgba(168, 85, 247, 0.5);
            position: relative;
            z-index: 1;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: linear-gradient(135deg, #0a0015 0%, #1a0030 100%);
            border: 2px solid #4a0080;
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            transition: all 0.4s;
            position: relative;
            overflow: hidden;
            animation: statFloat 3s ease-in-out infinite;
        }

        .stat-card::before {
            content: '💀';
            position: absolute;
            top: 10px;
            right: 10px;
            font-size: 2em;
            opacity: 0.2;
            animation: float 2s ease-in-out infinite;
        }

        .stat-card:nth-child(2)::before {
            content: '🐆';
        }

        .stat-card:nth-child(3)::before {
            content: '⚡';
        }

        @keyframes statFloat {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-5px); }
        }

        .stat-card:hover {
            transform: translateY(-10px) scale(1.05);
            border-color: #a855f7;
            box-shadow: 0 15px 40px rgba(168, 85, 247, 0.5);
            background: linear-gradient(135deg, #1a0030 0%, #2a0050 100%);
        }

        .stat-card h3 {
            color: #8b5cf6;
            font-size: 0.9em;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        .stat-card .stat-value {
            font-size: 2.5em;
            font-weight: 700;
            background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: valueGlow 2s ease-in-out infinite;
        }

        @keyframes valueGlow {
            0%, 100% { filter: drop-shadow(0 0 5px rgba(168, 85, 247, 0.5)); }
            50% { filter: drop-shadow(0 0 15px rgba(168, 85, 247, 0.8)); }
        }

        .form-group {
            margin-bottom: 20px;
            position: relative;
            z-index: 1;
        }

        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #a855f7;
            font-weight: 600;
            text-shadow: 0 0 10px rgba(168, 85, 247, 0.3);
        }

        .form-group input,
        .form-group select {
            width: 100%;
            padding: 12px;
            background: #000000;
            border: 2px solid #4a0080;
            border-radius: 8px;
            color: #f8fafc;
            font-size: 1em;
            transition: all 0.3s;
        }

        .form-group input:focus,
        .form-group select:focus {
            outline: none;
            border-color: #a855f7;
            box-shadow: 0 0 20px rgba(168, 85, 247, 0.5);
            background: #0a0015;
        }

        .btn {
            padding: 12px 30px;
            background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
            border: 2px solid #a855f7;
            border-radius: 8px;
            color: #fff;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 5px 20px rgba(168, 85, 247, 0.5);
            position: relative;
            overflow: hidden;
            z-index: 1;
        }

        .btn::before {
            content: '💀';
            position: absolute;
            left: 10px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 1.2em;
            animation: float 2s ease-in-out infinite;
        }

        .btn:hover {
            transform: translateY(-3px) scale(1.05);
            box-shadow: 0 10px 30px rgba(168, 85, 247, 0.7);
            border-color: #ec4899;
        }

        .btn-danger {
            background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%);
            border-color: #dc2626;
            padding: 8px 15px;
            font-size: 0.9em;
        }

        .btn-danger::before {
            content: '🗑️';
        }

        .btn-danger:hover {
            box-shadow: 0 10px 30px rgba(220, 38, 38, 0.7);
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            position: relative;
            z-index: 1;
        }

        table th,
        table td {
            padding: 15px;
            text-align: left;
            border-bottom: 2px solid #4a0080;
        }

        table th {
            background: linear-gradient(135deg, #0a0015 0%, #1a0030 100%);
            color: #a855f7;
            font-weight: 600;
            position: sticky;
            top: 0;
            text-transform: uppercase;
            letter-spacing: 1px;
            text-shadow: 0 0 10px rgba(168, 85, 247, 0.5);
        }

        table tr {
            transition: all 0.3s;
        }

        table tr:hover {
            background: linear-gradient(135deg, #1a0030 0%, #2a0050 100%);
            transform: scale(1.01);
            box-shadow: 0 5px 20px rgba(168, 85, 247, 0.3);
        }

        .status-active {
            color: #10b981;
            font-weight: 600;
            text-shadow: 0 0 10px rgba(16, 185, 129, 0.5);
        }

        .status-expired {
            color: #ef4444;
            font-weight: 600;
            text-shadow: 0 0 10px rgba(239, 68, 68, 0.5);
        }

        .alert {
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            animation: slideIn 0.5s ease-out, alertPulse 2s ease-in-out infinite;
            position: relative;
            z-index: 1;
        }

        @keyframes slideIn {
            from { transform: translateX(-100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }

        @keyframes alertPulse {
            0%, 100% { box-shadow: 0 0 10px rgba(168, 85, 247, 0.3); }
            50% { box-shadow: 0 0 20px rgba(168, 85, 247, 0.6); }
        }

        .alert-success {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.1) 100%);
            border: 2px solid #10b981;
            color: #10b981;
        }

        .alert-info {
            background: linear-gradient(135deg, rgba(168, 85, 247, 0.2) 0%, rgba(139, 92, 246, 0.1) 100%);
            border: 2px solid #a855f7;
            color: #a855f7;
        }

        code {
            background: #000000;
            padding: 4px 8px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            color: #10b981;
            border: 1px solid #4a0080;
            text-shadow: 0 0 5px rgba(16, 185, 129, 0.5);
        }

        .key-display {
            background: linear-gradient(135deg, #0a0015 0%, #1a0030 100%);
            border: 3px solid #a855f7;
            border-radius: 12px;
            padding: 30px;
            margin: 20px 0;
            text-align: center;
            box-shadow: 0 10px 40px rgba(168, 85, 247, 0.5);
            animation: keyGlow 2s ease-in-out infinite;
            position: relative;
        }

        .key-display::before {
            content: '💀';
            position: absolute;
            left: 20px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 3em;
            animation: float 3s ease-in-out infinite;
        }

        .key-display::after {
            content: '🐆';
            position: absolute;
            right: 20px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 3em;
            animation: float 3s ease-in-out infinite 1.5s;
        }

        @keyframes keyGlow {
            0%, 100% { box-shadow: 0 10px 40px rgba(168, 85, 247, 0.5); }
            50% { box-shadow: 0 15px 60px rgba(168, 85, 247, 0.8); }
        }

        .key-text {
            font-size: 1.5em;
            color: #10b981;
            font-family: 'Courier New', monospace;
            word-break: break-all;
            margin: 10px 0;
            text-shadow: 0 0 10px rgba(16, 185, 129, 0.7);
            animation: textPulse 1.5s ease-in-out infinite;
        }

        @keyframes textPulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>💀 KLAUS CONTROL PANEL 🐆</h1>
        <p>⚡ Python Admin Panel - Key Yönetimi & Kullanıcı Takibi ⚡</p>
    </div>

    <div class="container">
        <div class="tabs">
            <a href="/" class="tab {{ 'active' if page == 'dashboard' else '' }}">💀 Dashboard</a>
            <a href="/keys" class="tab {{ 'active' if page == 'keys' else '' }}">🐆 Key Yönetimi</a>
            <a href="/users" class="tab {{ 'active' if page == 'users' else '' }}">⚡ Klaus Kullanıcıları</a>
            <a href="/logout" class="tab" style="margin-left: auto; background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%);">🚪 Logout</a>
        </div>

        {% block content %}{% endblock %}
    </div>
</body>
</html>
"""

DASHBOARD_TEMPLATE = HTML_TEMPLATE.replace('{% block content %}', """
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Toplam License Key</h3>
                <div class="stat-value">{{ total_keys }}</div>
            </div>
            <div class="stat-card">
                <h3>Aktif License Key</h3>
                <div class="stat-value">{{ active_keys }}</div>
            </div>
            <div class="stat-card">
                <h3>Klaus Kullanıcıları</h3>
                <div class="stat-value">{{ total_users }}</div>
            </div>
        </div>

        <div class="card">
            <h2>💀 Sistem Bilgileri 💀</h2>
            <div class="alert alert-info">
                <strong>🐆 Bilgi:</strong> Admin panel Python Flask ile çalışıyor. Keyler ve kullanıcılar otomatik senkronize ediliyor.
            </div>
        </div>
""").replace('{% endblock %}', '')

KEYS_TEMPLATE = HTML_TEMPLATE.replace('{% block content %}', """
        <div class="card">
            <h2>💀 Yeni Key Oluştur 🐆</h2>
            
            <form method="POST" action="/keys/create">
                <div class="form-group">
                    <label>Key Süresi</label>
                    <select name="duration" required>
                        <option value="1">1 Gün</option>
                        <option value="7">7 Gün</option>
                        <option value="30" selected>30 Gün</option>
                        <option value="90">90 Gün</option>
                        <option value="180">180 Gün</option>
                        <option value="365">1 Yıl</option>
                        <option value="lifetime">Ömür Boyu</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Not (Opsiyonel)</label>
                    <input type="text" name="note" placeholder="Bu key için bir not ekleyin">
                </div>
                <button type="submit" class="btn">Key Oluştur</button>
            </form>

            {% if new_key %}
            <div class="key-display">
                <h3>💀 Key Başarıyla Oluşturuldu! 🐆</h3>
                <div class="key-text">{{ new_key }}</div>
            </div>
            {% endif %}
        </div>

        <div class="card">
            <h2>⚡ Tüm Keyler ⚡</h2>
            <div class="alert alert-info">
                <strong>⚠️ Önemli:</strong> Bir key'i sildiğinizde, o key'i kullanan kullanıcılar da otomatik olarak devre dışı kalır ve Klaus Software'e giriş yapamaz hale gelir.
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Key</th>
                        <th>Kime Ait</th>
                        <th>Süre</th>
                        <th>Oluşturma</th>
                        <th>Son Kullanma</th>
                        <th>Durum</th>
                        <th>İşlem</th>
                    </tr>
                </thead>
                <tbody>
                    {% for key_data in keys %}
                    <tr>
                        <td><code>{{ key_data.key }}</code></td>
                        <td>
                            {% if key_data.used_by %}
                                <strong style="color: #10b981;">👤 {{ key_data.used_by }}</strong>
                            {% else %}
                                <span style="color: #64748b;">Kimse kullanmıyor</span>
                            {% endif %}
                        </td>
                        <td>{{ key_data.duration }}</td>
                        <td>{{ format_date(key_data.createdAt) }}</td>
                        <td>{{ format_date(key_data.expiryDate) }}</td>
                        <td class="{{ 'status-expired' if key_data.is_expired else ('status-active' if key_data.used else '') }}">
                            {{ '❌ Süresi Dolmuş' if key_data.is_expired else ('✅ Kullanıldı' if key_data.used else '⏳ Bekliyor') }}
                        </td>
                        <td>
                            <form method="POST" action="/keys/delete" style="display: inline;">
                                <input type="hidden" name="key" value="{{ key_data.key }}">
                                <button type="submit" class="btn btn-danger" onclick="return confirm('Bu key\\'i silmek istediğinize emin misiniz?{% if key_data.used_by %} {{ key_data.used_by }} kullanıcısı etkilenecek!{% endif %}')">🗑️ Sil</button>
                            </form>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
""").replace('{% endblock %}', '')

USERS_TEMPLATE = HTML_TEMPLATE.replace('{% block content %}', """
        <div class="card">
            <h2>🐆 Klaus Software Kullanıcıları 💀</h2>
            <p style="color: #64748b; margin-bottom: 20px;">
                Klaus Software'e kayıt olan kullanıcılar. Bunlar hesap botunu kullanarak Valorant hesabı oluşturan kişilerdir.
            </p>
            <table>
                <thead>
                    <tr>
                        <th>Kullanıcı Adı</th>
                        <th>Şifre</th>
                        <th>Email</th>
                        <th>License Key</th>
                        <th>Key Bitiş</th>
                        <th>HWID (Cihaz)</th>
                        <th>Kayıt Tarihi</th>
                        <th>Son Giriş</th>
                        <th>Valorant Hesabı</th>
                        <th>Durum</th>
                    </tr>
                </thead>
                <tbody>
                    {% for username, user in users.items() %}
                    <tr>
                        <td><strong>{{ username }}</strong></td>
                        <td><code style="background: #1e1e2e; padding: 4px 8px; border-radius: 4px;">{{ decode_password(user.password_plain) }}</code></td>
                        <td>{{ user.email }}</td>
                        <td><code>{{ user.key }}</code></td>
                        <td>{{ format_date(user.key_expiry) }}</td>
                        <td><code style="font-size: 0.8em;">{{ user.hwid[:16] if user.hwid else 'Yok' }}...</code></td>
                        <td>{{ format_date(user.created_at) }}</td>
                        <td>{{ format_date(user.last_login) if user.last_login else 'Hiç giriş yapmadı' }}</td>
                        <td><strong>{{ user.accounts|length }}</strong> hesap</td>
                        <td class="{{ 'status-expired' if user.is_expired else 'status-active' }}">
                            {{ '❌ Süresi Dolmuş' if user.is_expired else '✅ Aktif' }}
                        </td>
                    </tr>
                    {% endfor %}
                    {% if not users %}
                    <tr>
                        <td colspan="9" style="text-align: center; padding: 40px; color: #64748b;">
                            <div style="font-size: 3em; margin-bottom: 10px;">👥</div>
                            <div style="font-size: 1.2em;">Henüz kayıtlı Klaus kullanıcısı yok</div>
                            <div style="margin-top: 10px;">Kullanıcılar Klaus Software'e kayıt olduğunda burada görünecek</div>
                        </td>
                    </tr>
                    {% endif %}
                </tbody>
            </table>
        </div>
""").replace('{% endblock %}', '')

# ═══════════════════════════════════════════════════════════════
# ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/')
@login_required
def dashboard():
    """Dashboard sayfası"""
    users = load_users()
    keys = load_keys()
    
    now = datetime.now()
    active_keys = 0
    for k in keys:
        try:
            expiry_str = k['expiryDate'].replace('Z', '').replace('+00:00', '')
            expiry = datetime.fromisoformat(expiry_str)
            if expiry > now and not k.get('used', False):
                active_keys += 1
        except:
            pass
    
    return render_template_string(DASHBOARD_TEMPLATE, 
                                 page='dashboard',
                                 total_keys=len(keys),
                                 active_keys=active_keys,
                                 total_users=len(users))

@app.route('/keys', methods=['GET'])
@login_required
def keys_page():
    """Key yönetimi sayfası"""
    keys = load_keys()
    
    # Key durumlarını hesapla
    now = datetime.now()
    for key_data in keys:
        try:
            expiry_str = key_data['expiryDate'].replace('Z', '').replace('+00:00', '')
            expiry = datetime.fromisoformat(expiry_str)
            key_data['is_expired'] = now > expiry
        except:
            key_data['is_expired'] = False
    
    new_key = request.args.get('new_key')
    
    return render_template_string(KEYS_TEMPLATE,
                                 page='keys',
                                 keys=keys,
                                 new_key=new_key,
                                 format_date=format_date)

@app.route('/keys/create', methods=['POST'])
@login_required
def create_key():
    """Yeni key oluştur"""
    duration = request.form.get('duration')
    note = request.form.get('note', '')
    
    key = generate_key()
    now = datetime.now()
    
    if duration == 'lifetime':
        expiry_date = datetime(2099, 12, 31, 23, 59, 59)
        duration_text = 'Ömür Boyu'
    else:
        expiry_date = now + timedelta(days=int(duration))
        duration_text = f"{duration} Gün"
    
    key_data = {
        'key': key,
        'note': note,
        'duration': duration_text,
        'createdAt': now.isoformat(),
        'expiryDate': expiry_date.isoformat(),
        'used': False,
        'used_by': None,
        'used_at': None
    }
    
    keys = load_keys()
    keys.append(key_data)
    save_keys(keys)
    
    return redirect(url_for('keys_page', new_key=key))

@app.route('/keys/delete', methods=['POST'])
@login_required
def delete_key():
    """Key sil - Key'i kullanan kullanıcıları da devre dışı bırak"""
    key_to_delete = request.form.get('key')
    
    # Key'i sil
    keys = load_keys()
    keys = [k for k in keys if k['key'] != key_to_delete]
    save_keys(keys)
    
    # Bu key'i kullanan kullanıcıları bul ve key'lerini geçersiz yap
    users = load_users()
    updated = False
    for username, user in users.items():
        if user.get('key') == key_to_delete:
            # Key'i geçersiz yap - süresi dolmuş olarak işaretle
            user['key_expiry'] = '2000-01-01T00:00:00'
            updated = True
    
    # Kullanıcıları kaydet
    if updated:
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
    
    return redirect(url_for('keys_page'))

@app.route('/users')
@login_required
def users_page():
    """Kullanıcılar sayfası"""
    users = load_users()
    
    # Kullanıcı durumlarını hesapla
    now = datetime.now()
    for username, user in users.items():
        try:
            expiry_str = user['key_expiry'].replace('Z', '').replace('+00:00', '')
            expiry = datetime.fromisoformat(expiry_str)
            user['is_expired'] = now > expiry
        except:
            user['is_expired'] = False
    
    return render_template_string(USERS_TEMPLATE,
                                 page='users',
                                 users=users,
                                 decode_password=decode_password,
                                 format_date=format_date)

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    import socket
    
    # Bilgisayarın IP adresini bul
    def get_local_ip():
        try:
            # Geçici bir socket oluştur
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            # Google DNS'e bağlan (gerçekten bağlanmaz, sadece IP'yi öğrenmek için)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    local_ip = get_local_ip()
    
    print("═══════════════════════════════════════════════════")
    print("    KLAUS ADMIN PANEL - SECURE LOGIN")
    print("═══════════════════════════════════════════════════")
    print()
    print("✅ Admin panel başlatılıyor...")
    print()
    print("🔐 Admin Şifresi: 13061309Es13061309Ed251306")
    print()
    print("🌐 YEREL ERİŞİM (Bu Bilgisayar):")
    print(f"   http://localhost:5000")
    print()
    print("🌐 AĞ ERİŞİMİ (Diğer Cihazlar):")
    print(f"   http://{local_ip}:5000")
    print()
    print("📱 Telefon/Tablet'ten erişmek için:")
    print(f"   1. Aynı WiFi ağına bağlan")
    print(f"   2. Tarayıcıda aç: http://{local_ip}:5000")
    print(f"   3. Şifre gir: 13061309Es13061309Ed251306")
    print()
    print("📊 Sayfalar:")
    print(f"   Dashboard:     http://{local_ip}:5000/")
    print(f"   Key Yönetimi:  http://{local_ip}:5000/keys")
    print(f"   Kullanıcılar:  http://{local_ip}:5000/users")
    print()
    print("⚠️  Kapatmak için: Ctrl+C")
    print("═══════════════════════════════════════════════════")
    print()
    
    # 0.0.0.0 ile tüm network interface'lerden erişilebilir
    # Render.com için port environment variable'dan alınır
    if __name__ == '__main__':
        port = int(os.environ.get('PORT', 5000))
        app.run(debug=False, host='0.0.0.0', port=port, threaded=True)
