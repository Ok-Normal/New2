from flask import Flask, request, jsonify
import time

app = Flask(__name__)

rooms = {}
TIMEOUT = 4

def count_to_8bit(count):
    count = max(0, min(255, count))
    return format(count, '08b')

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "Player Counter Active", "active_rooms": len(rooms)})

@app.route('/<room_id>', methods=['GET', 'POST'])
def handle_room(room_id):
    now = time.time()
    
    if room_id in rooms and (now - rooms[room_id]['last_update'] > TIMEOUT):
        del rooms[room_id]

    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        # Đọc cả khóa 'value' thường lẫn 'Value' hoa phòng trường hợp game gửi kiểu nào
        val = str(data.get('value') or data.get('Value') or '00000000')
        player_count = val.count('1')
        rooms[room_id] = {
            'count': player_count,
            'last_update': now
        }

    current_count = rooms[room_id]['count'] if room_id in rooms else 0
    bit_str = count_to_8bit(current_count)
    
    # Trả về cả 'value' thường và 'Value' hoa để HTTP Transmitter đọc được ngay
    return jsonify({
        "value": bit_str,
        "Value": bit_str
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
