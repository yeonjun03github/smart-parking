-- 데이터베이스 선택
USE parking;

-- ─────────────────────────────
-- 테이블 1. 주차칸 현재 상태
-- ─────────────────────────────
CREATE TABLE IF NOT EXISTS slot_status (
    slot_id     VARCHAR(10)  NOT NULL PRIMARY KEY,  -- 'A', 'B'
    is_occupied TINYINT(1)   NOT NULL DEFAULT 0,    -- 0: 공석, 1: 점유
    updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
                             ON UPDATE CURRENT_TIMESTAMP
);

-- 초기 데이터 (A칸, B칸 공석으로 시작)
INSERT INTO slot_status (slot_id, is_occupied) VALUES ('A', 0);
INSERT INTO slot_status (slot_id, is_occupied) VALUES ('B', 0);

-- ─────────────────────────────
-- 테이블 2. 입출차 기록
-- ─────────────────────────────
CREATE TABLE IF NOT EXISTS parking_log (
    id          INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
    slot_id     VARCHAR(10)  NOT NULL,               -- 'A', 'B'
    event_type  VARCHAR(10)  NOT NULL,               -- 'IN', 'OUT'
    event_time  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fee         INT          DEFAULT 0               -- 주차비 (원)
);

-- ─────────────────────────────
-- 테이블 3. 차단기 제어 로그
-- ─────────────────────────────
CREATE TABLE IF NOT EXISTS gate_log (
    id          INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
    action      VARCHAR(20)  NOT NULL,               -- 'OPEN', 'CLOSE', 'INSPECT'
    triggered_by VARCHAR(20) NOT NULL,               -- 'SENSOR', 'WEB'
    action_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);