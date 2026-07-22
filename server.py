import os
import ssl
import json
import base64
import subprocess
import time
import urllib.request
import urllib.error
from flask import Flask, jsonify, request, send_from_directory, Response

app = Flask(__name__)

# Cache for lockfile and install directory connection information
lockfile_cache = None
league_dir_cache = None

def find_league_dir():
    global league_dir_cache
    if league_dir_cache and os.path.exists(os.path.join(league_dir_cache, "LeagueClient.exe")):
        return league_dir_cache
        
    # 1. Try to detect by running process
    try:
        cmd = ["powershell", "-Command", "Get-CimInstance Win32_Process -Filter \"Name = 'LeagueClient.exe'\" | Select-Object -ExpandProperty Path"]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=3)
        path = result.stdout.strip()
        if path and os.path.exists(path):
            league_dir_cache = os.path.dirname(path)
            return league_dir_cache
    except Exception:
        pass

    # 2. Try to read RiotClientInstalls.json
    try:
        program_data = os.environ.get("PROGRAMDATA", "C:\\ProgramData")
        json_path = os.path.join(program_data, "Riot Games", "RiotClientInstalls.json")
        if os.path.exists(json_path):
            with open(json_path, "r", encoding="utf-8") as f:
                installs = json.load(f)
                # Look for a path containing League of Legends or having LeagueClient.exe in it
                # The JSON often has a list of paths in "rc_default", "rc_live" or as keys/values
                paths_to_check = []
                if isinstance(installs, dict):
                    for key, val in installs.items():
                        if isinstance(val, str):
                            paths_to_check.append(val)
                        elif isinstance(val, list):
                            paths_to_check.extend([v for v in val if isinstance(v, str)])
                
                for path in paths_to_check:
                    if os.path.exists(path):
                        if os.path.isfile(path):
                            path = os.path.dirname(path)
                        if os.path.exists(os.path.join(path, "LeagueClient.exe")):
                            league_dir_cache = path
                            return league_dir_cache
    except Exception:
        pass

    # 3. Fallback to default install path
    default_path = r"C:\Riot Games\League of Legends"
    if os.path.exists(default_path):
        league_dir_cache = default_path
        return league_dir_cache

    return None

def get_lockfile_info():
    global lockfile_cache
    
    league_dir = find_league_dir()
    if not league_dir:
        lockfile_cache = None
        return None
        
    lockfile_path = os.path.join(league_dir, "lockfile")
    if not os.path.exists(lockfile_path):
        # Client might not be running
        lockfile_cache = None
        return None
        
    try:
        with open(lockfile_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            parts = content.split(":")
            if len(parts) >= 5:
                lockfile_cache = {
                    "port": int(parts[2]),
                    "password": parts[3],
                    "protocol": parts[4]
                }
                return lockfile_cache
    except Exception:
        pass
        
    lockfile_cache = None
    return None

def make_lcu_request(method, endpoint, payload=None):
    info = get_lockfile_info()
    if not info:
        return {"error": "LoL Client not running or lockfile not found"}, 503, "application/json"
        
    port = info["port"]
    password = info["password"]
    protocol = info["protocol"]
    
    url = f"{protocol}://127.0.0.1:{port}{endpoint}"
    
    auth_str = f"riot:{password}"
    auth_b64 = base64.b64encode(auth_str.encode("utf-8")).decode("utf-8")
    
    headers = {
        "Authorization": f"Basic {auth_b64}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        
    req = urllib.request.Request(url, headers=headers, method=method, data=data)
    
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
            status_code = response.status
            content_type = response.headers.get("Content-Type", "application/json")
            res_content = response.read()
            
            if "image/" in content_type:
                return res_content, status_code, content_type
                
            try:
                res_json = json.loads(res_content.decode("utf-8"))
            except ValueError:
                res_json = res_content.decode("utf-8")
            return res_json, status_code, content_type
            
    except urllib.error.HTTPError as e:
        try:
            err_content = e.read().decode("utf-8")
            err_json = json.loads(err_content)
        except Exception:
            err_json = e.reason
        return {"error": err_json}, e.code, "application/json"
    except Exception as e:
        return {"error": str(e)}, 500, "application/json"

def get_blue_essence():
    # Try `/lol-inventory/v1/wallet/BE` first (most reliable)
    res, status, _ = make_lcu_request("GET", "/lol-inventory/v1/wallet/BE")
    if status == 200 and isinstance(res, dict):
        lower_res = {k.lower(): v for k, v in res.items()}
        for key in ["lol_blue_essence", "blueessence", "be", "ip", "amount"]:
            if key in lower_res:
                return lower_res[key]
            
    # Fallback to general wallet
    res, status, _ = make_lcu_request("GET", "/lol-inventory/v1/wallet")
    if status == 200 and isinstance(res, dict):
        lower_res = {k.lower(): v for k, v in res.items()}
        for key in ["lol_blue_essence", "blueessence", "be", "ip", "amount"]:
            if key in lower_res:
                return lower_res[key]
            
    return 0

@app.route("/")
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "index.html")

@app.route("/api/debug", methods=["GET"])
def api_debug():
    info = get_lockfile_info()
    if not info:
        return jsonify({"error": "League Client not running or lockfile not found"}), 503
        
    summoner_res, summoner_status, _ = make_lcu_request("GET", "/lol-summoner/v1/current-summoner")
    loot_res, loot_status, _ = make_lcu_request("GET", "/lol-loot/v1/player-loot")
    wallet_res1, wallet_status1, _ = make_lcu_request("GET", "/lol-store/v1/wallet")
    wallet_res2, wallet_status2, _ = make_lcu_request("GET", "/lol-inventory/v1/wallet")
    wallet_res3, wallet_status3, _ = make_lcu_request("GET", "/lol-inventory/v1/wallet/BE")
    
    loot_preview = loot_res[:10] if isinstance(loot_res, list) else loot_res
    
    return jsonify({
        "summoner": {"status": summoner_status, "data": summoner_res},
        "wallet_store": {"status": wallet_status1, "data": wallet_res1},
        "wallet_inventory": {"status": wallet_status2, "data": wallet_res2},
        "wallet_inventory_be": {"status": wallet_status3, "data": wallet_res3},
        "loot_preview": {"status": loot_status, "data": loot_preview}
    })

@app.route("/api/status", methods=["GET"])
def api_status():
    info = get_lockfile_info()
    if not info:
        return jsonify({
            "status": "disconnected",
            "message": "League of Legends 클라이언트가 실행 중이지 않거나 감지되지 않았습니다."
        })
        
    # 1. Fetch summoner information
    summoner_res, status, _ = make_lcu_request("GET", "/lol-summoner/v1/current-summoner")
    if status != 200:
        return jsonify({
            "status": "disconnected",
            "message": "소환사 정보를 가져올 수 없습니다. 로그인이 완료되었는지 확인해 주세요."
        })
        
    summoner_name = summoner_res.get("gameName", summoner_res.get("displayName", "알 수 없음"))
    tag_line = summoner_res.get("tagLine", "")
    full_name = f"{summoner_name}#{tag_line}" if tag_line else summoner_name
    summoner_level = summoner_res.get("summonerLevel", 0)
    profile_icon_id = summoner_res.get("profileIconId", 0)
    
    # 2. Fetch wallet (Blue Essence)
    blue_essence = get_blue_essence()
    
    # 3. Fetch owned champion IDs
    owned_champions_res, status, _ = make_lcu_request("GET", "/lol-champions/v1/owned-champions-minimal")
    owned_ids = set()
    if status == 200 and isinstance(owned_champions_res, list):
        for champ in owned_champions_res:
            champ_id = champ.get("id")
            if champ_id is not None:
                owned_ids.add(champ_id)
            
    # 4. Fetch player loot (champion shards)
    loot_res, status, _ = make_lcu_request("GET", "/lol-loot/v1/player-loot")
    
    owned_shards = []
    unowned_shards = []
    
    if status == 200 and isinstance(loot_res, list):
        for item in loot_res:
            # Check both 'type' and 'lootType' to handle different LCU versions
            item_type = item.get("type") or item.get("lootType")
            if item_type == "CHAMPION_RENTAL":
                loot_id = item.get("lootId")
                
                # Retrieve Champion ID: try storeItemId first, fallback to parsing lootId, fallback to value
                champ_id = item.get("storeItemId")
                if not champ_id:
                    try:
                        champ_id = int(loot_id.split("_")[-1])
                    except Exception:
                        champ_id = item.get("value")
                        
                count = item.get("count", 0)
                disenchant_value = item.get("disenchantValue", 0)
                upgrade_value = item.get("upgradeEssenceValue", 0)
                tile_path = item.get("tilePath", "")
                
                # Look up champion info
                champ_name = item.get("itemDesc", "알 수 없는 챔피언")
                is_owned = champ_id in owned_ids
                
                shard_data = {
                    "lootId": loot_id,
                    "championId": champ_id,
                    "name": champ_name,
                    "count": count,
                    "disenchantValue": disenchant_value,
                    "upgradeValue": upgrade_value,
                    "tilePath": tile_path,
                    "owned": is_owned
                }
                
                if is_owned:
                    owned_shards.append(shard_data)
                else:
                    unowned_shards.append(shard_data)
                    
    return jsonify({
        "status": "connected",
        "summoner": {
            "name": full_name,
            "level": summoner_level,
            "profileIconId": profile_icon_id,
            "blueEssence": blue_essence
        },
        "owned_shards": owned_shards,
        "unowned_shards": unowned_shards
    })

@app.route("/api/image", methods=["GET"])
def api_image():
    path = request.args.get("path")
    if not path:
        return jsonify({"error": "Path parameter is required"}), 400
        
    # Standard security check - only proxy asset paths
    if not path.startswith("/lol-game-data/assets/"):
        return jsonify({"error": "Invalid asset path"}), 400
        
    res_content, status_code, content_type = make_lcu_request("GET", path)
    
    if status_code != 200:
        # Return a fallback or error
        return jsonify({"error": "Failed to retrieve asset from client"}), status_code
        
    return Response(res_content, mimetype=content_type)

@app.route("/api/process", methods=["POST"])
def api_process():
    data = request.get_json() or {}
    disenchant_list = data.get("disenchant", [])
    upgrade_list = data.get("upgrade", [])
    
    logs = []
    success_count = 0
    fail_count = 0
    
    # 1. Process Disenchants (Owned champions or extra duplicates)
    for item in disenchant_list:
        loot_id = item.get("lootId")
        count = item.get("count", 1)
        champ_name = item.get("name", loot_id)
        
        # POST /lol-loot/v1/recipes/CHAMPION_RENTAL_disenchant/craft?repeat=count
        endpoint = f"/lol-loot/v1/recipes/CHAMPION_RENTAL_disenchant/craft?repeat={count}"
        res, status, _ = make_lcu_request("POST", endpoint, payload=[loot_id])
        
        if status in [200, 204]:
            logs.append(f"[성공] {champ_name} 파편 {count}개 추출 완료 (+{item.get('disenchantValue', 0) * count} BE)")
            success_count += 1
        else:
            err_msg = res.get("error", "알 수 없는 오류") if isinstance(res, dict) else str(res)
            logs.append(f"[실패] {champ_name} 파편 {count}개 추출 실패: {err_msg}")
            fail_count += 1
            
        time.sleep(0.3)  # Give the LCU server room to breathe
            
    # 2. Process Upgrades (Unowned champions)
    for item in upgrade_list:
        loot_id = item.get("lootId")
        champ_name = item.get("name", loot_id)
        cost = item.get("upgradeValue", 0)
        
        # POST /lol-loot/v1/recipes/CHAMPION_upgrade/craft?repeat=1
        endpoint = "/lol-loot/v1/recipes/CHAMPION_upgrade/craft?repeat=1"
        res, status, _ = make_lcu_request("POST", endpoint, payload=[loot_id, "CURRENCY_champion"])
        
        if status in [200, 204]:
            logs.append(f"[성공] {champ_name} 영구 획득 완료 (소모: {cost} BE)")
            success_count += 1
        else:
            err_msg = res.get("error", "알 수 없는 오류") if isinstance(res, dict) else str(res)
            logs.append(f"[실패] {champ_name} 영구 획득 실패: {err_msg}")
            fail_count += 1
            
        time.sleep(0.3)  # Give the LCU server room to breathe
            
    return jsonify({
        "success": True,
        "logs": logs,
        "summary": {
            "success_count": success_count,
            "fail_count": fail_count
        }
    })

if __name__ == "__main__":
    print("--------------------------------------------------")
    print(" LoL 챔피언 파편 자동 정리기 로컬 서버 가동 중...")
    print(" 웹 브라우저에서 아래 주소로 접속해 주세요:")
    print(" http://localhost:8282")
    print("--------------------------------------------------")
    app.run(host="127.0.0.1", port=8282, debug=True)
