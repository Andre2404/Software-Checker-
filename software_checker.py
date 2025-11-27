import platform
import psutil
import requests
from bs4 import BeautifulSoup
import re
import json
import os
from urllib.parse import quote_plus

class SoftwareCompatibilityChecker:
    def __init__(self):
        self.system_specs = self.get_system_specs()
        # API Keys - bisa diisi di sini atau di environment variable
        self.google_api_key = os.getenv('GOOGLE_API_KEY', '')
        self.google_cx = os.getenv('GOOGLE_CX', '')
        self.serpapi_key = os.getenv('SERPAPI_KEY', '')
        
    def get_system_specs(self):
        """Mendapatkan spesifikasi sistem saat ini"""
        print("🔍 Mendeteksi spesifikasi laptop Anda...\n")
        
        specs = {
            'os': platform.system(),
            'os_version': platform.version(),
            'processor': platform.processor(),
            'ram_gb': round(psutil.virtual_memory().total / (1024**3), 2),
            'available_ram_gb': round(psutil.virtual_memory().available / (1024**3), 2),
            'disk_free_gb': round(psutil.disk_usage('/').free / (1024**3), 2)
        }
        
        return specs
    
    def display_system_specs(self):
        """Menampilkan spesifikasi sistem"""
        print("=" * 60)
        print("💻 SPESIFIKASI LAPTOP ANDA")
        print("=" * 60)
        print(f"OS: {self.system_specs['os']} {self.system_specs['os_version']}")
        print(f"Processor: {self.system_specs['processor']}")
        print(f"RAM Total: {self.system_specs['ram_gb']} GB")
        print(f"RAM Tersedia: {self.system_specs['available_ram_gb']} GB")
        print(f"Disk Tersedia: {self.system_specs['disk_free_gb']} GB")
        print("=" * 60 + "\n")
    
    def search_with_google_api(self, software_name):
        """Method 1: Google Custom Search API"""
        if not self.google_api_key or not self.google_cx:
            return None
        
        print("🔎 Mencari via Google Custom Search API...")
        
        try:
            query = f"{software_name} system requirements specs"
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': self.google_cx,
                'q': query,
                'num': 5
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'items' in data:
                    # Gabungkan snippet dari hasil pencarian
                    text = ' '.join([item.get('snippet', '') for item in data['items']])
                    print("✅ Data ditemukan via Google API!")
                    return self.extract_requirements_from_text(text, software_name, 'Google API')
            else:
                print(f"⚠️ Google API error: {response.status_code}")
        
        except Exception as e:
            print(f"⚠️ Google API gagal: {e}")
        
        return None
    
    def search_with_serpapi(self, software_name):
        """Method 2: SerpAPI (Google Results)"""
        if not self.serpapi_key:
            return None
        
        print("🔎 Mencari via SerpAPI...")
        
        try:
            query = f"{software_name} system requirements"
            url = "https://serpapi.com/search"
            params = {
                'api_key': self.serpapi_key,
                'q': query,
                'engine': 'google',
                'num': 5
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Ekstrak dari organic results
                text = ""
                if 'organic_results' in data:
                    for result in data['organic_results'][:5]:
                        text += result.get('snippet', '') + " "
                
                # Ekstrak dari answer box jika ada
                if 'answer_box' in data:
                    text += data['answer_box'].get('answer', '') + " "
                    text += data['answer_box'].get('snippet', '') + " "
                
                if text:
                    print("✅ Data ditemukan via SerpAPI!")
                    return self.extract_requirements_from_text(text, software_name, 'SerpAPI')
            else:
                print(f"⚠️ SerpAPI error: {response.status_code}")
        
        except Exception as e:
            print(f"⚠️ SerpAPI gagal: {e}")
        
        return None
    
    def search_with_direct_scraping(self, software_name):
        """Method 3: Direct web scraping dari beberapa sumber"""
        print("🔎 Mencari via direct scraping...")
        
        # Target websites yang sering punya system requirements
        sources = [
            f"https://www.systemrequirementslab.com/cyri/search?q={quote_plus(software_name)}",
            # Bisa tambah sumber lain
        ]
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        for source in sources:
            try:
                response = requests.get(source, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    text = soup.get_text()
                    
                    # Cek apakah ada informasi yang relevan
                    if 'gb' in text.lower() or 'ram' in text.lower():
                        print("✅ Data ditemukan via web scraping!")
                        return self.extract_requirements_from_text(text, software_name, 'Web Scraping')
            
            except Exception as e:
                continue
        
        return None
    
    def search_via_duckduckgo(self, software_name):
        """Method 4: DuckDuckGo HTML (backup)"""
        print("🔎 Mencari via DuckDuckGo...")
        
        try:
            query = f"{software_name} system requirements minimum specs"
            url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                snippets = soup.find_all('a', class_='result__snippet')
                
                if snippets:
                    text = ' '.join([s.get_text() for s in snippets[:10]])
                    print("✅ Data ditemukan via DuckDuckGo!")
                    return self.extract_requirements_from_text(text, software_name, 'DuckDuckGo')
        
        except Exception as e:
            print(f"⚠️ DuckDuckGo gagal: {e}")
        
        return None
    
    def scrape_official_page(self, software_name):
        """Method 5: Coba scrape halaman official jika URL diberikan"""
        print("\n💡 Punya link official system requirements? (tekan Enter untuk skip)")
        url = input("URL: ").strip()
        
        if not url:
            return None
        
        print("🔎 Mengambil data dari URL...")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                text = soup.get_text()
                
                print("✅ Data berhasil diambil dari URL!")
                return self.extract_requirements_from_text(text, software_name, f'Official Page: {url}')
        
        except Exception as e:
            print(f"⚠️ Gagal mengakses URL: {e}")
        
        return None
    
    def extract_requirements_from_text(self, text, software_name, source):
        """Ekstrak requirement dari text dengan regex pattern yang lebih baik"""
        requirements = {
            'ram_gb': None,
            'storage_gb': None,
            'os': None,
            'processor': None,
            'graphics': None,
            'source': source
        }
        
        # Extract RAM dengan berbagai pattern
        ram_patterns = [
            r'(?:minimum|min|required|minimum\s+RAM)[:\s]+(\d+)\s*GB',
            r'(\d+)\s*GB\s+(?:of\s+)?RAM',
            r'RAM[:\s]+(\d+)\s*GB',
            r'Memory[:\s]+(\d+)\s*GB',
            r'(\d+)GB\s+RAM',
            r'at\s+least\s+(\d+)\s*GB\s+RAM'
        ]
        
        for pattern in ram_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Ambil nilai minimum jika ada beberapa
                ram_values = [int(m) for m in matches if m.isdigit()]
                if ram_values:
                    requirements['ram_gb'] = min(ram_values)
                    break
        
        # Extract Storage
        storage_patterns = [
            r'(\d+)\s*GB\s+(?:available|free|of)?\s*(?:disk|storage|hard drive)?\s*space',
            r'(?:disk|storage|space)[:\s]+(\d+)\s*GB',
            r'hard drive[:\s]+(\d+)\s*GB',
            r'(\d+)GB\s+(?:available|free)\s+space',
            r'HDD[:\s]+(\d+)\s*GB',
            r'(\d+)\s*GB\s+\(SSD\)',
            r'(\d+)\s*GB\s+installation\s+space'
        ]
        
        for pattern in storage_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                storage_values = [int(m) for m in matches if m.isdigit() and int(m) > 1]
                if storage_values:
                    requirements['storage_gb'] = min(storage_values)
                    break
        
        # Extract OS dengan lebih detail
        os_patterns = [
            (r'Windows\s+(\d+|XP|Vista|7|8|10|11)', 'Windows'),
            (r'macOS\s+([\d\.]+|Catalina|Big Sur|Monterey|Ventura|Sonoma)', 'macOS'),
            (r'Mac OS X\s+([\d\.]+)', 'macOS'),
            (r'Ubuntu\s+([\d\.]+)', 'Linux'),
            (r'Linux', 'Linux')
        ]
        
        for pattern, os_type in os_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if len(match.groups()) > 0:
                    requirements['os'] = f"{os_type} {match.group(1)}"
                else:
                    requirements['os'] = os_type
                break
        
        # Extract Processor info
        proc_patterns = [
            r'(?:Processor|CPU)[:\s]+(Intel|AMD|Apple)\s+[^\n,]+',
            r'(Intel Core i[3579]|AMD Ryzen|Apple M\d)',
        ]
        
        for pattern in proc_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                requirements['processor'] = match.group(0).strip()
                break
        
        # Extract Graphics info
        graphics_patterns = [
            r'(?:Graphics|GPU|Video Card)[:\s]+([^\n]+?)(?:\n|;|$)',
            r'(NVIDIA|AMD|Intel)\s+(?:GeForce|Radeon|Iris|Arc)\s+[^\n,;]+',
        ]
        
        for pattern in graphics_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                requirements['graphics'] = match.group(1).strip()[:50]
                break
        
        return requirements
    
    def search_software_requirements(self, software_name):
        """Mencari spesifikasi dengan multiple methods (prioritas)"""
        print(f"🔎 Mencari spesifikasi untuk: {software_name}...\n")
        
        methods = [
            ('Google Custom Search API', self.search_with_google_api),
            ('SerpAPI', self.search_with_serpapi),
            ('DuckDuckGo', self.search_via_duckduckgo),
            ('Web Scraping', self.search_with_direct_scraping),
        ]
        
        # Coba setiap method sampai ada yang berhasil
        for method_name, method_func in methods:
            requirements = method_func(software_name)
            
            if requirements and (requirements['ram_gb'] or requirements['storage_gb']):
                return requirements
        
        # Jika semua gagal, tawarkan input URL manual
        print("\n⚠️ Semua metode otomatis gagal.")
        requirements = self.scrape_official_page(software_name)
        
        return requirements
    
    def compare_specs(self, software_requirements):
        """Membandingkan spesifikasi sistem dengan requirements software"""
        print("\n" + "=" * 60)
        print("📊 HASIL PERBANDINGAN")
        print("=" * 60)
        print(f"Sumber data: {software_requirements['source']}\n")
        
        compatible = True
        warnings = []
        
        # Check RAM
        if software_requirements['ram_gb']:
            print(f"🎯 RAM:")
            print(f"   Dibutuhkan: {software_requirements['ram_gb']} GB")
            print(f"   Anda punya: {self.system_specs['ram_gb']} GB")
            
            if self.system_specs['ram_gb'] < software_requirements['ram_gb']:
                print(f"   ❌ RAM TIDAK CUKUP!")
                compatible = False
            elif self.system_specs['ram_gb'] < software_requirements['ram_gb'] * 1.5:
                print(f"   ⚠️ RAM CUKUP tapi pas-pasan (rekomendasi: {software_requirements['ram_gb'] * 1.5:.0f} GB)")
                warnings.append("RAM minimal, performa mungkin tidak optimal")
            else:
                print(f"   ✅ RAM CUKUP")
        else:
            print(f"🎯 RAM: ⚠️ Data tidak ditemukan")
            warnings.append("RAM requirement tidak ditemukan")
        
        # Check Storage
        if software_requirements['storage_gb']:
            print(f"\n💾 Storage:")
            print(f"   Dibutuhkan: {software_requirements['storage_gb']} GB")
            print(f"   Anda punya: {self.system_specs['disk_free_gb']:.2f} GB tersedia")
            
            if self.system_specs['disk_free_gb'] < software_requirements['storage_gb']:
                print(f"   ❌ STORAGE TIDAK CUKUP!")
                compatible = False
            elif self.system_specs['disk_free_gb'] < software_requirements['storage_gb'] * 1.2:
                print(f"   ⚠️ STORAGE CUKUP tapi pas-pasan")
                warnings.append("Sisakan lebih banyak space untuk file temporary")
            else:
                print(f"   ✅ STORAGE CUKUP")
        else:
            print(f"💾 Storage: ⚠️ Data tidak ditemukan")
            warnings.append("Storage requirement tidak ditemukan")
        
        # Check OS
        if software_requirements['os']:
            print(f"\n🖥️ Operating System:")
            print(f"   Dibutuhkan: {software_requirements['os']}")
            print(f"   Anda gunakan: {self.system_specs['os']}")
            
            req_os_lower = software_requirements['os'].lower()
            sys_os_lower = self.system_specs['os'].lower()
            
            if 'windows' in req_os_lower and 'windows' not in sys_os_lower:
                print(f"   ❌ OS TIDAK KOMPATIBEL")
                compatible = False
            elif 'mac' in req_os_lower and 'darwin' not in sys_os_lower:
                print(f"   ❌ OS TIDAK KOMPATIBEL")
                compatible = False
            elif 'linux' in req_os_lower and 'linux' not in sys_os_lower:
                print(f"   ❌ OS TIDAK KOMPATIBEL")
                compatible = False
            else:
                print(f"   ✅ OS KOMPATIBEL")
        else:
            print(f"🖥️ OS: ⚠️ Data tidak ditemukan")
            warnings.append("OS requirement tidak ditemukan")
        
        # Check Processor
        if software_requirements['processor']:
            print(f"\n⚙️ Processor:")
            print(f"   Dibutuhkan: {software_requirements['processor']}")
            print(f"   Anda punya: {self.system_specs['processor']}")
            print(f"   ⚠️ Silakan cek manual kompatibilitas processor")
        
        # Check Graphics
        if software_requirements['graphics']:
            print(f"\n🎮 Graphics:")
            print(f"   Dibutuhkan: {software_requirements['graphics']}")
            print(f"   ⚠️ Silakan cek manual graphics card Anda")
        
        # Kesimpulan
        print("\n" + "=" * 60)
        
        if compatible and not warnings:
            print("✅ KESIMPULAN: Software DAPAT dijalankan di laptop Anda!")
        elif compatible and warnings:
            print("⚠️ KESIMPULAN: Software DAPAT dijalankan, tapi perhatikan hal berikut:")
            for w in warnings:
                print(f"   • {w}")
        else:
            print("❌ KESIMPULAN: Software TIDAK DAPAT dijalankan di laptop Anda!")
            print("\nAlasan:")
            if self.system_specs['ram_gb'] < (software_requirements['ram_gb'] or 0):
                print(f"   • RAM kurang {(software_requirements['ram_gb'] or 0) - self.system_specs['ram_gb']:.2f} GB")
            if self.system_specs['disk_free_gb'] < (software_requirements['storage_gb'] or 0):
                print(f"   • Storage kurang {(software_requirements['storage_gb'] or 0) - self.system_specs['disk_free_gb']:.2f} GB")
        
        print("=" * 60)
    
    def manual_input_requirements(self):
        """Opsi untuk input manual jika search gagal"""
        print("\n⚠️ Tidak dapat menemukan spesifikasi secara otomatis.")
        print("Silakan input spesifikasi secara manual:\n")
        
        requirements = {}
        
        try:
            ram = input("RAM yang dibutuhkan (GB, Enter untuk skip): ")
            requirements['ram_gb'] = int(ram) if ram else None
            
            storage = input("Storage yang dibutuhkan (GB, Enter untuk skip): ")
            requirements['storage_gb'] = int(storage) if storage else None
            
            os_req = input("OS yang dibutuhkan (Enter untuk skip): ")
            requirements['os'] = os_req if os_req else None
            
            proc = input("Processor yang dibutuhkan (Enter untuk skip): ")
            requirements['processor'] = proc if proc else None
            
            requirements['source'] = 'Manual Input'
            requirements['graphics'] = None
            
            return requirements
        except ValueError:
            print("❌ Input tidak valid!")
            return None
    
    def setup_api_keys(self):
        """Setup API keys jika belum ada"""
        print("\n" + "=" * 60)
        print("⚙️ SETUP API KEYS (OPSIONAL)")
        print("=" * 60)
        print("\nUntuk hasil lebih akurat, Anda bisa setup API keys berikut:")
        print("\n1. Google Custom Search API (100 queries/hari gratis)")
        print("   https://developers.google.com/custom-search/v1/overview")
        print("\n2. SerpAPI (100 searches/bulan gratis)")
        print("   https://serpapi.com/")
        print("\nCatatan: Program tetap bisa jalan tanpa API key!\n")
        
        setup = input("Mau setup API keys sekarang? (y/n): ")
        
        if setup.lower() == 'y':
            print("\n--- Google Custom Search API ---")
            google_key = input("Google API Key (Enter untuk skip): ").strip()
            if google_key:
                self.google_api_key = google_key
                google_cx = input("Google Custom Search Engine ID (CX): ").strip()
                self.google_cx = google_cx
            
            print("\n--- SerpAPI ---")
            serp_key = input("SerpAPI Key (Enter untuk skip): ").strip()
            if serp_key:
                self.serpapi_key = serp_key
            
            print("\n✅ API keys berhasil disimpan untuk sesi ini!")
    
    def run(self):
        """Menjalankan program utama"""
        print("\n" + "=" * 60)
        print("🔧 SOFTWARE COMPATIBILITY CHECKER PRO")
        print("=" * 60)
        
        # Cek apakah ada API keys
        if not self.google_api_key and not self.serpapi_key:
            print("\n💡 Tip: Anda belum setup API keys")
            setup = input("Ingin setup sekarang untuk hasil lebih akurat? (y/n): ")
            if setup.lower() == 'y':
                self.setup_api_keys()
        
        self.display_system_specs()
        
        software_name = input("Masukkan nama software yang ingin di-download: ").strip()
        
        if not software_name:
            print("❌ Nama software tidak boleh kosong!")
            return
        
        # Cari spesifikasi
        requirements = self.search_software_requirements(software_name)
        
        # Jika tidak ditemukan, tawarkan manual input
        if not requirements or (not requirements.get('ram_gb') and not requirements.get('storage_gb')):
            print(f"\n⚠️ Spesifikasi untuk '{software_name}' tidak ditemukan.")
            print("\n💡 Tips:")
            print("   • Gunakan nama lengkap (contoh: 'Adobe Photoshop 2024')")
            print("   • Coba tambahkan versi (contoh: 'Visual Studio Code 2024')")
            print("   • Sertakan publisher (contoh: 'Autodesk Maya 2024')")
            
            choice = input("\nPilihan:\n1. Input manual\n2. Coba lagi\n3. Keluar\nPilih (1/2/3): ")
            
            if choice == '1':
                requirements = self.manual_input_requirements()
            elif choice == '2':
                return self.run()
            else:
                return
        
        if requirements:
            self.compare_specs(requirements)
            
            # Tawarkan cek software lain
            another = input("\n\nCek software lain? (y/n): ")
            if another.lower() == 'y':
                print("\n" + "="*60 + "\n")
                self.run()
        else:
            print("\n❌ Gagal mendapatkan spesifikasi software.")

# Menjalankan program
if __name__ == "__main__":
    try:
        checker = SoftwareCompatibilityChecker()
        checker.run()
    except KeyboardInterrupt:
        print("\n\n👋 Program dihentikan. Terima kasih!")
    except Exception as e:
        print(f"\n❌ Error: {e}")