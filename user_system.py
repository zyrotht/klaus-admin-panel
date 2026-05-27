"""
KLAUS SOFTWARE - Kullanıcı Yönetim Sistemi
Kullanıcı kaydı, girişi ve key yönetimi
HWID (Hardware ID) kilitleme sistemi ile
"""
import json
import hashlib
import os
import base64
import platform
import subprocess
from datetime import datetime, timedelta

class UserSystem:
    def __init__(self):
        self.users_file = "users.json"
        self.users = self.load_users()
    
    def get_hwid(self):
        """Cihazın benzersiz HWID'sini al"""
        try:
            # Windows için
            if platform.system() == "Windows":
                # CPU ID + Motherboard Serial + MAC Address
                cpu_id = subprocess.check_output("wmic cpu get processorid", shell=True).decode().split('\n')[1].strip()
                mb_serial = subprocess.check_output("wmic baseboard get serialnumber", shell=True).decode().split('\n')[1].strip()
                mac = subprocess.check_output("getmac", shell=True).decode().split('\n')[0].split()[0]
                
                # Hepsini birleştir ve hashle
                hwid_string = f"{cpu_id}-{mb_serial}-{mac}"
                hwid = hashlib.sha256(hwid_string.encode()).hexdigest()
                return hwid
            else:
                # Linux/Mac için basit UUID
                import uuid
                return str(uuid.getnode())
        except Exception as e:
            print(f"[HWID] Error getting HWID: {e}")
            # Fallback: Bilgisayar adı + kullanıcı adı
            import socket
            import getpass
            fallback = f"{socket.gethostname()}-{getpass.getuser()}"
            return hashlib.sha256(fallback.encode()).hexdigest()
    
    def load_users(self):
        """Kullanıcıları yükle"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_users(self):
        """Kullanıcıları kaydet"""
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, indent=2, ensure_ascii=False)
    
    def hash_password(self, password):
        """Şifreyi hashle (giriş kontrolü için)"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def encode_password(self, password):
        """Şifreyi encode et (admin panel için)"""
        return base64.b64encode(password.encode()).decode()
    
    def decode_password(self, encoded):
        """Şifreyi decode et"""
        try:
            return base64.b64decode(encoded.encode()).decode()
        except:
            return "***"
    
    def register(self, username, password, email, key):
        """Yeni kullanıcı kaydı"""
        # Kullanıcı adı kontrolü
        if username in self.users:
            return False, "Bu kullanıcı adı zaten kullanılıyor!"
        
        # Key kontrolü
        if not self.verify_key(key):
            return False, "Geçersiz veya süresi dolmuş key!"
        
        # Key'in başka cihazda kullanılıp kullanılmadığını kontrol et
        key_hwid = self.get_key_hwid(key)
        current_hwid = self.get_hwid()
        
        if key_hwid and key_hwid != current_hwid:
            return False, "Bu key başka bir cihazda kullanılıyor! Her key sadece 1 cihazda kullanılabilir."
        
        # Key'i kullan
        key_data = self.get_key_data(key)
        if not key_data:
            return False, "Key bulunamadı!"
        
        # Kullanıcı oluştur
        expiry_date = key_data['expiryDate']
        self.users[username] = {
            'password': self.hash_password(password),  # Hash (giriş için)
            'password_plain': self.encode_password(password),  # Encoded (admin panel için)
            'email': email,
            'key': key,
            'key_expiry': expiry_date,
            'hwid': current_hwid,  # HWID kaydet
            'created_at': datetime.now().isoformat(),
            'last_login': None,
            'accounts': []  # Oluşturulan valorant hesapları
        }
        
        # Key'i kullanıldı olarak işaretle ve HWID'yi kaydet
        self.mark_key_used(key, username, current_hwid)
        
        self.save_users()
        return True, "Kayıt başarılı!"
    
    def login(self, username, password):
        """Kullanıcı girişi"""
        print(f"[USER_SYSTEM] Login attempt for username: {username}")
        
        if username not in self.users:
            print(f"[USER_SYSTEM] User not found: {username}")
            print(f"[USER_SYSTEM] Available users: {list(self.users.keys())}")
            return False, "Kullanıcı bulunamadı!"
        
        user = self.users[username]
        print(f"[USER_SYSTEM] User found: {username}")
        
        # HWID kontrolü
        current_hwid = self.get_hwid()
        stored_hwid = user.get('hwid')
        
        # Eğer HWID yoksa (eski kullanıcı), şimdi ekle
        if not stored_hwid:
            print(f"[USER_SYSTEM] No HWID found, adding current HWID (migration)")
            user['hwid'] = current_hwid
            stored_hwid = current_hwid
        
        if stored_hwid and stored_hwid != current_hwid:
            print(f"[USER_SYSTEM] HWID mismatch!")
            print(f"[USER_SYSTEM] Current HWID: {current_hwid[:20]}...")
            print(f"[USER_SYSTEM] Stored HWID: {stored_hwid[:20]}...")
            return False, "Bu hesap başka bir cihazda kayıtlı! Her hesap sadece 1 cihazda kullanılabilir."
        
        # Şifre kontrolü
        hashed_input = self.hash_password(password)
        print(f"[USER_SYSTEM] Input password hash: {hashed_input[:20]}...")
        print(f"[USER_SYSTEM] Stored password hash: {user['password'][:20]}...")
        
        if user['password'] != hashed_input:
            print(f"[USER_SYSTEM] Password mismatch!")
            return False, "Hatalı şifre!"
        
        print(f"[USER_SYSTEM] Password correct!")
        
        # Key süresi kontrolü
        expiry = datetime.fromisoformat(user['key_expiry'])
        print(f"[USER_SYSTEM] Key expiry: {expiry}")
        print(f"[USER_SYSTEM] Current time: {datetime.now()}")
        
        if datetime.now() > expiry:
            print(f"[USER_SYSTEM] Key expired!")
            return False, "Key süreniz dolmuş! Yeni key girmeniz gerekiyor."
        
        print(f"[USER_SYSTEM] Key valid!")
        
        # Son giriş zamanını güncelle
        user['last_login'] = datetime.now().isoformat()
        self.save_users()
        
        print(f"[USER_SYSTEM] Login successful!")
        return True, "Giriş başarılı!"
    
    def renew_key(self, username, new_key):
        """Kullanıcının key'ini yenile"""
        if username not in self.users:
            return False, "Kullanıcı bulunamadı!"
        
        # Key kontrolü
        if not self.verify_key(new_key):
            return False, "Geçersiz veya süresi dolmuş key!"
        
        # Key'in başka cihazda kullanılıp kullanılmadığını kontrol et
        key_hwid = self.get_key_hwid(new_key)
        current_hwid = self.get_hwid()
        
        if key_hwid and key_hwid != current_hwid:
            return False, "Bu key başka bir cihazda kullanılıyor! Her key sadece 1 cihazda kullanılabilir."
        
        key_data = self.get_key_data(new_key)
        if not key_data:
            return False, "Key bulunamadı!"
        
        # Key'i güncelle
        self.users[username]['key'] = new_key
        self.users[username]['key_expiry'] = key_data['expiryDate']
        
        # Key'i kullanıldı olarak işaretle ve HWID'yi kaydet
        self.mark_key_used(new_key, username, current_hwid)
        
        self.save_users()
        return True, "Key başarıyla yenilendi!"
    
    def is_key_expired(self, username):
        """Kullanıcının key'i dolmuş mu?"""
        if username not in self.users:
            return True
        
        expiry = datetime.fromisoformat(self.users[username]['key_expiry'])
        return datetime.now() > expiry
    
    def get_user_data(self, username):
        """Kullanıcı bilgilerini getir"""
        return self.users.get(username)
    
    def add_account(self, username, account_data):
        """Kullanıcıya hesap ekle"""
        if username in self.users:
            self.users[username]['accounts'].append(account_data)
            self.save_users()
    
    def get_user_accounts(self, username):
        """Kullanıcının hesaplarını getir"""
        if username in self.users:
            return self.users[username]['accounts']
        return []
    
    def verify_key(self, key):
        """Key'i doğrula (web panelinden veya hardcoded)"""
        print(f"[USER_SYSTEM] Verifying key: {key}")
        
        # Hardcoded key kontrolü
        hardcoded_key = "lanA8D77955-08F6-4D"
        if key == hardcoded_key:
            print(f"[USER_SYSTEM] Hardcoded key matched!")
            return True
        
        # Web panelindeki keys.json'dan kontrol et
        keys_file = "web_keys.json"
        if not os.path.exists(keys_file):
            print(f"[USER_SYSTEM] web_keys.json not found!")
            return False
        
        try:
            with open(keys_file, 'r', encoding='utf-8') as f:
                keys = json.load(f)
            
            print(f"[USER_SYSTEM] Loaded {len(keys)} keys from web_keys.json")
            
            for key_data in keys:
                if key_data['key'] == key:
                    print(f"[USER_SYSTEM] Key found in database!")
                    
                    # Süre kontrolü
                    try:
                        expiry_str = key_data['expiryDate'].replace('Z', '').replace('+00:00', '')
                        if 'T' in expiry_str:
                            expiry = datetime.fromisoformat(expiry_str)
                        else:
                            expiry = datetime.strptime(expiry_str, '%Y-%m-%d %H:%M:%S')
                        
                        print(f"[USER_SYSTEM] Key expiry: {expiry}")
                        print(f"[USER_SYSTEM] Current time: {datetime.now()}")
                        
                        if datetime.now() <= expiry:
                            # Kullanılmamış mı?
                            if not key_data.get('used', False):
                                print(f"[USER_SYSTEM] Key is valid and unused!")
                                return True
                            else:
                                print(f"[USER_SYSTEM] Key already used!")
                        else:
                            print(f"[USER_SYSTEM] Key expired!")
                    except Exception as e:
                        print(f"[USER_SYSTEM] Date parse error: {e}")
                        return False
            
            print(f"[USER_SYSTEM] Key not found in database!")
            return False
        except Exception as e:
            print(f"[USER_SYSTEM] Error reading web_keys.json: {e}")
            return False
    
    def get_key_data(self, key):
        """Key bilgilerini getir"""
        # Hardcoded key için özel veri
        hardcoded_key = "lanA8D77955-08F6-4D"
        if key == hardcoded_key:
            return {
                'key': hardcoded_key,
                'expiryDate': '2099-12-31T23:59:59.000Z',
                'duration': 'Ömür Boyu',
                'note': 'Hardcoded Key'
            }
        
        keys_file = "web_keys.json"
        if not os.path.exists(keys_file):
            return None
        
        try:
            with open(keys_file, 'r', encoding='utf-8') as f:
                keys = json.load(f)
            
            for key_data in keys:
                if key_data['key'] == key:
                    return key_data
            return None
        except:
            return None
    
    def mark_key_used(self, key, username, hwid=None):
        """Key'i kullanıldı olarak işaretle ve HWID'yi kaydet"""
        keys_file = "web_keys.json"
        if not os.path.exists(keys_file):
            return
        
        try:
            with open(keys_file, 'r', encoding='utf-8') as f:
                keys = json.load(f)
            
            for key_data in keys:
                if key_data['key'] == key:
                    key_data['used'] = True
                    key_data['used_by'] = username
                    key_data['used_at'] = datetime.now().isoformat()
                    if hwid:
                        key_data['hwid'] = hwid  # HWID kaydet
                    break
            
            with open(keys_file, 'w', encoding='utf-8') as f:
                json.dump(keys, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def get_key_hwid(self, key):
        """Key'in kayıtlı HWID'sini getir"""
        keys_file = "web_keys.json"
        if not os.path.exists(keys_file):
            return None
        
        try:
            with open(keys_file, 'r', encoding='utf-8') as f:
                keys = json.load(f)
            
            for key_data in keys:
                if key_data['key'] == key:
                    return key_data.get('hwid')
            return None
        except:
            return None
    
    def get_remaining_days(self, username):
        """Kalan gün sayısını getir"""
        if username not in self.users:
            return 0
        
        expiry = datetime.fromisoformat(self.users[username]['key_expiry'])
        remaining = expiry - datetime.now()
        return max(0, remaining.days)
    
    def change_password(self, username, new_password):
        """Kullanıcının şifresini değiştir"""
        if username not in self.users:
            return False, "Kullanıcı bulunamadı!"
        
        # Yeni şifreyi hashle ve encode et
        self.users[username]['password'] = self.hash_password(new_password)
        self.users[username]['password_plain'] = self.encode_password(new_password)
        
        self.save_users()
        return True, "Şifre başarıyla değiştirildi!"
