from flask import Flask, request, jsonify
import time
import re

app = Flask(__name__)

rooms = {}
TIMEOUT = 15  # Tăng lên 15 giây để bạn dễ test bấm tay

def count_to_8bit(count):
    count = max(0, min(255, count))
    return format(count, '08b')

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "16-Player Counter Active", "rooms": rooms})

@app.route('/<room_id>', methods=['GET', 'POST'])
def handle_room(room_id):
    now = time.time()
    part = request.args.get('part', '1')

    if room_id not in rooms:
        rooms[room_id] = {}

    expired_parts = [p for p, info in rooms[room_id].items() if now - info['last'] > TIMEOUT]
    for p in expired_parts:
        del rooms[room_id][p]

    if request.method == 'POST':
        # Lấy toàn bộ dữ liệu thô game gửi lên (bất kể JSON hay Form)
        raw_data = request.get_data(as_text=True) or str(request.form.to_dict())
        # Tìm chuỗi 8 bit (gồm toàn số 0 và 1) trong dữ liệu gửi lên
        match = re.search(r'[01]{8}', raw_data)
        bit_received = match.group(0) if match else '00000000'
        
        rooms[room_id][part] = {
            'count': bit_received.count('1'),
            'raw': raw_data,
            'last': now
        }

    total_count = sum(info['count'] for info in rooms[room_id].values())
    bit_str = count_to_8bit(total_count)

    return jsonify({
        "value": bit_str,
        "Value": bit_str
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
