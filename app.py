from flask import Flask, request, jsonify
import time

app = Flask(__name__)

# Lưu dữ liệu theo từng phòng trên RAM
rooms = {}
TIMEOUT = 4  # Tự reset về 0 sau 4 giây không nhận được tín hiệu mới (khớp chu kỳ 1s)

def count_to_8bit(count):
    count = max(0, min(255, count))
    return format(count, '08b')

# Trang chủ kiểm tra nhanh trạng thái server (dùng để ping giữ server 24/7 nếu cần)
@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "Player Counter Active", "active_rooms": len(rooms)})

# Đường dẫn chính cho HTTP Transmitter trong Build Logic (ví dụ: /phong1)
@app.route('/<room_id>', methods=['GET', 'POST'])
def handle_room(room_id):
    now = time.time()
    
    # Tự động dọn dẹp nếu phòng đã đóng hoặc người cuối thoát quá 4 giây
    if room_id in rooms and (now - rooms[room_id]['last_update'] > TIMEOUT):
        del rooms[room_id]

    # Nhận tín hiệu POST từ mạch Build Logic gửi lên dạng {"Value": "10110000"}
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        val = str(data.get('Value', '00000000'))
        player_count = val.count('1')
        rooms[room_id] = {
            'count': player_count,
            'last_update': now
        }

    current_count = rooms[room_id]['count'] if room_id in rooms else 0
    return jsonify({"Value": count_to_8bit(current_count)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
