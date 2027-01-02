from flask import Flask, request, render_template_string, jsonify
from datetime import datetime

app = Flask(__name__)
player_count = 1
last_updated = "Chủ server đã vào"

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="5">
    <title>Build Logic! Server Tracker</title>
    <style>
        body { font-family: sans-serif; text-align: center; padding-top: 50px; background: #121212; color: white; }
        .box { background: #1e1e1e; display: inline-block; padding: 30px 50px; border-radius: 12px; }
        .count { font-size: 64px; font-weight: bold; color: #4caf50; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="box">
        <h2>Số người chơi trong Server</h2>
        <div class="count">{{ count }}</div>
        <p>Cập nhật lần cuối: {{ updated }}</p>
    </div>
</body>
</html>
"""

@app.route('/track', methods=['GET', 'POST'])
def track():
    global player_count, last_updated
    
    if request.method == 'POST':
        bits = (
            request.form.get('value')
            or request.args.get('value')
            or (request.get_json(silent=True) or {}).get('value')
            or ""
        )
        bits = "".join(c for c in str(bits) if c in ('0', '1'))
        print(f"POST Bits nhận được: {bits}")
        
        if len(bits) >= 5:
            # Lấy 4 bit cuối cùng bên phải làm hàng đơn vị (ví dụ "00000001" -> "0001" = 1)
            don_vi = int(bits[-4:], 2)
            # Lấy bit thứ 5 từ phải sang làm hàng chục (ví dụ "00010110" -> bit thứ 5 từ phải sang là '1' -> 10 + 6 = 16)
            hang_chuc = int(bits[-5])
            player_count = hang_chuc * 10 + don_vi
            last_updated = datetime.now().strftime("%H:%M:%S")
            
    response_bits = format(player_count, '08b')
    return jsonify({"value": response_bits}), 200

@app.route('/')
def index():
    return render_template_string(HTML_PAGE, count=player_count, updated=last_updated)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
