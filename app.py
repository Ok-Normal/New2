from flask import Flask, request, jsonify
import time

app = Flask(__name__)

# Lưu dữ liệu theo từng phòng và từng khối: { "bl_8821": { "1": {"count": 5, "last": ...}, "2": {"count": 4, "last": ...} } }
rooms = {}
TIMEOUT = 6  # Tự xóa từng phần nếu quá 6 giây không nhận được tín hiệu mới

def count_to_8bit(count):
    count = max(0, min(255, count))
    return format(count, '08b')

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "16-Player Counter Active", "active_rooms": len(rooms)})

@app.route('/<room_id>', methods=['GET', 'POST'])
def handle_room(room_id):
    now = time.time()
    # Lấy mã khối (?part=1 hoặc ?part=2), mặc định là "1" nếu không ghi
    part = request.args.get('part', '1')

    if room_id not in rooms:
        rooms[room_id] = {}

    # Dọn dẹp các khối đã mất tín hiệu quá TIMEOUT giây
    expired_parts = [p for p, info in rooms[room_id].items() if now - info['last'] > TIMEOUT]
    for p in expired_parts:
        del rooms[room_id][p]

    # Khi khối 1 hoặc khối 2 gửi POST lên
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        val = str(data.get('value') or data.get('Value') or '00000000')
        rooms[room_id][part] = {
            'count': val.count('1'),
            'last': now
        }

    # Cộng dồn số người chơi từ tất cả các khối đang hoạt động trong phòng (tối đa 16)
    total_count = sum(info['count'] for info in rooms[room_id].values())
    bit_str = count_to_8bit(total_count)

    return jsonify({
        "value": bit_str,
        "Value": bit_str
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
