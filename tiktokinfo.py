import requests, time
from datetime import datetime, timezone
import pycountry
import json
from bs4 import BeautifulSoup

username = input("[+] Enter TikTok Username: ")

abbreviations = {
    'N': 10**30,
    'O': 10**27,
    'Sp': 10**24,
    'Sx': 10**21,
    'Qn': 10**18,
    'Qd': 10**15,
    'T': 10**12,
    'B': 10**9,
    'M': 10**6,
    'K': 10**3
}

def abbreviate_nums(number):
    if not isinstance(number, (int, float)):
        return "Unknown"
    for abbr, value in abbreviations.items():
        if number >= value:
            short = number / value
            formatted = f"{short:.2f}".rstrip('0').rstrip('.')
            return f"{formatted}{abbr}"
    return str(int(number))

        
def country_code_to_flag_emoji(country_code):
    country_code = country_code.upper()
    flag_emoji = ''.join(chr(127397 + ord(char)) for char in country_code)
    return flag_emoji

def country_code_to_name(country_code):
    try:
        country = pycountry.countries.get(alpha_2=country_code)
        return country.name
    except Exception:
        return "Unknown"

def language_code_to_name(language_code):
    try:
        language = pycountry.languages.get(alpha_2=language_code)
        return language.name if language else "Unknown"
    except Exception:
        return "Unknown"

class TikTokInfo:
    def __init__(self, username: str, user_agent: str):
        self.username = username.replace("@", "")
        self.user_agent = user_agent
        self.json_data = None
        self.execution_time = None
        self.send_request()                  
    def send_request(self):
        base_headers = {
            "Accept-Language": "en-US,en;q=0.9,ar;q=0.8",
            "Accept": "text/html,application/xhtml+xml,*/*",
            "Connection": "keep-alive",
            "DNT": "1",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "max-age=0",
        }

        ua = self.user_agent

        if "Android" in ua:
            headers = {
                **base_headers,
                "User-Agent": ua,
                "sec-ch-ua-mobile": "?1",
                "sec-ch-ua-platform": "\"Android\"",
                "Sec-Fetch-Site": "same-origin",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Dest": "document",
            }

        elif "iPhone" in ua:
            headers = {
                **base_headers,
                "User-Agent": ua,
                "sec-ch-ua-mobile": "?1",
                "sec-ch-ua-platform": "\"iOS\"",
                "Sec-Fetch-Site": "same-origin",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Dest": "document",
            }

        elif "iPad" in ua:
            headers = {
                **base_headers,
                "User-Agent": ua,
                "sec-ch-ua-mobile": "?1",
                "sec-ch-ua-platform": "\"iOS\"",
                "Sec-Fetch-Site": "same-origin",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Dest": "document",
            }

        else:
            headers = {
                **base_headers,
                "User-Agent": "Mozilla/2.0 (iPadTikTok; CPU OS 19_2 like Mac OS X) AppleWebKit/000000.36 (KHTML, like Gecko) Chrome/10.0.0 Safari/_0637.306",
            }
            
        start_time = time.time()
        r = requests.get(f"https://www.tiktok.com/@{self.username}", headers=headers)

        self.status_code = r.status_code
                
        if r.status_code == 200:
            try:
                soup = BeautifulSoup(r.text, 'html.parser')
                script_tag = soup.find('script', {'id': '__UNIVERSAL_DATA_FOR_REHYDRATION__'})
                script_text = script_tag.string.strip()
                self.json_data = json.loads(script_text)["__DEFAULT_SCOPE__"]["webapp.user-detail"]["userInfo"]
                self.execution_time = time.time() - start_time 
            except Exception as e:
                raise ValueError("Username not found.")
        else:
            raise ValueError("Failed to retrieve data. HTTP Status code: " + str(r.status_code))
                        
    def profile(self):
        try:
            return str(self.json_data["user"]["avatarLarger"])
        except:
            return "https://..png.."

    def get_user_id(self):
        try:
            return str(self.json_data["user"]["id"])
        except:
            return "Unknown"

    def usernames(self):
        try:
            return self.json_data["user"]["uniqueId"]
        except:
            return "Unknown"

    def get_name(self):
        try:
            return self.json_data["user"]["nickname"]
        except:
            return "Unknown"

    def is_verified(self):
        try:
            check = self.json_data["user"]["verified"]
            return "Yes✅" if check else "No❌"
        except:
            return "Unknown"

    def secUid(self):
        try:
            return self.json_data["user"]["secUid"]
        except:
            return "Unknown"

    def is_private(self):
        try:
            check = self.json_data["user"]["privateAccount"]
            return "Private Account" if check else "Public Account"
        except:
            return "Unknown"

    def followers(self):
        try:
            return abbreviate_nums(self.json_data["stats"]["followerCount"])
        except:
            return "Unknown"

    def following(self):
        try:
            return abbreviate_nums(self.json_data["stats"]["followingCount"])
        except:
            return "Unknown"

    def user_create_time(self):
    	try:
    		create_time_unix = int(self.json_data["user"]["createTime"])
    		return datetime.fromtimestamp(create_time_unix, timezone.utc).strftime('%Y-%m-%d | %H:%M:%S %p') if create_time_unix else "Unknown"
    	except:
    		return "Unknown"
          				    								    			
    def last_change_name(self):
        try:
            for field in ["nickNameMod", "nickNameModifyTime", "nicknameModifiedAt", "nickNameLastModified"]:
                if field in self.json_data["user"]:
                    nickname_mod_time = int(self.json_data["user"][field])
                    return datetime.fromtimestamp(nickname_mod_time, timezone.utc).strftime('%Y-%m-%d | %H:%M:%S %p') if nickname_mod_time else "Unknown"
            return "Unknown"
        except:
            return "Unknown"

    def region(self):
        try:
            region_code = self.json_data["user"]["region"]
            country_name = country_code_to_name(region_code)
            flag_emoji = country_code_to_flag_emoji(region_code)
            return f"{country_name} {flag_emoji}"
        except:
            return "Unknown"

    def video_count(self):
        try:
            return abbreviate_nums(self.json_data["stats"]["videoCount"])
        except:
            return "Unknown"

    def open_favorite(self):
        try:
            check = self.json_data["user"]["openFavorite"]
            return "Yes" if check else "No"
        except:
            return "Unknown"

    def see_following(self):
        try:
            check = str(self.json_data["user"]["followingVisibility"])
            return "Yes" if check == "1" else "No"
        except:
            return "Unknown"

    def language(self):
        try:
            language_code = str(self.json_data["user"]["language"])
            return language_code_to_name(language_code)
        except:
            return "Unknown"

    def heart_count(self):
        try:
            return str(abbreviate_nums(self.json_data["stats"]["heart"]))
        except:
            return "Unknown"

    def get_info(self):
        execution_time_str = (
        f"{self.execution_time:.2f} seconds"
        if self.execution_time is not None else "N/A"
    )
        info = {
            "profile": self.profile(),
            "username": self.usernames(),
            "fullname": self.get_name(),
            "userid": self.get_user_id(),
            "changename": self.last_change_name(),
            "create": self.user_create_time(),
            "region": self.region(),
            "language": self.language(),
            "verified": self.is_verified(),
            "private": self.is_private(),            
            "followers": self.followers(),
            "following": self.following(),
            "likes": self.heart_count(),
            "video": self.video_count(),            
            "followingvisibility": self.see_following(),
            "openfavorite": self.open_favorite(),
            "secUid": self.secUid(),            
        }
        return {
        	"status": getattr(self, "status_code"),
        	"execution_time": execution_time_str,
        	"data": info
        }        
             
try:
	find = TikTokInfo(		
		username,
		"Mozilla/5.0 (Linux; Android 8.0.0; Plume L2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.88 Mobile Safari/537.36"
	)
	output = find.get_info()
	
except ValueError as va:
	output = {
    	"status": 404,
		"message": str(va)
	}   				

print(json.dumps(output, indent=2, ensure_ascii=False))