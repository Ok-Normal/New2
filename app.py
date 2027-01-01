from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

PLACE_ID = "9527099245"
saved_server_id = None

def get_roblox_player_count(is_init=False):
    global saved_server_id
    domain = "games." + "roblox.com"
    path = "/v1/" + "games/" + PLACE_ID + "/servers/Public?sortOrder=Desc&limit=100"
    url = "https://" + domain + path
    
    try:
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            servers = res.json().get("data", [])
            if not servers:
                return 0

            if is_init or not saved_server_id:
                for srv in servers:
                    if srv.get("playing") == 1:
                        saved_server_id = srv.get("id")
                        return 1
                saved_server_id = servers[0].get("id")
                return servers[0].get("playing", 0)

            for srv in servers:
                if srv.get("id") == saved_server_id:
                    return srv.get("playing", 0)

            saved_server_id = None
            return servers[0].get("playing", 0)
    except Exception:
        pass
    return 0

def to_bcd_8bit(number):
    number = max(0, min(99, int(number)))
    tens = number // 10
    units = number % 10
    return f"{format(tens, '04b')}{format(units, '04b')}"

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
        "Decimal": player_count
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
