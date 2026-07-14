import requests
import json
import re
from http.cookiejar import MozillaCookieJar
import logging

_LOGGER = logging.getLogger(__name__)

class NetflixAPI:
    def __init__(self, cookie_path):
        self.cookie_path = cookie_path
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        })
        self._load_cookies()

    def _load_cookies(self):
        try:
            cj = MozillaCookieJar(self.cookie_path)
            cj.load(ignore_discard=True, ignore_expires=True)
            self.session.cookies.update(cj)
            _LOGGER.info("Netflix Pro: Cookies loaded successfully.")
        except Exception as e:
            _LOGGER.error(f"Netflix Pro: Failed to load cookies: {e}")

    def fetch_data(self):
        data = {
            "account_info": {},
            "profiles": {},
            "raw_falcor_keys": [],
            "raw_falcor_dump": {}
        }
        
        try:
            r = self.session.get('https://www.netflix.com/browse', timeout=10)
            
            # Extract falcorCache JSON from HTML
            match = re.search(r'netflix\.falcorCache\s*=\s*(\{.*?\});', r.text)
            if match:
                falcor_data = json.loads(match.group(1))
                data['raw_falcor_keys'] = list(falcor_data.keys())
                
                # We will only dump a safe subset of the raw data to prevent HA from crashing
                safe_keys = ['profiles', 'lomo', 'videos', 'genres', 'lists', 'search']
                for k in safe_keys:
                    if k in falcor_data:
                        data['raw_falcor_dump'][k] = falcor_data[k]
                
                # Extract Profiles
                if 'profiles' in falcor_data:
                    for p_key, p_data in falcor_data['profiles'].items():
                        if isinstance(p_data, dict) and 'summary' in p_data and isinstance(p_data['summary'], dict) and 'value' in p_data['summary']:
                            summary = p_data['summary']['value']
                            prof_name = summary.get('profileName', 'Unknown')
                            is_active = summary.get('isActive', False)
                            guid = summary.get('guid', '')
                            
                            data['profiles'][prof_name] = {
                                "is_active": is_active,
                                "guid": guid,
                                "avatar": summary.get('avatarUrl', ''),
                                "is_kids": summary.get('isKids', False)
                            }
                            
                            if is_active:
                                data['account_info']['active_profile'] = prof_name
                                
        except Exception as e:
            _LOGGER.error(f"Netflix Pro: Request failed - {e}")

        return data
