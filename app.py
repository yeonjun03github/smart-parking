from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
import mysql.connector
import os
import threading
import time
import random  # Mock 센서용

app = Flask(__name__)
CORS(app)

# ─────────────────────────────
# DB 연결
# ─────────────────────────────
def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "parkuser"),
        password=os.environ.get("DB_PASSWORD", "park1234"),
        database=os.environ.get("DB_NAME", "parking")
    )

# ─────────────────────────────
# Mock 센서 (라즈베리파이 없을 때)
# 실제 배포 시 sensor.py로 교체
# ─────────────────────────────
slot_state = {"A": False, "B": False}  # False = 공석

def mock_sensor_loop():
    """2초마다 랜덤으로 주차 상태 변경 (테스트용)"""
    while True:
        for slot in ["A", "B"]:
            prev = slot_state[slot]
            # 30% 확률로 상태 변경
            if random.random() < 0.3:
                slot_state[slot] = not prev
                event = "IN" if slot_state[slot] else "OUT"
                fee = random.randint(1, 6) * 500 if event == "OUT" else 0

                try:
                    db = get_db()
                    cursor = db.cursor()

                    # 입출차 기록
                    cursor.execute(
                        "INSERT INTO parking_log (slot_id, event_type, fee) VALUES (%s, %s, %s)",
                        (slot, event, fee)
                    )
                    # 현재 상태 업데이트
                    cursor.execute(
                        "UPDATE slot_status SET is_occupied = %s WHERE slot_id = %s",
                        (1 if slot_state[slot] else 0, slot)
                    )
                    db.commit()
                    cursor.close()
                    db.close()
                    print(f"[SENSOR] 칸 {slot} → {event} / 요금: {fee}원")
                except Exception as e:
                    print(f"[DB ERROR] {e}")
        time.sleep(2)

# ─────────────────────────────
# API 엔드포인트
# ─────────────────────────────

# 메인 페이지
@app.route("/")
def index():
    return render_template("index.html")

# 현재 주차 상태 조회
@app.route("/api/status")
def get_status():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM slot_status")
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify({"status": "ok", "slots": rows})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# 입출차 로그 조회
@app.route("/api/logs")
def get_logs():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM parking_log ORDER BY event_time DESC LIMIT 20"
        )
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify({"status": "ok", "logs": rows})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# 시간대별 통계
@app.route("/api/stats")
def get_stats():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                HOUR(event_time) AS hour,
                COUNT(*) AS count,
                SUM(fee) AS revenue
            FROM parking_log
            WHERE DATE(event_time) = CURDATE()
              AND event_type = 'IN'
            GROUP BY HOUR(event_time)
            ORDER BY hour
        """)
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify({"status": "ok", "stats": rows})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# 차단기 제어
@app.route("/api/gate", methods=["POST"])
def control_gate():
    data = request.get_json()
    action = data.get("action")  # 'OPEN', 'CLOSE', 'INSPECT'

    if action not in ["OPEN", "CLOSE", "INSPECT"]:
        return jsonify({"status": "error", "message": "잘못된 명령"}), 400

    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO gate_log (action, triggered_by) VALUES (%s, %s)",
            (action, "WEB")
        )
        db.commit()
        cursor.close()
        db.close()
        print(f"[GATE] 웹 명령 → {action}")
        return jsonify({"status": "ok", "action": action})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ─────────────────────────────
# 앱 시작
# ─────────────────────────────
if __name__ == "__main__":
    # Mock 센서 스레드 시작
    t = threading.Thread(target=mock_sensor_loop, daemon=True)
    t.start()
    print("Flask 서버 시작 → http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)