from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Place ID của Build Logic!
PLACE_ID = "9527099245"

# Biến lưu tạm ID server của bạn để theo dõi chính xác
saved_server_id = None

def get_roblox_player_count(is_init=False):
    global saved_server_id
    
    # Ghép từng phần để không bao giờ bị lỗi thiếu chữ:
    domain = "games." + "roblox.com"
    path = "/v1/" + "games/" + PLACE_ID + "/servers/Public?sortOrder=Desc&limit=100"
    url = "https://" + domain + path
    
    try:
        res = requests.get(url, timeout=5)

            # Khi bit cuối đầu vào = 1 (00000001), khóa mục tiêu vào phòng 1 người (lúc mới mở)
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
    # Giới hạn số từ 0 đến 99 để vừa vặn với 2 chữ số (chục & đơn vị)
    number = max(0, min(99, int(number)))
    
    tens = number // 10      # Tách hàng chục (VD: 16 -> 1)
    units = number % 10      # Tách hàng đơn vị (VD: 16 -> 6)
    
    # Chuyển mỗi chữ số thành 4 bit nhị phân rồi ghép lại thành chuỗi 8 bit
    bcd_tens = format(tens, '04b')
    bcd_units = format(units, '04b')
    
    return f"{bcd_tens}{bcd_units}"

@app.route('/sync', methods=['GET', 'POST'])
def sync_transmitter():
    # 1. Nhận chuỗi 8 bit từ Build Logic qua GET hoặc POST
    raw_value = "00000000"
    if request.method == 'GET':
        raw_value = request.args.get('Value', request.args.get('value', '00000000'))
    elif request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        raw_value = data.get('Value', data.get('value', '00000000'))

    raw_value = str(raw_value).zfill(8)[-8:]
    
    # Gạt công tắc bit thứ 8 (00000001) để nhận diện server của bạn lúc mới mở
    is_init = (raw_value[-1] == '1')

    # 2. Lấy số người chơi hiện tại từ Roblox
    player_count = get_roblox_player_count(is_init=is_init)

    # 3. Chuyển sang chuẩn BCD 8-bit (4 bit chục + 4 bit đơn vị)
    bcd_output = to_bcd_8bit(player_count)

    return jsonify({
        "Value": bcd_output,
        "Decimal": player_count
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
