from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

PLACE_ID = "9527099245"
saved_server_id = None

def get_roblox_player_count(is_init=False):
    global saved_server_id
    
    domain = "games." + "roblox.com"
    path = "/v1/" + "games/" + PLACE_ID + "/servers/Public?sortOrder=Asc&limit=100"
    url = "https://" + domain + path
    
    try:
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            servers = res.json().get("data", [])
            if not servers:
                return 0

            # 1. Ưu tiên tuyệt đối các server cụm Singapore gần bạn (ping <= 65ms)
            sg_servers = [srv for srv in servers if srv.get("ping", 999) <= 65]
            # Dự phòng nếu mạng hơi dao động lên tới 110ms
            asia_servers = [srv for srv in servers if srv.get("ping", 999) <= 110]
            
            target_list = sg_servers if sg_servers else (asia_servers if asia_servers else servers)
            
            # Sắp xếp danh sách theo ping từ thấp nhất lên cao nhất (33-40ms sẽ đứng đầu)
            target_list.sort(key=lambda x: x.get("ping", 999))

            # Khi bật bit thứ 8 = 1 (00000001) -> Khóa ngay phòng 1 người có ping thấp nhất
            if is_init:
                for srv in target_list:
                    if srv.get("playing") == 1:
                        saved_server_id = srv.get("id")
                        return 1

            # Nếu đã khóa được ID phòng thì chỉ theo dõi cố định đúng ID đó
            if saved_server_id:
                for srv in servers:
                    if srv.get("id") == saved_server_id:
                        return srv.get("playing", 0)
                saved_server_id = None

            # Tự động tìm phòng 1 người có ping thấp nhất (33-40ms) nếu chưa khóa ID
            for srv in target_list:
                if srv.get("playing") == 1:
                    saved_server_id = srv.get("id")
                    return 1

            return target_list[0].get("playing", 0)
    except Exception:
        pass
    return 0

def to_bcd_8bit(number):
    # 4 bit đầu là hàng chục, 4 bit sau là hàng đơn vị
    number = max(0, min(99, int(number)))
    tens = number // 10
    units = number % 10
    return f"{format(tens, '04b')}{format(units, '04b')}"

@app.route('/', methods=['GET', 'POST'])
@app.route('/sync', methods=['GET', 'POST'])
def sync_transmitter():
    raw_value = "00000000"
    
    if request.method == 'GET':
        raw_value = request.args.get('Value', request.args.get('value', '00000000'))
    elif request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        raw_value = data.get('Value', data.get('value', '00000000'))

    raw_value = str(raw_value).zfill(8)[-8:]
    is_init = (raw_value[-1] == '1')

    player_count = get_roblox_player_count(is_init=is_init)
    bcd_output = to_bcd_8bit(player_count)

    return jsonify({
        "value": bcd_output,
        "Value": bcd_output,
        "data": bcd_output,
        "output": bcd_output,
        "result": bcd_output,
        "Decimal": player_count,
        "locked_server": saved_server_id
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
