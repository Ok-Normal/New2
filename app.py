from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Place ID của game Build Logic!
PLACE_ID = "9527099245"

# Biến lưu tạm ID server của bạn để khóa mục tiêu
saved_server_id = None

def get_roblox_player_count(is_init=False):
    global saved_server_id
    
    # Ghép chuỗi tên miền API Roblox để tránh lỗi rút gọn
    domain = "games." + "roblox.com"
    path = "/v1/" + "games/" + PLACE_ID + "/servers/Public?sortOrder=Desc&limit=100"
    url = "https://" + domain + path
    
    try:
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            servers = res.json().get("data", [])
            if not servers:
                return 0

            # Khi bit thứ 8 = 1 (00000001), tìm đúng phòng 1 người để lưu ID
            if is_init or not saved_server_id:
                for srv in servers:
                    if srv.get("playing") == 1:
                        saved_server_id = srv.get("id")
                        return 1
                saved_server_id = servers[0].get("id")
                return servers[0].get("playing", 0)

            # Tìm đúng server đã lưu để lấy số người chơi hiện tại
            for srv in servers:
                if srv.get("id") == saved_server_id:
                    return srv.get("playing", 0)

            saved_server_id = None
            return servers[0].get("playing", 0)
    except Exception:
        pass
    return 0

def to_bcd_8bit(number):
    # Giới hạn 0 - 99: 4 bit đầu là hàng chục, 4 bit sau là hàng đơn vị
    number = max(0, min(99, int(number)))
    tens = number // 10
    units = number % 10
    return f"{format(tens, '04b')}{format(units, '04b')}"

# Hỗ trợ cả đường dẫn gốc "/" lẫn "/sync" để không bao giờ bị lỗi 404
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

    # Trả về đầy đủ các tên khóa phổ biến để HTTP Transmitter không bị lỗi nil
    return jsonify({
        "value": bcd_output,
        "Value": bcd_output,
        "data": bcd_output,
        "output": bcd_output,
        "result": bcd_output,
        "Decimal": player_count
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
