#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[중간평가용] 빠른 차선 주행  -  4_fast_lane_10lap.py
  ★ 12/7 오후, 체크무늬·O·X 출발선을 고친 뒤 10바퀴 돌렸던 버전 (대비용으로 따로 보관)
    기본값: Straight 40, Curve 24, Steer 15, damping 8, Look top 20 (Max turn·Brake early 없음)
    설정 파일도 따로 씀: fast_lane_10lap_settings.json (다른 버전의 json 과 섞이지 않음)
  (장애물·신호등·주차 없음, YOLO 없음. 트랙을 벗어나지 않고 빨리 도는 것만)

═══════════════════════════════════════════════════════════
3번 / 05_day5_basic 과 무엇이 다른가
═══════════════════════════════════════════════════════════
  1. YOLO 를 안 돌림 → 1.3 FPS 가 아니라 카메라 속도(약 30 FPS)로 판단
  2. 직진/좌/우 3가지 대신 "비례 조향"
       - 경계석(빨강·회색)과 바깥 나무 바닥을 찾아서, 아래에서부터 막히지 않은
         '빈 도로' 쪽의 가운데를 목표로 삼는다 (노란 선 = 빈 도로 끝, 화살표 = 목표)
       - 목표가 화면 가운데에서 떨어진 만큼만 부드럽게 꺾는다 (제자리 회전 없음)
       - U턴·급커브에서 안쪽 도로가 화면 밖으로 나가도, 직선에서 배운 '도로 폭'으로
         가운데를 짐작해서 바깥 벽에 붙지 않고 돈다
       - 그래서 'Turn if L-R diff', 'Center clear %' 같은 값이 필요 없다
  3. 직선은 Straight speed, 많이 꺾을수록 Curve speed 쪽으로 '서서히' 감속 (급제동 없음)
     안쪽 바퀴는 느려지기만 하고 뒤로 돌지 않음 → 실제 차처럼 달리면서 꺾음
  4. 조명에 덜 흔들리게 (RGB 가중치·카메라 밝기 트랙바를 매번 맞출 필요 없음)
       ① 시작할 때(또는 c 키) 카메라를 '도로 밝기 목표값'에 맞춘 뒤 노출·화이트밸런스를 고정
          → 주행 중 카메라가 밝기를 멋대로 바꾸지 않음. 60Hz 형광등 깜빡임도 줄임
          → 다른 코드가 바꿔 둔 카메라 밝기·대비·채도는 공장 기본값으로 되돌림
       ② 매 프레임, 차 바로 앞 검정 도로(하늘색 네모)를 기준 1.0 으로 색·밝기를 다시 맞춤
          → 밝은 방, 어두운 방, 노란 조명에서도 같은 기준으로 판단
       ③ 빨간 경계석 = 색이 진한 빨강 계열 (밝기와 상관없음)
          회색 경계석 = 도로보다 1.4배 이상 밝고 색이 없는 것 (Gray curb x10 road = 14)
          → 멀리 있는 도로가 비스듬히 빛나 보이는 만큼은 줄마다 따로 재서 빼 줌
          트랙 바깥 바닥(회색·나무)도 도로보다 밝아서 경계로 봄
       ④ 도로 위에 그린 것은 벽으로 보지 않음 (2번 화면에 보라색으로 표시)
          - 체크무늬 출발선: 한 줄에서 밝은 칸과 그 양옆 도로 틈의 크기가 비슷하게
            번갈아 나오면 무늬로 봄 (선이 멀든 코앞이든, 칸이 크든 작든 같게 동작)
          - 빨간 O·X: 경계석과 떨어져 있고 둥근 덩어리면 표시로 봄
          - 퍼즐 매트 이음매 같은 가는 선은 지움
          - 그래도 바닥 표시가 차 바로 앞을 가로막으면 그 너머 도로로 '건너뛴다'
            (표시 양옆으로 도로가 보일 때만. 가로로 꽉 막은 것 = 벽은 건너뛰지 않음)
          - 출발선을 본 뒤 3초 동안은 큰 빨간 O·X 도 바닥 표시로 보고,
            그동안은 조금만 꺾으며(최대 35%) 속도를 줄이지 않고 곧장 빠져나간다

═══════════════════════════════════════════════════════════
실행 (라즈베리파이 터미널)
═══════════════════════════════════════════════════════════
  05_day5_basic.py 가 있는 폴더에 이 파일을 넣고:
    cd ~/Desktop/<그 폴더>
    python3 4_fast_lane_10lap.py
  1) 차를 트랙의 검정 도로 위, 정면을 보게 놓고 실행 → 2초쯤 카메라 맞추기(CALIB)
  2) "STOP" 이 뜨면 SPACE → 출발,  다시 SPACE → 정지
  기타:  python3 4_fast_lane_10lap.py --selftest   (라즈봇 없이 판단 로직 점검, 맥에서도 됨)
         python3 4_fast_lane_10lap.py --mock --video 영상.avi   (녹화 영상으로 확인)

═══════════════════════════════════════════════════════════
키 ("Fast Lane" 창을 클릭한 상태에서)
═══════════════════════════════════════════════════════════
  SPACE : 출발 / 정지              c : 카메라 다시 맞추기 (조명이 바뀌었을 때)
  v     : 대시보드 화면 끄기/켜기 (대회 주행 때 끄면 FPS↑, Settings 창은 그대로)
  r     : 카메라 영상 녹화 시작/끝 (recordings/*.avi)
  s     : 스냅샷   w : 설정 저장   ESC / q : 종료 (설정은 자동 저장)

═══════════════════════════════════════════════════════════
튜닝 순서 ("Settings" 창 트랙바, 한 번에 하나씩 조금만)
═══════════════════════════════════════════════════════════
  0) 먼저 4번 화면의 FPS 를 본다. "FPS 8 (cam 30)" 처럼 카메라보다 많이 낮으면
     화면 그리기가 느린 것 → v 키로 대시보드를 끄면 판단이 그만큼 빨라진다
     (주행 중에는 느려지면 자동으로 한 줄만 그린다). 속도는 FPS 를 올린 뒤에 올린다
  1) 커브가 많은 트랙이면 Curve speed 가 가장 중요: Straight speed 와 함께 3~5씩 올려 보며
     한 바퀴씩 시험 (두 값을 같게 하면 감속 없이 일정한 속도로 달림)
  2) 코너에서 바퀴가 연석에 걸릴 때. 카메라는 코너 '안쪽' 연석을 못 본다(차 바로 옆이라 화면 밖).
     그래서 바깥 연석 + 배운 도로 폭으로 안쪽을 짐작한다.
     - 안쪽 연석에 걸림(우회전 때 오른쪽 바퀴, 좌회전 때 왼쪽 바퀴) = 너무 일찍·급하게 꺾음:
       Steer strength 를 낮춤(15→12) → Look ahead top 을 올림(20→25)
     - 바깥 연석에 걸림 = 늦게 꺾음: 위와 반대로 (Look ahead top 낮춤, Steer strength 올림)
       그래도 걸리면 Curve speed 만 낮춤 (Straight speed 는 그대로 둬도 됨)
  3) 직선에서 좌우로 흔들리면  → Steer strength 를 낮추거나 Steer damping 을 올림
  4) 커브를 늦게 꺾으면        → Look ahead top 을 낮춤 (더 멀리 봄)
  5) 2번 화면에서 빨간 경계석이 빨갛게 안 잡히면 Curb color cut 을 낮춤 (도로가 빨갛게 잡히면 올림)
     회색 경계석이 하늘색으로 안 잡히면 Gray curb x10 road 를 낮춤 (도로가 하늘색으로 잡히면 올림)
  값은 종료할 때 fast_lane_10lap_settings.json 에 저장되고 다음 실행 때 그대로 불러온다.
  (처음 값으로 돌리려면 그 json 파일을 지우면 된다)
"""

from __future__ import annotations

import argparse
import json
import os
import struct
import sys
import threading
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(HERE, "fast_lane_10lap_settings.json")
SNAP_DIR = os.path.join(HERE, "snapshots")
REC_DIR = os.path.join(HERE, "recordings")

CAM_W, CAM_H = 320, 240      # 카메라 해상도
PROC_W, PROC_H = 160, 120    # 판단용으로 줄인 크기 (작을수록 빠름)

WIN_DASH = "Fast Lane"
WIN_SET = "Settings"

# ═══════════════════════════════════════════════════════════
# 1. 설정값 (Settings 창 트랙바)  (키, 화면 이름, 기본값, 최대값)
# ═══════════════════════════════════════════════════════════
PARAMS = [
    ("speed_max", "Straight speed (max)", 40, 150),   # 직선 속도 (모터 값 0~255 중)
    ("speed_min", "Curve speed (min)", 24, 150),      # 급커브 속도 (직선 속도와 같게 하면 감속 없음)
    ("steer", "Steer strength", 15, 40),              # 조향 세기 (10 = 보통, 클수록 급하게 꺾음)
    ("damping", "Steer damping", 8, 50),              # 흔들림 억제 (D 제어, /100 초)
    ("smooth", "Steer smooth %", 30, 90),             # 목표값 부드럽게 (클수록 둔함)
    ("look_top", "Look ahead top % (far)", 20, 90),   # 보는 영역 위쪽 (작을수록 멀리 봄 → 커브를 미리 꺾음)
    ("look_bottom", "Look ahead bottom % (near)", 95, 100),  # 보는 영역 아래쪽
    ("color_cut", "Curb color cut %", 25, 90),        # 경계석 색 기준 (작을수록 예민)
    ("gray_mode", "Gray curb 0off 1nearRed 2all", 2, 2),  # 회색 경계석: 2 = 모두 경계 (지금 트랙), 1 = 빨강 옆만
    ("gray_cut", "Gray curb x10 road", 14, 60),       # 회색 = 도로보다 x배 밝음 (14 = 1.4배)
    ("road_target", "Road brightness (c key)", 80, 200),  # 카메라 맞출 때 도로 목표 밝기
    ("pan", "Cam pan deg", 53, 180),                  # 카메라 좌우 (차 정면이 되게. 이 차는 53 이 정면)
    ("tilt", "Cam tilt deg", 10, 110),                # 카메라 상하 (클수록 위를 봄)
    ("screen", "Screen every N frames (0 off)", 2, 10),  # 대시보드 그리는 간격 (0 = 끔, 대회 때 FPS↑)
]

SLOW_DEADZONE = 0.15    # 이만큼 덜 꺾을 때(직선의 작은 보정)는 감속하지 않음 → 직선은 끝까지 Straight speed
SLOW_FULL = 1.0         # 이만큼 꺾으면 Curve speed 까지 감속
SLOW_AHEAD = (0.85, 0.25)  # 정면이 이 깊이(보는 영역의 몇 배)보다 가까이 막히기 시작하면 감속 → 이 깊이면 Curve speed
TURN_MAX = 1.0          # 좌우 바퀴 차이 한계: 1.0 = 안쪽 바퀴가 0 까지만 느려짐 (뒤로 돌지 않음)
SPEED_DOWN_S = 0.1      # 속도를 줄일 때 걸리는 시간(초) → 급제동 없이 부드럽게
SPEED_UP_S = 0.3        # 커브를 빠져나와 속도를 다시 올릴 때 걸리는 시간(초)
BLOCK_DEPTH = 0.15      # 모든 방향이 이보다 가까이 막히면 'BLOCKED'
BLOCK_STOP_S = 1.5      # BLOCKED 가 이 시간 넘게 계속되면 정지 + 삐삐삐
START_RAMP_S = 0.6      # 출발할 때 이 시간 동안 천천히 속도를 올림
LAUNCH_S = 1.0          # 출발 직후 이 시간 동안은 출발선(체크무늬·O·X) 위로 보고 거의 직진으로 빠져나감
LAUNCH_TURN = 0.35      # 그동안 허용하는 조향 (1.0 = 최대)
SLOW_DRAW_MS = 25.0     # 화면 한 장 그리는 데 이보다 오래 걸리면 주행 중에는 한 줄만 그림
SPLIT_ROW_W = 0.3        # 빈 도로가 여러 토막인 줄(O·X·체크무늬)의 무게 (보통 줄 = 1)

# LED 바 색 번호 (3번 코드와 같음: 0 빨강, 1 초록, 2 파랑, 3 노랑)
LED_RED, LED_GREEN, LED_BLUE, LED_YELLOW = 0, 1, 2, 3
BEEP_GO = [(1, 0.08)]
BEEP_BLOCKED = [(1, 0.15), (0, 0.1), (1, 0.15), (0, 0.1), (1, 0.15)]


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        print(f"[SET] 저장된 설정 불러옴: {SETTINGS_FILE}")
        return data
    except FileNotFoundError:
        return {}
    except Exception as e:  # 파일이 깨졌으면 기본값 사용
        print(f"[SET] 설정 파일을 못 읽음 ({e}) → 기본값 사용")
        return {}


def save_settings(values):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(values, f, indent=2)
        print(f"[SET] 설정 저장: {SETTINGS_FILE}")
    except Exception as e:
        print(f"[SET] 설정 저장 실패: {e}")


class SettingsPanel:
    """OpenCV 트랙바 창 (3번 코드의 settings_panel 과 같은 방식)"""

    def __init__(self, items, saved):
        cv2.namedWindow(WIN_SET, cv2.WINDOW_NORMAL)
        self.items = {}
        for key, label, default, maximum in items:
            value = int(max(0, min(int(saved.get(key, default)), maximum)))
            cv2.createTrackbar(label, WIN_SET, value, maximum, lambda _v: None)
            self.items[key] = label
        cv2.resizeWindow(WIN_SET, 520, 40 * len(items) + 40)   # 트랙바가 다 보이게

    def all(self):
        return {k: cv2.getTrackbarPos(label, WIN_SET) for k, label in self.items.items()}

    def set(self, key, value):
        cv2.setTrackbarPos(self.items[key], WIN_SET, int(value))


class FixedPanel:
    """화면 없이 실행할 때 (--no-show): 저장된 값/기본값 그대로"""

    def __init__(self, items, saved):
        self.values = {k: int(saved.get(k, d)) for k, _l, d, _m in items}

    def all(self):
        return dict(self.values)

    def set(self, key, value):
        self.values[key] = int(value)


# ═══════════════════════════════════════════════════════════
# 2. 라즈봇 (모터 · 서보 · LED · 부저)
# ═══════════════════════════════════════════════════════════
class MockBot:
    def Ctrl_Muto(self, i, s): pass
    def Ctrl_Servo(self, i, a): pass
    def Ctrl_BEEP_Switch(self, s): pass
    def Ctrl_WQ2812_ALL(self, s, c): pass


def open_bot(mock):
    if mock:
        print("[BOT] --mock: 모터 없이 실행")
        return MockBot()
    for path in (HERE, os.path.join(HERE, "..", "lib", "raspbot"), os.path.join(HERE, "lib", "raspbot"),
                 os.path.expanduser("~/lib/raspbot"), os.path.expanduser("~/Desktop/lib/raspbot")):
        if os.path.isfile(os.path.join(path, "Raspbot_Lib.py")) and path not in sys.path:
            sys.path.append(path)
    try:
        from Raspbot_Lib import Raspbot
    except ImportError:
        sys.exit("[ERROR] Raspbot_Lib 을 못 찾음 → 05_day5_basic.py 가 있는 폴더에 이 파일을 넣고 실행하세요")
    bot = Raspbot()
    print("[BOT] Raspbot 연결")
    return bot


class Car:
    """모터 0,1 = 왼쪽 앞/뒤, 2,3 = 오른쪽 앞/뒤 (0번 수동조종 코드와 같음)
    I2C 명령은 값이 바뀔 때만 보냄 (루프를 느리게 하지 않도록)"""

    def __init__(self, bot):
        self.bot = bot
        self.last = None
        self.led = "unset"
        self.led_t = 0.0
        self.servo_last = None
        self.beep_steps, self.beep_until = [], 0.0

    def wheels(self, left, right):
        l, r = int(np.clip(round(left), -255, 255)), int(np.clip(round(right), -255, 255))
        cmd = (l, l, r, r)
        if cmd == self.last:
            return
        try:
            for i, s in enumerate(cmd):
                self.bot.Ctrl_Muto(i, s)
            self.last = cmd
        except Exception as e:
            print(f"[BOT] 모터 명령 실패: {e}")
            self.last = None

    def stop(self):
        self.wheels(0, 0)

    def servo(self, pan, tilt):
        s = (int(pan), int(min(tilt, 110)))
        if s == self.servo_last:
            return
        try:
            self.bot.Ctrl_Servo(1, s[0])
            self.bot.Ctrl_Servo(2, s[1])
            self.servo_last = s
        except Exception as e:
            print(f"[BOT] 서보 명령 실패: {e}")

    def led_color(self, color, now=None):
        if color == self.led:
            return
        if now is not None and now - self.led_t < 0.3:    # 너무 자주 바꾸지 않음
            return
        try:
            self.bot.Ctrl_WQ2812_ALL(0 if color is None else 1, 0 if color is None else color)
            self.led, self.led_t = color, (now or 0.0)
        except Exception:
            pass

    def beep(self, pattern):
        """부저 패턴을 루프마다 진행 (sleep 없음 → 주행이 멈추지 않음)"""
        self.beep_steps = list(pattern) + [(0, 0.0)]
        self.beep_until = 0.0
        self.tick(time.time())

    def tick(self, now):
        while self.beep_steps and now >= self.beep_until:
            on, dur = self.beep_steps.pop(0)
            try:
                self.bot.Ctrl_BEEP_Switch(on)
            except Exception:
                pass
            self.beep_until = now + dur

    def shutdown(self):
        for fn in (lambda: [self.bot.Ctrl_Muto(i, 0) for i in range(4)],
                   lambda: self.bot.Ctrl_BEEP_Switch(0),
                   lambda: self.bot.Ctrl_WQ2812_ALL(0, 0)):
            try:
                fn()
            except Exception:
                pass


# ═══════════════════════════════════════════════════════════
# 3. 카메라 (최신 프레임만 쓰는 읽기 스레드 → 지연 최소)
# ═══════════════════════════════════════════════════════════
class Camera:
    def __init__(self, src):
        self.is_file = isinstance(src, str)
        cap = None
        if not self.is_file and sys.platform.startswith("linux"):
            cap = cv2.VideoCapture(src, cv2.CAP_V4L2)
            if not cap.isOpened():
                cap = None
        self.cap = cap if cap is not None else cv2.VideoCapture(src)
        if not self.is_file:
            # MJPG 로 받으면 USB 대역폭이 줄어 30fps 가 잘 나옴 (안 되면 그대로 둠)
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        ok, frame = self.cap.read()
        if not ok or frame is None:
            raise RuntimeError(f"카메라/영상에서 프레임을 못 읽음: {src}")
        self.frame, self.id, self.t = self._fit(frame), 1, time.time()
        self.ended = False
        self.fps = 0.0                 # 카메라가 실제로 주는 장면 수 (화면 그리기와 무관)
        self._n, self._t0 = 0, time.time()
        self.cond = threading.Condition()
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        print(f"[CAM] {frame.shape[1]}x{frame.shape[0]} → 판단은 {PROC_W}x{PROC_H}")

    @staticmethod
    def _fit(frame):
        if frame.shape[1] != CAM_W or frame.shape[0] != CAM_H:
            frame = cv2.resize(frame, (CAM_W, CAM_H), interpolation=cv2.INTER_AREA)
        return frame

    def _loop(self):
        fails = 0
        while self.running:
            ok, frame = self.cap.read()
            if not ok or frame is None:
                fails += 1
                if self.is_file or fails > 100:
                    self.ended = True
                    with self.cond:
                        self.cond.notify_all()
                    return
                time.sleep(0.01)
                continue
            fails = 0
            with self.cond:
                self.frame, self.id, self.t = self._fit(frame), self.id + 1, time.time()
                self._n += 1
                if self.t - self._t0 >= 1.0:
                    self.fps, self._n, self._t0 = self._n / (self.t - self._t0), 0, self.t
                self.cond.notify_all()
            if self.is_file:
                time.sleep(1 / 30)   # 영상 파일은 실제 속도로 재생

    def read(self, last_id, timeout=0.5):
        """last_id 보다 새 프레임이 올 때까지 기다림"""
        with self.cond:
            if self.id == last_id and not self.ended:
                self.cond.wait(timeout)
            return self.id, self.frame, self.t

    def release(self):
        self.running = False
        self.thread.join(timeout=1.0)
        self.cap.release()


FLICKER = 83   # 노출 단위 100us -> 83 = 8.3ms (60Hz 조명 깜빡임 한 번)


class V4L2Control:
    """USB 카메라 설정을 리눅스 V4L2 로 직접 읽고 씀 (추가 설치 필요 없음).
    노출(exposure) · 화이트밸런스 · 게인 · 밝기 등의 '공장 기본값'도 읽을 수 있다."""

    QUERYCTRL, G_CTRL, S_CTRL = 0xC0445624, 0xC008561B, 0xC008561C
    IDS = {"brightness": 0x00980900, "contrast": 0x00980901, "saturation": 0x00980902,
           "hue": 0x00980903, "awb": 0x0098090C, "gamma": 0x00980910, "gain": 0x00980913,
           "power_line": 0x00980918, "wb_temp": 0x0098091A, "sharpness": 0x0098091B,
           "backlight": 0x0098091C, "ae": 0x009A0901, "exposure": 0x009A0902,
           "ae_priority": 0x009A0903}
    QFMT = "<II32siiiiI2I"

    @classmethod
    def open(cls, index):
        if not sys.platform.startswith("linux"):
            return None
        try:
            ctl = cls(f"/dev/video{index}")
        except Exception as e:
            print(f"[CAM] 카메라 설정 불가 ({e}) → 화면 보정만 사용")
            return None
        print(f"[CAM] 설정 가능한 항목: {', '.join(sorted(ctl.info))}")
        return ctl

    def __init__(self, dev):
        import fcntl
        self.fcntl = fcntl
        self.fd = os.open(dev, os.O_RDWR)
        self.info = {}
        for name, cid in self.IDS.items():
            q = self._query(cid)
            if q:
                self.info[name] = q
        self.text = "auto"

    def _query(self, cid):
        buf = struct.pack(self.QFMT, cid, 0, b"", 0, 0, 0, 0, 0, 0, 0)
        try:
            out = self.fcntl.ioctl(self.fd, self.QUERYCTRL, buf)
        except OSError:
            return None
        _id, _typ, _name, mn, mx, _step, default, flags, _r0, _r1 = struct.unpack(self.QFMT, out)
        if flags & 0x0001:   # 사용 불가 항목
            return None
        return {"min": mn, "max": mx, "default": default}

    def get(self, name):
        if name not in self.info:
            return None
        try:
            out = self.fcntl.ioctl(self.fd, self.G_CTRL, struct.pack("<Ii", self.IDS[name], 0))
        except OSError:
            return None
        return struct.unpack("<Ii", out)[1]

    def set(self, name, value):
        q = self.info.get(name)
        if not q:
            return False
        value = int(max(q["min"], min(q["max"], value)))
        try:
            self.fcntl.ioctl(self.fd, self.S_CTRL, struct.pack("<Ii", self.IDS[name], value))
            return True
        except OSError:
            return False

    def reset_and_auto(self):
        """다른 코드가 바꿔 둔 밝기/대비/채도 등 → 공장 기본값, 노출·WB 는 자동으로"""
        for n in ("brightness", "contrast", "saturation", "hue", "gamma", "gain", "sharpness", "backlight"):
            if n in self.info:
                self.set(n, self.info[n]["default"])
        if self.info.get("power_line", {}).get("max", 0) >= 2:
            self.set("power_line", 2)     # 한국 전기 60Hz → 형광등 깜빡임 줄무늬 방지
        self.set("ae_priority", 0)        # 어두워도 30fps 유지
        if not self.set("ae", 3):         # 3 = 자동 (대부분의 USB 카메라)
            self.set("ae", 0)
        self.set("awb", 1)
        self.text = "auto"

    def lock_white_balance(self):
        temp = self.get("wb_temp")
        if self.set("awb", 0) and temp:
            self.set("wb_temp", temp)
        return temp

    def exposure_range(self):
        q = self.info["exposure"]
        return max(q["min"], 1), max(q["min"], 1, min(q["max"], 330))   # 330 = 33ms (30fps 유지)

    def start_manual_exposure(self):
        if "exposure" not in self.info:
            return None
        current = self.get("exposure")
        if not self.set("ae", 1):         # 1 = 수동
            return None
        if not current or current <= 0:
            current = self.info["exposure"]["default"]
        return self.set_exposure(current)

    def set_exposure(self, value):
        lo, hi = self.exposure_range()
        value = max(lo, min(hi, value))
        if hi >= FLICKER:                 # 12/7: 형광등(60Hz) 줄무늬 방지 → 노출을 8.3ms 배수로만
            value = max(FLICKER, round(value / FLICKER) * FLICKER)
        value = int(round(min(hi, value)))
        self.set("exposure", value)
        return value

    def step_gain(self, up):
        """게인(감도)을 한 단계 올리거나 내림. 더 못 움직이면 False"""
        q = self.info.get("gain")
        if not q:
            return False
        g = self.get("gain")
        g = q["default"] if g is None else g
        step = max(1, (q["max"] - q["min"]) // 8)
        new = min(q["max"], g + step) if up else max(q["min"], g - step)
        if new == g:
            return False
        return self.set("gain", new)

    def close(self):
        try:
            os.close(self.fd)
        except Exception:
            pass


CLIP_Y = 205.0      # 도로가 이보다 밝으면 흰색으로 뭉개져서(포화) 판단이 어려움


def calibrate_camera(ctl, road, target_fn):
    """카메라 맞추기. 프레임마다 한 단계씩 진행하는 generator (yield = 화면에 보일 진행 상황).
      ① 공장 기본값 + 자동 노출/WB 로 1.5초 → ② WB 고정
      ③ 수동 노출로 바꾸고, 도로(하늘색 네모) 밝기가 목표값이 되게 노출·게인을 맞춘 뒤 고정

    노출은 형광등(60Hz) 줄무늬가 안 생기게 8.3ms 단위로만 쓴다. 방이 아주 밝으면 그 최소
    노출로도 화면이 너무 밝아지는데, 그때는 게인(감도)을 내려 보고, 그래도 밝으면 자동 노출로
    되돌린다. (자동이어도 괜찮다: 판단은 매 프레임 도로 밝기를 1.0 으로 다시 맞추기 때문)"""
    if ctl is None:
        t0 = time.time()
        while time.time() - t0 < 0.5:
            yield "no camera control -> screen correction only"
        return

    def to_auto(reason):
        if not ctl.set("ae", 3):
            ctl.set("ae", 0)
        ctl.text = f"exposure AUTO ({reason})"
        print(f"[CAM] {ctl.text}")

    ctl.reset_and_auto()
    t0 = time.time()
    while time.time() - t0 < 1.5:
        yield "1/3 auto exposure ..."
    temp = ctl.lock_white_balance()
    exp = ctl.start_manual_exposure()
    if exp is None:
        ctl.text = "exposure AUTO (this camera cannot lock)"
        yield ctl.text
        return
    target = float(target_fn())
    measured = False
    for _ in range(12):
        t0 = time.time()
        while time.time() - t0 < 0.3:
            yield f"2/3 exposure {exp}: road {road.raw_y:.0f} -> {target:.0f}"
        y = road.raw_y
        if y <= 1 or not road.raw_plain:     # 하늘색 네모가 도로가 아님 (출발선·경계석 위 등)
            continue
        measured = True
        if abs(y - target) <= 0.1 * target:
            break
        new = ctl.set_exposure(exp * (target / y) ** 0.9)
        if new == exp:                       # 노출을 더 못 바꿈 → 게인(감도)으로
            if ctl.step_gain(up=y < target):
                continue
            break
        exp = new
    if not measured:                         # 도로를 못 봤으면 자동으로 되돌림
        to_auto("blue box is not plain road")
        print("[CAM] -> 차를 검정 도로 위에 놓고 c 키 (출발선·경계석 위에서는 안 됨)")
        yield ctl.text
        return
    if road.raw_y > CLIP_Y:                  # 방이 밝아 줄무늬 없이는 더 못 낮춤 → 자동
        to_auto(f"room too bright to lock (road {road.raw_y:.0f})")
        yield ctl.text
        return
    ctl.text = f"exposure LOCK {exp}  WB LOCK {temp if temp else '-'}  gain {ctl.get('gain')}"
    if road.raw_y > 1.5 * target:
        ctl.text += f"  bright {road.raw_y:.0f}"
    print(f"[CAM] {ctl.text}  road {road.raw_y:.0f} (target {target:.0f})")
    yield "3/3 done"


# ═══════════════════════════════════════════════════════════
# 4. 영상 판단 (조명 보정 → 경계석 마스크 → 빈 도로 → 목표 방향)
# ═══════════════════════════════════════════════════════════
K2 = np.ones((2, 2), np.uint8)
K3 = np.ones((3, 3), np.uint8)
K5 = np.ones((5, 5), np.uint8)


CHECKER_RATIO = 3.5      # 체크무늬: 밝은 칸과 양옆 도로 틈의 크기가 이 배수 안으로 비슷해야 함
CHECKER_WIDE = 0.45      # 체크무늬 한 칸의 최대 너비 (화면 폭의 몇 배)
CHECKER_SEEN = 0.01      # 이만큼(보는 영역의 몇 배) 지워지면 '출발선을 봤다'고 본다
START_ZONE_S = 3.0       # 출발선을 본 뒤 이 시간 동안은 큰 빨간 O·X 도 바닥 표시로 본다


def remove_checker(gray, colored):
    """체크무늬 출발선 지우기 (줄 단위).
    한 줄에서 '밝은 칸 - 도로 틈 - 밝은 칸' 이 비슷한 크기로 번갈아 나오면 바닥에 그린 무늬로 본다.
      - 칸과 양옆 틈의 크기가 3.5배 안으로 비슷해야 함
        (경계석은 한쪽이 도로, 반대쪽이 밝은 바깥 바닥이라 '틈'이 없거나 크기가 전혀 다르다.
         얇은 칸막이도 양옆 차로가 칸막이보다 훨씬 넓어서 지워지지 않는다)
      - 줄의 맨 왼쪽·맨 오른쪽 밝은 칸은 경계석일 수 있으니 건드리지 않음
      - 틈에 빨간색이 있으면(경계석 윗면) 무늬가 아님
    차가 출발선 위에 올라서서 칸이 크게 보일 때도 '크기 비교'라서 그대로 통한다."""
    rw = gray.shape[1]
    d = np.diff(np.pad(gray.astype(np.int8), ((0, 0), (1, 1))), axis=1)   # +1 = 칸 시작, -1 = 칸 끝
    rows = np.flatnonzero((d == 1).sum(axis=1) >= 3)     # 밝은 칸이 3개 이상인 줄만
    if len(rows) == 0:
        return gray
    out = gray.copy()
    wide = CHECKER_WIDE * rw
    for r in rows:
        st, en = np.flatnonzero(d[r] == 1), np.flatnonzero(d[r] == -1)
        for i in range(1, len(st) - 1):                  # 양옆에 틈이 있는 칸만
            w = float(en[i] - st[i])
            gl, gr = float(st[i] - en[i - 1]), float(st[i + 1] - en[i])
            if w > wide:
                continue
            if max(w, gl, gr) > CHECKER_RATIO * max(min(w, gl, gr), 1.0):
                continue
            if colored[r, en[i - 1]:st[i]].any() or colored[r, en[i]:st[i + 1]].any():
                continue
            out[r, st[i]:en[i]] = False
    return out


def remove_marks(boundary, start_zone=False):
    """도로 위에 따로 떨어진 덩어리 = 바닥에 그린 표시(빨간 O·X, 남은 체크무늬 칸) → 경계에서 뺌.
    조건: 왼쪽·오른쪽·위쪽 가장자리에 안 닿음 + 너무 크지 않음 +
          (길쭉하지 않음 또는 아래 가장자리에 걸쳐 잘린 덩어리 = 차 밑으로 지나가는 중인 O·X).
    경계석은 길게 이어지거나 화면 가장자리에 닿아서 남는다.

    start_zone = 방금 체크무늬 출발선을 본 상태. 그때만, 옆 가장자리에 걸친 큰 O·X 도
    (길쭉하지 않고 위쪽 가장자리에 안 닿으면) 표시로 본다. 큰 빨간 표시는 출발선 구간에만
    있고, 평소 주행에서 가장자리에 걸친 빨간 덩어리는 경계석이기 때문이다.
    6칸 미만 점(잡음)도 지움. 돌려줌: (남은 경계, 지운 표시)"""
    rh, rw = boundary.shape
    num, lab, stats, _c = cv2.connectedComponentsWithStats(boundary, connectivity=4)
    drop = np.zeros(num, bool)
    marks = np.zeros(num, bool)
    for i in range(1, num):
        x, y, w, h, area = stats[i]
        if area < 6:
            drop[i] = True
            continue
        side = int(x <= 0) + int(x + w >= rw)
        if y <= 0 or area > 0.18 * rh * rw or side >= 2 or (side and not start_zone):
            continue
        if y + h >= rh:                                    # 화면 아래에 걸쳐 잘린 덩어리
            if start_zone or (not side and h <= 0.6 * rh):  # (옆 가장자리까지 닿으면 커브 안쪽 경계석일 수 있음)
                drop[i] = marks[i] = True
            continue
        m = cv2.moments((lab[y:y + h, x:x + w] == i).astype(np.uint8), binaryImage=True)
        cov = np.array([[m["mu20"], m["mu11"]], [m["mu11"], m["mu02"]]]) / max(m["m00"], 1.0)
        ev = np.linalg.eigvalsh(cov)
        if np.sqrt(max(ev[1], 1e-6) / max(ev[0], 0.25)) <= 3.0:        # 길쭉하지 않음
            drop[i] = marks[i] = True
    return (~drop[lab] & (lab > 0)).astype(np.uint8), marks[lab]


# 바닥 표시 건너뛰기 (출발선 체크무늬·O·X 가 차 바로 앞을 가로막았을 때)
BRIDGE_MAX = 6           # 한 화면에서 건너뛰는 횟수
BRIDGE_GAP = 0.75        # 가까울수록 두꺼운 표시도 건너뜀 (아래로 내려온 줄 수 x 이 값)
BRIDGE_THIN = 0.08       # 멀리 있어도 이만큼(보는 영역 높이의 몇 배)은 건너뜀
BRIDGE_WIDE = 0.45       # 표시 너머 도로가 막힌 곳 폭의 몇 배 이상이어야 함
BRIDGE_NEAR = 0.35       # 막힌 곳이 이보다 가까울(화면 아래쪽일) 때만 건너뜀
BRIDGE_BESIDE = 0.12     # 표시 옆으로는 도로가 보여야 함 (화면 폭의 몇 배) - 벽은 가로로 꽉 막음


def road_region(free):
    """차가 달리는 도로 = 맨 아래 가운데에 닿는 가장 큰 '빈 칸' 덩어리.
    (O 표시 안쪽 같은 작은 빈 칸에 갇히지 않게 가운데 절반부터 찾는다)"""
    rh, rw = free.shape
    num, lab = cv2.connectedComponents(free, connectivity=4)
    if num <= 1:
        return np.zeros((rh, rw), bool)
    areas = np.bincount(lab.ravel(), minlength=num)
    bottom = max(rh - 3, 0)
    for ids in (np.unique(lab[bottom:, int(rw * 0.25):int(rw * 0.75) + 1]),
                np.unique(lab[bottom:]),
                np.unique(lab[rh // 2:])):
        ids = ids[ids > 0]
        if len(ids):
            return lab == ids[np.argmax(areas[ids])]
    return np.zeros((rh, rw), bool)


def top_walls(boundary):
    """보는 영역의 맨 윗줄까지 이어진 경계 = 바깥 바닥·경계석처럼 '진짜 벽'.
    바닥에 그린 표시는 도로 한가운데에 떨어져 있어서 여기에 안 들어온다."""
    num, lab = cv2.connectedComponents(boundary, connectivity=4)
    ids = np.unique(lab[0])
    ids = ids[ids > 0]
    return np.isin(lab, ids) if len(ids) else np.zeros(boundary.shape, bool)


def open_marks(free, wall=None):
    """차 앞 도로가 '가로로 막혔는데 그 너머에 바로 다시 넓은 도로가 이어지는' 경우,
    막은 것은 바닥에 그린 줄(출발선 체크무늬·O·X)로 보고 건너뛴다.

    진짜 벽(경계석)은 너머가 밝은 바깥 바닥이라 '넓은 도로'가 없어서 건너뛰지 않는다.
    멀리 있는 경계석 너머로 다른 차로가 보이는 경우까지 넘어가지 않도록
      ① 막힌 곳이 가까울 때만 (BRIDGE_NEAR)
      ② 가까운 것은 두껍게 보이므로, 아래쪽일수록 두꺼운 것까지 건너뜀 (BRIDGE_GAP)
      ③ 막힌 폭 안에서, 건너편에 도로가 있는 세로줄로만
      ④ 화면 위쪽까지 이어진 '진짜 벽'(wall) 은 건너뛰지 않음
    건너뛴다. 돌려줌: (빈 도로 덩어리, 건너뛴 바닥 표시)"""
    rh, rw = free.shape
    work = free.copy()
    region = road_region(work)
    bridged = np.zeros((rh, rw), bool)
    for _ in range(BRIDGE_MAX):
        rows = np.flatnonzero(region.any(axis=1))
        if not len(rows):
            break
        top = int(rows[0])
        if top <= 0 or top < BRIDGE_NEAR * rh:       # 멀리까지 뚫려 있으면 그냥 간다
            break
        cols = np.flatnonzero(region[top])
        c0, c1 = int(cols[0]), int(cols[-1])
        width = c1 - c0 + 1
        need = max(5.0, BRIDGE_WIDE * width)
        gap = int(BRIDGE_THIN * rh + BRIDGE_GAP * (top - BRIDGE_NEAR * rh))
        hit = None
        for r in range(top - 1, max(-1, top - 1 - gap) - 1, -1):
            if free[r, c0:c1 + 1].sum() >= need:     # 그 줄에 도로가 충분히 넓게 있음
                hit = r
                break
        if hit is None:
            break
        lanes = free[hit, c0:c1 + 1] > 0             # 건너편 도로가 있는 칸만 세로로 뚫음
        band = np.zeros((rh, rw), bool)
        band[hit:top, c0:c1 + 1] = lanes[None, :]
        band &= free == 0
        if wall is not None and (band & wall).sum() > 0.1 * max(band.sum(), 1):
            break                                    # 벽이 섞여 있으면 건너뛰지 않음
        beside = (free[hit:top].sum(axis=1) >= BRIDGE_BESIDE * rw).mean()
        if beside < 0.5:                             # 화면을 가로로 꽉 막은 것 = 벽 (표시는 옆에 도로가 보임)
            break
        bridged |= band
        work[band] = 1
        region = road_region(work)
    return region, bridged


class RoadRef:
    """차 바로 앞(보는 영역 아래 가운데) 회색 도로의 색 = 기준 1.0
    천천히 따라가며(평균) 갱신하고, 빨간·회색 경계석처럼 도로가 아닌 게 들어오면 갱신하지 않음"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.bgr = None
        self.ok = False
        self.bad_since = None
        self.raw_y = 0.0
        self.raw_ok = False
        self.raw_plain = False   # 색이 없고 얼룩덜룩하지 않음 (카메라 맞출 때 쓰는 느슨한 조건)
        self.rows = None        # 줄마다 도로 밝기 (멀리 있는 도로가 더 밝게 보이는 만큼)
        self.wfit = None        # 줄마다 도로 폭(픽셀) = a + b x 줄번호 (직선에서 배움)
        self.full = None        # 줄마다 '직선에서 빈 도로가 화면 폭을 꽉 채운' 정도 0~1 (벽이 안 보일 만큼 도로가 넓음)
        self.checker_t = -99.0  # 체크무늬 출발선을 마지막으로 본 시각 (그 뒤 잠깐은 O·X 도 표시로 봄)

    def update(self, patch, now, dark=None):
        """patch = 하늘색 네모 안. dark = (어두운 쪽 상한, 어두운 칸들의 중앙값) = 화면에서 검정 도로로 보이는 밝기"""
        px = patch.reshape(-1, 3)
        med = np.median(px, axis=0)                       # B, G, R
        y = float(med.mean())
        self.raw_y = y
        homo = float(px.mean(axis=1).std()) / (y + 1e-3) < 0.35   # 얼룩덜룩하지 않음
        sat = float(med.max() - med.min()) / (float(med.max()) + 1e-3)
        # 검정 도로 = 화면에서 어두운 쪽 + 어두운 칸 대부분과 같은 밝기
        # (출발선 흰 칸·회색 바닥은 너무 밝고, 체크무늬 검정 칸 하나는 도로보다 어두울 수 있음)
        dark_ok = dark is None or (y <= dark[0] and abs(y - dark[1]) <= 0.35 * dark[1] + 3)
        self.raw_ok = homo and sat < 0.5 and dark_ok      # 체크무늬·경계석이 아닌 '그냥 도로'로 보임
        # 카메라 맞출 때(c 키)는 조금 느슨하게 본다: 매트 이음매·얼룩이 있어도, 밝은 매트여도 받아 줌
        self.raw_plain = sat < 0.5 and float(px.mean(axis=1).std()) / (y + 1e-3) < 0.45
        if self.bgr is None:
            if self.raw_ok and y > 8:                     # 출발선·커브 위에서 시작한 게 아니면 바로 기준
                self.bgr = med.copy()
                self.ok = True
            return
        chroma, ref_chroma = med / (med.sum() + 1e-3), self.bgr / (self.bgr.sum() + 1e-3)
        ratio = y / (float(self.bgr.mean()) + 1e-3)
        if (homo and 0.6 < ratio < 1.6 and float(np.abs(chroma - ref_chroma).max()) < 0.05
                and (dark is None or y <= dark[0])):
            self.bgr = 0.92 * self.bgr + 0.08 * med
            self.ok, self.bad_since = True, None
            return
        self.ok = False
        if self.bad_since is None:
            self.bad_since = now
        elif now - self.bad_since > 3.0 and self.raw_ok and y > 8 and sat < 0.4 and 0.25 < ratio < 4.0:
            self.bgr, self.bad_since = med.copy(), None    # 3초 넘게 다르면 조명이 바뀐 것으로 인정

    def update_rows(self, lum, region, base):
        """이번 화면의 빈 도로에서 줄마다 도로 밝기(중앙값)를 재 둠 → 다음 화면의 회색 기준에 더함
        (회색 기준보다 밝은 칸은 빼고 잼 → 경계석이 섞여도 기준이 따라 올라가지 않음)"""
        rh = lum.shape[0]
        ok = region & (lum < base)
        cnt = ok.sum(axis=1)
        idx = np.flatnonzero(cnt >= 6)
        if len(idx) < 3:
            return
        prof = np.array([np.median(lum[r][ok[r]]) for r in idx], np.float32)
        prof = np.clip(np.interp(np.arange(rh), idx, prof), 0.8, 1.6).astype(np.float32)
        if self.rows is None or len(self.rows) != rh:
            self.rows = prof
        else:
            self.rows = 0.7 * self.rows + 0.3 * prof

    def update_width(self, rows_abs, widths, err, rh):
        """직선을 달릴 때 양쪽 경계가 다 보이는 줄들로 '줄마다 도로 폭'을 배움"""
        if abs(err) > 0.2 or len(rows_abs) < 8 or rows_abs.max() - rows_abs.min() < 0.1 * rh:
            return
        b, a = np.polyfit(rows_abs.astype(np.float32), widths.astype(np.float32), 1)
        if b <= 0:                                        # 가까울수록(아래) 넓어야 정상
            return
        fit = np.array([a, b], np.float32)
        self.wfit = fit if self.wfit is None else 0.9 * self.wfit + 0.1 * fit

    def update_full(self, rows_abs, full, err, h):
        """직선을 달릴 때 빈 도로가 화면 폭을 꽉 채운 줄 = 그 줄에선 도로가 화면보다 넓음
        (카메라가 숙여져서 양옆 벽이 안 보이는 경우. 커브에서 '도로 폭 ≥ 화면 폭'으로 씀)"""
        if abs(err) > 0.2 or not len(rows_abs):
            return
        if self.full is None or len(self.full) != h:
            self.full = np.zeros(h, np.float32)
        self.full[rows_abs] = 0.9 * self.full[rows_abs] + 0.1 * full.astype(np.float32)

    def width(self, rows_abs, rw):
        """줄마다 도로 폭(픽셀). 배운 폭과 '화면보다 넓음(벽이 안 보였던 줄)' 중 큰 값. 아무것도 모르면 None"""
        w = None if self.wfit is None else self.wfit[0] + self.wfit[1] * rows_abs
        if self.full is not None:
            lb = np.where(self.full[rows_abs] > 0.5, float(rw), 0.0)
            w = lb if w is None else np.maximum(w, lb)
        return w

    def scale(self):
        """도로가 (1,1,1)이 되도록 곱할 값 (B,G,R). 도로 기준 화이트밸런스 + 밝기 맞춤"""
        return None if self.bgr is None else self.scale_of(self.bgr)

    @staticmethod
    def scale_of(bgr):
        y = float(np.mean(bgr))
        wb = np.clip(y / np.maximum(bgr, 1.0), 0.6, 1.6)
        return (wb / max(y, 1.0)).astype(np.float32)


class Vision:
    """한 프레임 판단 결과 (화면 그리기에도 사용)"""
    pass


def look_rows(p, h):
    top = int(h * min(p["look_top"], 90) / 100)
    bot = int(h * max(p["look_bottom"], 10) / 100)
    bot = min(max(bot, 1), h)
    if bot - top < int(h * 0.1):
        top = max(0, bot - int(h * 0.1))
    return top, bot


def analyze(frame, p, road, now):
    v = Vision()
    small = cv2.resize(frame, (PROC_W, PROC_H), interpolation=cv2.INTER_AREA)
    top, bot = look_rows(p, PROC_H)
    roi = small[top:bot].astype(np.float32)
    rh, rw = roi.shape[:2]

    # ① 도로 기준 (보는 영역 아래쪽 1/5, 가운데 30%)
    ph = max(3, rh // 5)
    px0, px1 = int(rw * 0.35), int(rw * 0.65)
    sub = roi[::2, ::2]
    lum_s = sub.mean(axis=2)
    p30, p80 = np.percentile(lum_s, (30, 80))
    dark_max = max(0.6 * float(p80), 1.15 * float(p30) + 3.0)   # 이보다 어두우면 검정 도로 후보
    dkm = lum_s <= dark_max
    road.update(roi[rh - ph:, px0:px1], now, (dark_max, float(np.median(lum_s[dkm]))) if dkm.any() else None)
    scale = road.scale()
    if scale is None:                        # 아직 기준이 없으면(출발선 위 등) 화면의 어두운 칸들 색으로 임시 보정
        scale = RoadRef.scale_of(np.median(sub[dkm], axis=0) if dkm.any() else roi.reshape(-1, 3).mean(axis=0))
    n = roi * scale                          # 회색 도로 ≈ 1.0, 2.0 = 도로보다 2배 밝음

    # ② 경계석 마스크
    mx, mn = n.max(axis=2), n.min(axis=2)
    sat = (mx - mn) / (mx + 1e-3)            # 색이 진한 정도 (밝기와 무관)
    warm = n[:, :, 2] >= 0.9 * mx            # 빨강·주황·분홍·나무색 계열 (R 이 가장 큼)
    colored = (sat > p["color_cut"] / 100.0) & (mx > 0.6) & warm
    # 회색 경계석·나무 바닥 = 도로보다 x배 밝음 (멀리 있는 도로가 빛나 보이는 만큼은 줄마다 더해 줌)
    lum = n.mean(axis=2)
    base = max(p["gray_cut"], 11) / 10.0
    rows = road.rows if road.rows is not None and len(road.rows) == rh else None
    gray = lum > (base if rows is None else (base + rows - 1.0)[:, None])
    gray = cv2.morphologyEx(gray.astype(np.uint8), cv2.MORPH_OPEN, K2) > 0   # 1칸짜리 가는 선(매트 이음매) 지움
    before = int(gray.sum())
    gray = remove_checker(gray, colored)                                     # 체크무늬 출발선 지움
    if before - int(gray.sum()) >= CHECKER_SEEN * rh * rw:    # 출발선을 본 시각 기억 (뒤따르는 O·X 처리용)
        road.checker_t = now
    start_zone = now - road.checker_t < START_ZONE_S
    if p["gray_mode"] >= 2:
        gray_keep = gray
    elif p["gray_mode"] == 1 and gray.any():
        # 회색 덩어리 중 30% 이상이 빨간 부분 바로 옆인 것만 (반사광이 심한 곳에서 쓰는 모드)
        near = cv2.dilate(colored.astype(np.uint8), K5, iterations=2) > 0
        num, lab = cv2.connectedComponents(gray.astype(np.uint8), connectivity=4)
        total = np.bincount(lab.ravel(), minlength=num)
        close = np.bincount(lab[near & gray], minlength=num)
        keep = close >= 0.3 * np.maximum(total, 1)
        keep[0] = False
        gray_keep = keep[lab]
    else:
        gray_keep = np.zeros_like(gray)
    boundary, marks = remove_marks((colored | gray_keep).astype(np.uint8), start_zone)  # 바닥 표시(O·X 등)는 뺌
    boundary = cv2.morphologyEx(boundary, cv2.MORPH_CLOSE, K3)    # 끊긴 곳 메우기

    # ③ 차 앞에서 이어진 빈 도로만 남김 (경계석 너머의 바닥은 비어 보여도 제외)
    #    바로 앞을 가로막은 게 바닥에 그린 줄(출발선·O·X)이면 건너뛴다
    free = (boundary == 0).astype(np.uint8)
    cx = (rw - 1) / 2.0
    region, bridged = open_marks(free, top_walls(boundary))
    marks = marks | bridged

    # ④ 빈 도로 깊이: 열마다 아래(가까운 곳)부터 빈 도로가 이어지는 길이 (0 = 바로 앞이 막힘, 1 = 끝까지 빔)
    m = ~region[::-1]
    has = m.any(axis=0)
    first = m.argmax(axis=0)
    depth = np.where(has, first, rh).astype(np.float32) / rh
    depth = np.convolve(np.pad(depth, 2, mode="edge"), np.ones(5, np.float32) / 5, mode="valid")

    # ⑤ 목표 = 줄마다 빈 도로 가운데를 구해 평균 (먼 줄일수록 무게를 더 줌 → 커브를 미리 꺾음)
    cnt = region.sum(axis=1).astype(np.float32)               # 줄마다 빈 도로 칸 수
    rows = np.flatnonzero(cnt > 0)
    if len(rows):
        sumx = (region * np.arange(rw, dtype=np.float32)[None, :]).sum(axis=1)
        mid = sumx[rows] / cnt[rows]                          # 줄마다 빈 도로의 가운데
        wy = 0.2 + 2.0 * (1.0 - rows / float(rh))             # 먼 줄일수록 무게를 더 줌
        # 빈 도로가 여러 토막으로 갈린 줄(O·X 사이, 체크무늬 등)은 가운데가 흔들리니 무게를 줄임
        reg = region[rows]
        pieces = (np.diff(reg.astype(np.int8), axis=1, prepend=0) == 1).sum(axis=1)
        wy = wy * np.where(pieces > 1, SPLIT_ROW_W, 1.0)
        left = reg.argmax(axis=1)
        right = rw - 1 - reg[:, ::-1].argmax(axis=1)
        touch_l, touch_r = left <= 1, right >= rw - 2
        err_raw = float((mid * wy).sum() / wy.sum() - cx) / cx
        # 도로가 화면 옆으로 넘어가는 줄(U턴·급커브에서 안쪽이 안 보일 때)은 보이는 쪽 경계에서
        # '도로 폭의 절반'만큼 들어간 곳을 가운데로 봄 → 바깥 벽에 붙지 않고 안쪽으로 돎
        both_in = ~touch_l & ~touch_r & (cnt[rows] >= 0.8 * (right - left + 1))
        road.update_width(rows[both_in] + top, (right - left + 1)[both_in], err_raw, rh)
        road.update_full(rows + top, cnt[rows] >= rw - 2, err_raw, PROC_H)   # 경계가 하나도 없는 줄
        width = road.width(rows + top, rw)
        if width is not None:
            mid = np.where(touch_r & ~touch_l, np.maximum(mid, left + width / 2), mid)
            mid = np.where(touch_l & ~touch_r, np.minimum(mid, right - width / 2), mid)
        target = float((mid * wy).sum() / wy.sum())
    else:
        target = cx
    third = rw // 3

    v.start_zone = start_zone
    v.top, v.bot, v.rw, v.rh = top, bot, rw, rh
    v.patch = (px0, bot - ph, px1, bot)
    v.norm = n
    road.update_rows(lum, region, base)
    v.colored, v.gray_keep, v.boundary, v.region, v.marks = colored, gray_keep, boundary, region, marks
    v.free_ratio = float(cnt.sum()) / float(rh * rw)
    v.depth = depth
    v.target = target
    v.err = (target - cx) / cx               # -1 (왼쪽 끝) ~ +1 (오른쪽 끝)
    v.depth_left = float(depth[:third].mean())
    v.depth_center = float(depth[third:2 * third].mean())
    v.depth_right = float(depth[2 * third:].mean())
    v.depth_max = float(depth.max())
    return v


# ═══════════════════════════════════════════════════════════
# 5. 조향 · 속도 (PD 제어)
# ═══════════════════════════════════════════════════════════
class Steering:
    def __init__(self):
        self.reset()

    def reset(self, now=None):
        self.e = 0.0
        self.e_prev = 0.0
        self.t_prev = None
        self.blocked_since = None
        self.last_dir = 1.0
        self.u, self.v, self.left, self.right = 0.0, 0.0, 0.0, 0.0
        self.v_s = None
        self.mode = "STRAIGHT"
        self.launch_until = 0.0 if now is None else now + LAUNCH_S

    def update(self, vis, p, now):
        """(왼쪽 바퀴, 오른쪽 바퀴, 오래 막혔는지) 를 돌려줌"""
        dt = 1 / 30 if self.t_prev is None else min(max(now - self.t_prev, 0.005), 0.2)
        self.t_prev = now
        v_max = float(p["speed_max"])
        v_min = float(min(p["speed_min"], p["speed_max"]))
        strength = float(p["steer"])
        # 출발 직후 + 출발선(체크무늬·O·X) 위를 지나는 동안: 거의 직진으로, 속도를 줄이지 않고 빠져나간다
        launch = now < self.launch_until or getattr(vis, "start_zone", False)

        # 모든 방향이 바로 앞에서 막힘 → 넓은 쪽으로 제자리 회전, 오래가면 정지
        if not launch and (vis.depth_max < BLOCK_DEPTH or vis.free_ratio < 0.02):
            if self.blocked_since is None:
                self.blocked_since = now
                if abs(vis.depth_left - vis.depth_right) > 0.02:
                    self.last_dir = 1.0 if vis.depth_right > vis.depth_left else -1.0
            pivot = max(v_min, 8.0)
            self.v_s = None if self.v_s is None else min(self.v_s, v_min)
            self.mode = "BLOCKED"
            self.u, self.v = self.last_dir, 0.0
            self.left, self.right = self.last_dir * pivot, -self.last_dir * pivot
            return self.left, self.right, now - self.blocked_since > BLOCK_STOP_S
        self.blocked_since = None

        a = min(p["smooth"], 90) / 100.0
        self.e = a * self.e + (1 - a) * vis.err
        de = (self.e - self.e_prev) / dt
        self.e_prev = self.e
        u = float(np.clip(self.e + (p["damping"] / 100.0) * de, -1.5, 1.5))
        if launch:
            u = float(np.clip(u, -LAUNCH_TURN, LAUNCH_TURN))
        if abs(u) > 0.05:
            self.last_dir = 1.0 if u > 0 else -1.0

        # 감속: 많이 꺾을수록, 정면(가운데 1/3)이 가까이 막힐수록
        slow_turn = float(np.clip((abs(u) - SLOW_DEADZONE) / (SLOW_FULL - SLOW_DEADZONE), 0, 1))
        a0, a1 = SLOW_AHEAD
        slow_block = 0.0 if launch else float(np.clip((a0 - vis.depth_center) / (a0 - a1), 0, 1))
        v = v_max - (v_max - v_min) * max(slow_turn, slow_block)
        # 속도는 부드럽게 바꿈: 줄일 때는 빨리, 다시 올릴 때는 천천히 (급제동·급출발 없음)
        if self.v_s is None:
            self.v_s = v
        tau = SPEED_DOWN_S if v < self.v_s else SPEED_UP_S
        self.v_s += (v - self.v_s) * (1.0 - float(np.exp(-dt / max(tau, 1e-3))))
        v = self.v_s

        # 조향 = 속도에 비례한 좌우 차이 → 빠르게 달려도 같은 반경으로 꺾음
        # 안쪽 바퀴는 느려지기만 하고 뒤로 돌지 않음 → 제자리 회전 없이 달리면서 부드럽게 꺾음
        turn = float(np.clip(strength / 10.0 * u, -TURN_MAX, TURN_MAX))
        left, right = v * (1 + turn), v * (1 - turn)
        top = max(abs(left), abs(right))
        if top > 255:                        # 바깥 바퀴가 최대(255)를 넘으면 둘 다 같은 비율로 줄임 (꺾는 정도 유지)
            left, right, v = left * 255 / top, right * 255 / top, v * 255 / top
        self.u, self.v, self.left, self.right = u, v, left, right
        self.mode = "START" if launch else ("STRAIGHT" if abs(u) < 0.25 else ("RIGHT" if u > 0 else "LEFT"))
        return left, right, False


# ═══════════════════════════════════════════════════════════
# 6. 대시보드 (2x2 + 상태 바)
# ═══════════════════════════════════════════════════════════
FONT = cv2.FONT_HERSHEY_SIMPLEX
GREEN, YELLOW, RED, CYAN = (0, 220, 0), (0, 220, 255), (0, 0, 255), (255, 220, 0)
WHITE, GRAY, DARK, ORANGE = (255, 255, 255), (150, 150, 150), (30, 30, 30), (0, 140, 255)
STATE_COLORS = {"GO": GREEN, "STOP": RED, "BLOCKED": RED, "CALIB": YELLOW}


def put(img, text, xy, scale=0.45, color=WHITE, thick=1):
    cv2.putText(img, text, xy, FONT, scale, color, thick, cv2.LINE_AA)


def title(img, text):
    cv2.rectangle(img, (0, 0), (img.shape[1], 20), DARK, -1)
    put(img, text, (5, 14), 0.45, YELLOW)


def depth_points(vis, x_scale, y_top, y_bot):
    h = y_bot - y_top
    return np.array([(int((x + 0.5) * x_scale), int(y_bot - d * h)) for x, d in enumerate(vis.depth)], np.int32)


def panel_camera(frame, vis):
    img = frame.copy()
    sx, sy = CAM_W / PROC_W, CAM_H / PROC_H
    top, bot = int(vis.top * sy), int(vis.bot * sy)
    mask = cv2.resize(vis.boundary, (CAM_W, bot - top), interpolation=cv2.INTER_NEAREST) > 0
    band = img[top:bot]
    band[mask] = (0.45 * band[mask] + 0.55 * np.array(RED)).astype(np.uint8)
    cv2.rectangle(img, (0, top), (CAM_W - 1, bot - 1), GREEN, 1)
    cv2.polylines(img, [depth_points(vis, sx, top, bot)], False, YELLOW, 2)
    x0, y0, x1, y1 = vis.patch                                     # 도로 기준 네모 (하늘색)
    cv2.rectangle(img, (int(x0 * sx), int(y0 * sy)), (int(x1 * sx) - 1, int(y1 * sy) - 1), CYAN, 1)
    tx = int((vis.target + 0.5) * sx)
    cv2.arrowedLine(img, (CAM_W // 2, CAM_H - 3), (tx, top + (bot - top) // 3), GREEN, 3, tipLength=0.12)
    title(img, "1. Camera  red=curb  yellow=free end")
    return img


def panel_mask(vis):
    norm = np.clip(vis.norm * 110, 0, 255).astype(np.uint8)        # 도로(1.0) = 회색 110
    img = cv2.resize(norm, (CAM_W, CAM_H), interpolation=cv2.INTER_NEAREST)
    free = cv2.resize(vis.region.astype(np.uint8), (CAM_W, CAM_H), interpolation=cv2.INTER_NEAREST) > 0
    img[free] = (0.75 * img[free] + 0.25 * np.array(GREEN)).astype(np.uint8)
    col = cv2.resize(vis.colored.astype(np.uint8), (CAM_W, CAM_H), interpolation=cv2.INTER_NEAREST) > 0
    wht = cv2.resize(vis.gray_keep.astype(np.uint8), (CAM_W, CAM_H), interpolation=cv2.INTER_NEAREST) > 0
    img[col] = RED
    img[wht] = CYAN
    mrk = cv2.resize(vis.marks.astype(np.uint8), (CAM_W, CAM_H), interpolation=cv2.INTER_NEAREST) > 0
    img[mrk] = (200, 80, 200)                                       # 무시한 바닥 표시 (보라)
    tx = int((vis.target + 0.5) * CAM_W / vis.rw)
    cv2.line(img, (tx, 22), (tx, CAM_H - 1), YELLOW, 2)
    cv2.line(img, (CAM_W // 2, CAM_H - 30), (CAM_W // 2, CAM_H - 1), WHITE, 1)
    title(img, "2. red=curb cyan=gray curb purple=mark")
    return img


def panel_control(steer, state, p, note):
    img = np.full((CAM_H, CAM_W, 3), 25, np.uint8)
    title(img, "3. Steering + wheels")
    put(img, state, (10, 58), 1.1, STATE_COLORS.get(state, WHITE), 2)
    put(img, steer.mode if state == "GO" else note[:22], (150, 52), 0.5, WHITE)
    # 조향 게이지
    y, x0, x1 = 84, 20, 300
    cx = (x0 + x1) // 2
    cv2.rectangle(img, (x0, y), (x1, y + 10), (70, 70, 70), -1)
    cv2.line(img, (cx, y - 3), (cx, y + 13), WHITE, 1)
    mx = int(cx + np.clip(steer.u, -1, 1) * (x1 - cx))
    cv2.rectangle(img, (min(cx, mx), y), (max(cx, mx), y + 10), YELLOW, -1)
    put(img, f"L  steer {steer.u:+.2f}  R", (95, y + 28), 0.45, WHITE)
    # 바퀴 막대 (위 = 전진, 아래 = 후진)
    base, half = 175, 45
    scale = half / max(30.0, abs(steer.left), abs(steer.right), 1.0)
    for i, (name, val) in enumerate((("LEFT", steer.left), ("RIGHT", steer.right))):
        x = 40 + i * 150
        cv2.rectangle(img, (x, base - half), (x + 40, base + half), (60, 60, 60), 1)
        end = int(base - val * scale)
        cv2.rectangle(img, (x + 1, min(base, end)), (x + 39, max(base, end)), GREEN if val >= 0 else ORANGE, -1)
        put(img, f"{name} {val:+.0f}", (x - 8, base + half + 16), 0.45, WHITE)
    put(img, f"speed {steer.v:.0f}", (118, base - 4), 0.5, WHITE)
    put(img, f"straight {p['speed_max']} curve {p['speed_min']}", (92, base + 16), 0.4, GRAY)
    return img


def panel_info(vis, road, ctl_text, fps, loop_ms, p, rec_on, cam_fps=0.0, draw_ms=0.0):
    img = np.full((CAM_H, CAM_W, 3), 25, np.uint8)
    title(img, "4. Camera / light")
    road_txt = "OK" if road.ok else ("not set" if road.bgr is None else "hold")
    bgr = "-" if road.bgr is None else " ".join(f"{c:.0f}" for c in road.bgr)
    slow_screen = cam_fps > fps * 1.3 + 1.0            # 카메라는 빠른데 루프가 느림 = 화면 그리기 탓
    lines = [
        (ctl_text[:44], WHITE),
        (f"road brightness {road.raw_y:.0f}  (target {p['road_target']}, c key)", WHITE),
        (f"road ref B G R  {bgr}   [{road_txt}]", GREEN if road.ok else ORANGE),
        (f"free  L {vis.depth_left:.2f}  C {vis.depth_center:.2f}  R {vis.depth_right:.2f}", WHITE),
        (f"look {p['look_top']}%~{p['look_bottom']}%   color cut {p['color_cut']}%", WHITE),
        lane_status(vis, road),
        (f"gray curb mode {p['gray_mode']}  (x{max(p['gray_cut'], 11) / 10:.1f} road)", WHITE),
        (f"FPS {fps:.1f} (cam {cam_fps:.0f})  think {loop_ms:.1f} draw {draw_ms:.0f} ms",
         GREEN if fps >= 20 else ORANGE),
        ("screen is slowing it down -> [v]" if slow_screen else
         ("REC ON (r)" if rec_on else "rec off (r)"),
         ORANGE if slow_screen else (RED if rec_on else GRAY)),
    ]
    for i, (text, color) in enumerate(lines):
        put(img, text, (8, 42 + i * 22), 0.42, color)
    return img


def lane_status(vis, road):
    """직선에서 양옆 벽이 초록 네모 맨 위에라도 보이는지.
    안 보이면 U턴에서 늦게 꺾을 수 있음 → Cam tilt 를 올리거나 Look ahead top 을 낮춤"""
    if road.full is not None and road.full[vis.top] > 0.5:
        return "walls unseen at top: tilt up or look top -", ORANGE
    if road.wfit is not None:
        return "lane width learned (walls seen)", GREEN
    return "lane width: not learned yet", GRAY


def status_bar(width):
    bar = np.full((28, width, 3), 45, np.uint8)
    put(bar, "[SPACE] go/stop [c] camera calib [v] screen [r] rec [s] snap [w] save [ESC] quit",
        (8, 19), 0.42, WHITE)
    return bar


def screen_off_bar(state, fps, steer, why=""):
    bar = np.full((44, 2 * CAM_W, 3), 25, np.uint8)
    put(bar, f"SCREEN OFF{why} (v = on)   {state}   FPS {fps:.1f}   speed {steer.v:.0f}", (10, 28), 0.55,
        STATE_COLORS.get(state, WHITE))
    return bar


def build_dashboard(frame, vis, steer, state, note, road, ctl_text, fps, loop_ms, p, rec_on,
                    cam_fps=0.0, draw_ms=0.0):
    top = np.hstack([panel_camera(frame, vis), panel_mask(vis)])
    bottom = np.hstack([panel_control(steer, state, p, note),
                        panel_info(vis, road, ctl_text, fps, loop_ms, p, rec_on, cam_fps, draw_ms)])
    grid = np.vstack([top, bottom])
    return np.vstack([grid, status_bar(grid.shape[1])])


# ═══════════════════════════════════════════════════════════
# 7. 메인 루프
# ═══════════════════════════════════════════════════════════
def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="중간평가용 빠른 차선 주행 (YOLO 없음)")
    ap.add_argument("--cam", type=int, default=0, help="카메라 번호 (/dev/video0 → 0)")
    ap.add_argument("--video", default=None, help="카메라 대신 영상 파일 (모터 없이 확인)")
    ap.add_argument("--mock", action="store_true", help="라즈봇 없이 실행 (모터 명령 무시)")
    ap.add_argument("--no-calib", action="store_true", help="시작할 때 카메라 맞추기 생략")
    ap.add_argument("--no-show", action="store_true", help="화면 없이 실행 (시험용)")
    ap.add_argument("--selftest", action="store_true", help="라즈봇·카메라 없이 판단 로직 점검")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.selftest:
        sys.exit(0 if selftest() else 1)
    if args.video:
        args.mock = True        # 영상 확인: 모터 없이, 처음부터 GO 상태로 조향만 계산해서 보여줌
    saved = load_settings()
    bot = open_bot(args.mock)
    car = Car(bot)
    car.shutdown()
    try:
        cam = Camera(args.video if args.video else args.cam)
    except Exception as e:
        sys.exit(f"[ERROR] {e}")
    ctl = None if args.video else V4L2Control.open(args.cam)

    show = not args.no_show
    panel = SettingsPanel(PARAMS, saved) if show else FixedPanel(PARAMS, saved)
    if show:
        cv2.namedWindow(WIN_DASH, cv2.WINDOW_AUTOSIZE)
        cv2.moveWindow(WIN_DASH, 0, 0)
        cv2.moveWindow(WIN_SET, 2 * CAM_W + 10, 0)

    road, steer = RoadRef(), Steering()
    p = panel.all()
    state, note = "STOP", "SPACE = go"
    calib = None if (args.no_calib or args.video) else calibrate_camera(ctl, road, lambda: panel.all()["road_target"])
    ctl_text = ctl.text if ctl else "camera control: none"
    t_go = time.time()
    if calib is not None:
        state = "CALIB"
    elif args.video:
        state, note = "GO", "video (no motors)"
    last_id, last_frame_t = 0, time.time()
    fps, loop_ms, frames, t_fps, t_log = 0.0, 0.0, 0, time.time(), 0.0
    draw_ms, heavy_said = 0.0, False
    screen_last = max(1, int(p.get("screen", 2)) or 2)   # v 키로 화면을 다시 켤 때의 값
    writer, rec_path = None, None
    vis = None
    print("=" * 60)
    print("  SPACE 출발/정지 · c 카메라 맞추기 · v 화면 · r 녹화 · ESC 종료")
    print("=" * 60)

    try:
        while True:
            fid, frame, _t = cam.read(last_id)
            now = time.time()
            new_frame = fid != last_id
            if new_frame:
                last_id, last_frame_t = fid, now
                t0 = time.time()
                p = panel.all()
                car.servo(p["pan"], p["tilt"])
                vis = analyze(frame, p, road, now)

                if calib is not None:
                    try:
                        note = next(calib)
                    except StopIteration:
                        calib, state, note = None, "STOP", "SPACE = go"
                        road.reset()           # 새 노출 기준으로 도로 색 다시 잡기
                        ctl_text = ctl.text if ctl else "camera control: none (screen correction only)"
                    car.stop()
                elif state == "GO":
                    left, right, stuck = steer.update(vis, p, now)
                    if stuck:
                        state, note = "BLOCKED", "blocked - place car, SPACE"
                        car.stop()
                        car.beep(BEEP_BLOCKED)
                        print("[RUN] 앞이 계속 막힘 → 정지 (차를 도로에 놓고 SPACE)")
                    else:
                        ramp = min(1.0, (now - t_go) / START_RAMP_S)
                        car.wheels(left * ramp, right * ramp)
                else:
                    car.stop()
                    steer.reset()

                if writer is not None:
                    writer.write(frame)
                loop_ms = 0.9 * loop_ms + 0.1 * (time.time() - t0) * 1000
                frames += 1
                if now - t_fps >= 1.0:
                    fps, frames, t_fps = frames / (now - t_fps), 0, now
                if now - t_log >= 1.0:
                    t_log = now
                    print(f"[RUN] {state:<7} fps {fps:4.1f} | steer {steer.u:+.2f} v {steer.v:4.1f} "
                          f"L {steer.left:+4.0f} R {steer.right:+4.0f} | free C {vis.depth_center:.2f} "
                          f"| road {road.raw_y:.0f}")
            elif cam.ended:
                print("[CAM] 영상 끝")
                break
            elif now - last_frame_t > 0.5:
                car.stop()                     # 카메라가 멈추면 차도 멈춤
                note = "NO CAMERA FRAME"

            # LED · 부저
            if state == "GO":
                car.led_color(LED_GREEN if steer.mode == "STRAIGHT" else LED_YELLOW, now)
            elif state == "CALIB":
                car.led_color(LED_BLUE)
            elif state == "BLOCKED":
                car.led_color(LED_RED)
            else:
                car.led_color(None)
            car.tick(now)

            if not show:
                continue
            every = int(p.get("screen", 2))            # Settings 의 Screen every N frames
            if every > 0:
                screen_last = every
            # 원격 데스크톱(VNC)처럼 화면 그리기가 느리면 주행 중에는 자동으로 한 줄만 그린다
            # (판단은 그대로, FPS 만 올라감. 멈춰 있을 때는 대시보드를 그대로 보여 줌)
            heavy = draw_ms > SLOW_DRAW_MS and state == "GO"
            if heavy and not heavy_said:
                heavy_said = True
                print(f"[RUN] 화면 그리기가 느림({draw_ms:.0f} ms) → 주행 중에는 상태 한 줄만 표시"
                      f" (v 키로 아예 끄면 더 빠름)")
            t_draw = time.time()
            if new_frame and vis is not None:
                if every > 0 and not heavy and fid % every == 0:
                    cv2.imshow(WIN_DASH, build_dashboard(frame, vis, steer, state, note, road, ctl_text,
                                                         fps, loop_ms, p, writer is not None,
                                                         cam.fps, draw_ms))
                elif (every == 0 or heavy) and fid % 15 == 0:   # 상태 한 줄만 (아주 가벼움)
                    cv2.imshow(WIN_DASH, screen_off_bar(state, fps, steer, " (slow)" if heavy else ""))
            key = cv2.waitKey(1) & 0xFF
            draw_ms = max(0.8 * draw_ms, (time.time() - t_draw) * 1000)
            if key in (27, ord("q")):
                break
            if key == 32 and calib is None:                       # SPACE
                if state == "GO":
                    state, note = "STOP", "SPACE = go"
                    car.stop()
                else:
                    state, note, t_go = "GO", "", now
                    steer.reset(now)             # 출발선 위에서 출발해도 되도록 잠깐 직진
                    car.beep(BEEP_GO)
                print(f">>> {state}")
            elif key == ord("c"):
                state, note = "CALIB", "camera calib"
                car.stop()
                calib = calibrate_camera(ctl, road, lambda: panel.all()["road_target"])
            elif key == ord("v"):                               # 화면 끄기/켜기 = Screen 트랙바 0 ↔ 이전 값
                panel.set("screen", 0 if every > 0 else screen_last)
            elif key == ord("r"):
                if writer is None:
                    os.makedirs(REC_DIR, exist_ok=True)
                    rec_path = os.path.join(REC_DIR, time.strftime("lane_%Y%m%d_%H%M%S.avi"))
                    writer = cv2.VideoWriter(rec_path, cv2.VideoWriter_fourcc(*"MJPG"), 30, (CAM_W, CAM_H))
                    print(f">>> 녹화 시작: {rec_path}")
                else:
                    writer.release()
                    writer = None
                    print(f">>> 녹화 끝: {rec_path}")
            elif key == ord("s") and vis is not None:
                os.makedirs(SNAP_DIR, exist_ok=True)
                stamp = time.strftime("%Y%m%d_%H%M%S")
                cv2.imwrite(os.path.join(SNAP_DIR, f"lane_{stamp}_raw.png"), frame)
                cv2.imwrite(os.path.join(SNAP_DIR, f"lane_{stamp}_dash.png"),
                            build_dashboard(frame, vis, steer, state, note, road, ctl_text, fps, loop_ms,
                                            p, writer is not None))
                print(f">>> 스냅샷 저장: {SNAP_DIR}")
            elif key == ord("w"):
                save_settings(panel.all())
    except KeyboardInterrupt:
        print("\n[END] Ctrl+C")
    finally:
        car.shutdown()
        if writer is not None:
            writer.release()
        cam.release()
        if ctl is not None:
            ctl.close()
        if show:
            save_settings(p)
            cv2.destroyAllWindows()
        print("[END] 모터 정지, 카메라 해제")


# ═══════════════════════════════════════════════════════════
# 8. 자체 점검 (라즈봇·카메라 없이, 가짜 트랙 그림으로 판단 확인)
# ═══════════════════════════════════════════════════════════
def _scene(kind, light=1.0, tint=(1.0, 1.0, 1.0), glare=False, seed=0, sheen=0.0):
    """320x240 가짜 카메라 화면. 검정 도로(카메라를 맞추면 밝기 70쯤) + 빨강/회색 경계석 + 나무 바닥
    sheen = 멀리 있는 도로가 비스듬히 빛나 보이는 정도 (0.8 → 화면 위쪽 도로가 1.8배 밝음)"""
    if kind.endswith("right_curve"):                         # 왼쪽 커브를 좌우로 뒤집은 것
        return cv2.flip(_scene(kind.replace("right", "left"), light, tint, glare, seed, sheen), 1)
    rng = np.random.default_rng(seed)
    img = np.empty((CAM_H, CAM_W, 3), np.float32)
    road_bgr = (70, 70, 72)
    img[:] = road_bgr
    floor, face = (120, 160, 200), (205, 205, 205)
    tops = {"red": (60, 55, 200), "gray": (175, 175, 180)}

    def curb(line, outside, face_dxdy, color="red"):
        """line = 경계석 윗면, outside = 바깥(나무 바닥) 다각형, face_dxdy = 옆면이 보이는 쪽"""
        if outside is not None:
            cv2.fillPoly(img, [np.array(outside, np.int32)], floor)
        pts = np.array(line, np.int32)
        cv2.polylines(img, [pts + np.array(face_dxdy, np.int32)], False, face, 7)
        cv2.polylines(img, [pts], False, tops[color], 9)

    if kind in ("straight", "drift_right", "checker", "gray_left", "gray_drift", "start_line", "seams", "ox_near"):
        off = 60 if kind in ("drift_right", "gray_drift") else 0   # 차가 도로 오른쪽으로 치우침
        a, b, c, d = (30 - off, 240), (120 - off // 2, 50), (290 - off, 240), (200 - off // 2, 50)
        img[:50] = floor
        curb([a, b], [(-400, 240), a, b, (-400, 50)], (8, 0), "gray" if kind in ("gray_left", "start_line") else "red")
        curb([c, d], [(700, 240), c, d, (700, 50)], (-8, 0), "gray" if kind == "gray_drift" else "red")
    elif kind == "divider":                                  # 왼쪽은 얇은 회색 칸막이, 그 너머에 다른 차로
        img[:50] = floor
        curb([(-260, 240), (40, 50)], [(-600, 240), (-260, 240), (40, 50), (-600, 50)], (8, 0))
        cv2.polylines(img, [np.array([(30, 240), (120, 50)], np.int32)], False, face, 9)
        cv2.polylines(img, [np.array([(38, 240), (124, 50)], np.int32)], False, tops["gray"], 7)
        curb([(290, 240), (200, 50)], [(700, 240), (290, 240), (200, 50), (700, 50)], (-8, 0))
    elif kind in ("left_curve", "gray_left_curve"):          # 앞쪽 오른편이 막히고 왼쪽 위로 도로가 열림
        color = "gray" if kind.startswith("gray") else "red"
        outer = [(300, 240), (292, 190), (270, 150), (220, 125), (140, 112), (60, 108), (0, 107)]
        curb(outer, outer + [(0, 0), (320, 0), (320, 240)], (-6, 6), color)
        inner = [(30, 240), (45, 215), (35, 195), (0, 185)]
        curb(inner, inner + [(0, 240)], (6, -6), color)
    elif kind == "wall":                                     # 바로 앞이 전부 막힘
        img[60:] = tops["red"]
    elif kind == "wide_left_turn":                           # 벽이 안 보이던 넓은 도로에서 왼쪽 급커브: 바깥 벽만 보임
        outer = [(320, 180), (270, 150), (200, 128), (120, 115), (40, 108), (0, 106)]
        curb(outer, outer + [(0, 0), (320, 0)], (-6, 6))
    # "wide" = 양옆 벽이 화면 밖 (카메라가 숙여져 검정 도로만 보임) → 그림 없음
    if kind == "checker":                                    # 출발선 (흑백 체크)
        for i in range(0, 320, 20):
            for j, y in enumerate(range(140, 180, 20)):
                img[y:y + 20, i:i + 20] = (235, 235, 235) if (i // 20 + j) % 2 == 0 else (25, 25, 25)
    if kind == "start_line":                                 # 실제 트랙: 경계석 사이 체크무늬 2줄 + 빨간 O·X
        for j, (y0, y1) in enumerate(((118, 132), (132, 146))):
            xl, xr = 30 + (240 - y1) * 90 // 190 + 5, 290 - (240 - y1) * 90 // 190 - 5
            wq = (xr - xl) / 8.0
            for q in range(8):
                img[y0:y1, int(xl + q * wq):int(xl + (q + 1) * wq)] = (235, 235, 235) if (q + j) % 2 == 0 else (25, 25, 25)
        cv2.ellipse(img, (130, 178), (20, 11), 0, 0, 360, (60, 55, 200), 4)
        cv2.line(img, (172, 168), (208, 188), (60, 55, 200), 4)
        cv2.line(img, (172, 188), (208, 168), (60, 55, 200), 4)
    if kind == "ox_near":                                    # 차 바로 앞(화면 아래 가운데)에 빨간 O
        cv2.ellipse(img, (160, 228), (40, 16), 0, 0, 360, (60, 55, 200), 5)
    if kind == "seams":                                      # 퍼즐 매트 이음매 (가늘고 조금 밝은 선)
        for y in (100, 140, 190):
            cv2.line(img, (0, y), (319, y + 6), (150, 150, 152), 1)
        cv2.line(img, (158, 60), (165, 239), (150, 150, 152), 1)
    if glare:                                                # 바닥 반사광 (흰 얼룩)
        cv2.ellipse(img, (150, 150), (40, 12), 0, 0, 360, (230, 230, 235), -1)
        cv2.ellipse(img, (200, 200), (25, 10), 0, 0, 360, (200, 200, 205), -1)
    if sheen:                                                # 먼 도로일수록 밝게
        is_road = np.all(img == np.array(road_bgr, np.float32), axis=2)
        gain = 1 + sheen * ((1 - np.arange(CAM_H, dtype=np.float32) / CAM_H) / 0.75) ** 2
        img[is_road] *= np.broadcast_to(gain[:, None], is_road.shape)[is_road][:, None]
    img += rng.normal(0, 4, img.shape)
    img *= light * np.array(tint, np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)


def _ground(z_line=0.2, cross=None, ox=True, seed=0, lane=0.55, sq=0.09,
            cam_h=0.13, pitch=22.0, fov=62.0):
    """실제 치수를 원근으로 그린 가짜 화면 (출발선 통과 시험용).
      z_line = 차 앞 몇 m 에 체크무늬(두 줄) 가 있는지. 작을수록 차가 선 위에 올라서 있음
      cross  = 거기에 '가로지르는 경계석'(폭 5cm) 을 두는 거리 (벽을 건너뛰지 않는지 확인용)
    바닥 색은 실제 녹화에서 잰 값: 매트 70, 흰 칸 205, 바깥 바닥 190 (매트의 약 1.6~1.7배)"""
    rng = np.random.default_rng(seed)
    f = (CAM_W / 2) / np.tan(np.radians(fov) / 2)
    u, v = np.meshgrid(np.arange(CAM_W, dtype=np.float32), np.arange(CAM_H, dtype=np.float32))
    xc, yc = (u - (CAM_W - 1) / 2) / f, (v - (CAM_H - 1) / 2) / f
    t = np.radians(pitch)
    yw, zw = yc * np.cos(t) + np.sin(t), -yc * np.sin(t) + np.cos(t)
    ok = yw > 1e-3
    d = np.where(ok, 0.13 / np.maximum(yw, 1e-3), 0) * (cam_h / 0.13)
    X, Z = d * xc, d * zw
    img = np.full((CAM_H, CAM_W, 3), 190.0, np.float32)                 # 바깥 바닥
    on = ok & (Z > 0) & (Z < 6)
    img[on & (np.abs(X) < lane / 2)] = 70.0                             # 검정 매트
    img[on & (np.abs(np.abs(X) - lane / 2) < 0.025)] = 205.0            # 회색 경계석
    band = on & (Z >= z_line) & (Z < z_line + 2 * sq) & (np.abs(X) < lane / 2)
    img[band & ((np.floor(X / sq) + np.floor((Z - z_line) / sq)) % 2 == 0)] = 205.0
    if ox:                                                              # 출발선 뒤 빨간 O·X
        z0 = z_line + 2 * sq + 0.18
        img[on & (np.abs(np.hypot(X + 0.13, Z - z0) - 0.10) < 0.022)] = (45, 50, 210)
        dx, dz = X - 0.13, Z - z0
        img[on & ((np.abs(dx - dz) < 0.022) | (np.abs(dx + dz) < 0.022))
            & (np.abs(dx) < 0.09) & (np.abs(dz) < 0.09)] = (45, 50, 210)
    if cross is not None:                                               # 길을 가로지르는 경계석
        img[on & (Z >= cross) & (Z < cross + 0.05) & (np.abs(X) < lane / 2)] = 205.0
    img[~ok] = 205.0
    return np.clip(img + rng.normal(0, 3, img.shape), 0, 255).astype(np.uint8)


def selftest():
    p = {k: d for k, _l, d, _m in PARAMS}
    ok = True

    def run(kind, pp=None, **kw):
        road = RoadRef()
        vis = None
        for i in range(10):                                  # 몇 프레임 보여서 도로 기준을 잡음
            vis = analyze(_scene(kind, seed=i, **kw), pp or p, road, i * 0.033)
        return vis

    def check(name, cond, info=""):
        nonlocal ok
        print(f"  {'PASS' if cond else 'FAIL'}  {name}  {info}")
        ok &= bool(cond)

    print("\n===== SELFTEST (가짜 트랙 그림) =====")
    base = run("straight")
    check("직선 가운데 → 거의 직진", abs(base.err) < 0.15, f"err {base.err:+.2f}")
    v = run("drift_right")
    check("오른쪽으로 치우침 → 왼쪽으로 조향", v.err < -0.05, f"err {v.err:+.2f}")
    v = run("left_curve")
    check("왼쪽 커브 → 왼쪽", v.err < -0.2, f"err {v.err:+.2f}")
    v = run("right_curve")
    check("오른쪽 커브 → 오른쪽", v.err > 0.2, f"err {v.err:+.2f}")
    v = run("gray_left")
    check("회색 경계석도 경계로 봄 (왼쪽 회색)", abs(v.err - base.err) < 0.1 and v.gray_keep.any(),
          f"err {v.err:+.2f}")
    v = run("gray_drift")
    check("회색 경계석 쪽으로 치우침 → 반대로 조향", v.err < -0.05, f"err {v.err:+.2f}")
    v = run("gray_left_curve")
    check("회색 커브 → 왼쪽", v.err < -0.2, f"err {v.err:+.2f}")
    v = run("gray_right_curve")
    check("회색 커브 → 오른쪽", v.err > 0.2, f"err {v.err:+.2f}")
    v = run("divider")
    sy = CAM_H / PROC_H                                      # 칸막이 선 (30,240)→(120,50) 의 왼쪽 = 다른 차로
    leak = sum(int(v.region[r, : max(0, int((30 + (CAM_H - (v.top + r + 0.5) * sy) * 90 / 190) / 2) - 3)].sum())
               for r in range(v.rh))
    check("얇은 회색 칸막이 너머 차로로 안 넘어감", abs(v.err - base.err) < 0.12 and leak == 0,
          f"err {v.err:+.2f} leak {leak}")
    v = run("straight", sheen=0.8)
    check("먼 도로가 1.8배 밝게 빛나도 도로로 봄", abs(v.err - base.err) < 0.1 and v.depth_center > 0.8,
          f"err {v.err:+.2f} free C {v.depth_center:.2f}")
    v = run("straight", glare=True, pp=dict(p, gray_mode=1))
    check("바닥 반사광 무시 (Gray mode 1)", abs(v.err - base.err) < 0.1, f"err {v.err:+.2f}")
    v = run("straight", light=0.45)
    check("어두운 조명 (x0.45) 에서도 같음", abs(v.err - base.err) < 0.1, f"err {v.err:+.2f}")
    v = run("straight", light=1.6, tint=(0.8, 1.0, 1.15))
    check("밝은 노란 조명 (x1.6) 에서도 같음", abs(v.err - base.err) < 0.1, f"err {v.err:+.2f}")
    v = run("checker", pp=dict(p, gray_mode=1))
    check("흑백 출발선은 장애물로 안 봄 (Gray mode 1)", abs(v.err) < 0.15 and v.depth_center > 0.8,
          f"err {v.err:+.2f} free C {v.depth_center:.2f}")
    v = run("start_line")
    above = int(v.region[: max(1, int(118 / (CAM_H / PROC_H)) - v.top)].sum())
    check("체크무늬 출발선·빨간 O·X 는 벽으로 안 봄", abs(v.err - base.err) < 0.15 and v.depth_center > 0.8 and above > 0,
          f"err {v.err:+.2f} free C {v.depth_center:.2f}")
    v = run("ox_near")
    check("차 바로 앞의 빨간 O 도 벽으로 안 봄", abs(v.err - base.err) < 0.15 and v.depth_center > 0.8,
          f"err {v.err:+.2f} free C {v.depth_center:.2f}")
    v = run("wide")
    check("양옆 벽이 안 보이면 → 똑바로 감", abs(v.err) < 0.05 and v.depth_center > 0.9,
          f"err {v.err:+.2f} free C {v.depth_center:.2f}")
    v0 = run("wide_left_turn")                               # 처음 보는 커브 (도로 폭 모름)
    road = RoadRef()
    for i in range(10):                                      # 벽이 안 보이는 직선을 달린 뒤 같은 커브
        analyze(_scene("wide", seed=i), p, road, i * 0.033)
    for i in range(3):
        v = analyze(_scene("wide_left_turn", seed=i), p, road, (10 + i) * 0.033)
    check("벽이 안 보이던 넓은 도로의 급커브 → 더 안쪽(왼쪽)을 노림", v.err < v0.err - 0.05 and v.err < -0.3,
          f"err {v0.err:+.2f} → {v.err:+.2f}")
    v = run("seams")
    check("퍼즐 매트 이음매는 벽으로 안 봄", abs(v.err - base.err) < 0.1 and v.depth_center > 0.8,
          f"err {v.err:+.2f} free C {v.depth_center:.2f}")
    v = run("wall")
    check("정면이 전부 막힘 → BLOCKED", v.depth_max < BLOCK_DEPTH, f"max free {v.depth_max:.2f}")

    # 실제 치수를 원근으로 그린 출발선 (차가 선 위에 올라선 경우까지)
    def ground(**kw):
        """실제처럼 먼저 빈 직선을 달려 도로 폭·색을 배운 뒤 그 장면을 만난다"""
        road = RoadRef()
        vv = None
        for i in range(8):
            vv = analyze(_ground(seed=i, z_line=9, ox=False), p, road, i * 0.133)
        for i in range(6):
            vv = analyze(_ground(seed=i, **kw), p, road, (8 + i) * 0.133)
        return vv
    # 실제처럼 출발선에 다가가며 통과 (0.8m 앞 → 선 위 → 지나감). 실제로 바퀴에 나가는 조향으로 본다
    road, stl = RoadRef(), Steering()
    stl.reset(0.0)
    worst_u, worst_z, blocked = 0.0, 0.0, []
    for k, z in enumerate(np.arange(0.80, -0.22, -0.04)):
        v = analyze(_ground(seed=k, z_line=float(z)), p, road, k * 0.133)
        stl.update(v, p, k * 0.133)
        if abs(stl.u) > abs(worst_u):
            worst_u, worst_z = stl.u, float(z)
        if v.depth_max < 0.35:
            blocked.append(round(float(z), 2))
    check("출발선에 다가가 통과: 한 번도 막히지 않음", not blocked, f"막힌 위치 {blocked}")
    check("출발선에 다가가 통과: 크게 꺾지 않음", abs(worst_u) <= LAUNCH_TURN + 0.01,
          f"최대 {worst_u:+.2f} ({worst_z:+.2f}m)")
    for z in (0.05, 0.20):                                   # 선 위에서 바로 출발하는 경우
        v = ground(z_line=z)
        check(f"출발선 {z:+.2f}m 에서 바로 출발해도 벽으로 안 봄",
              v.depth_max > 0.45 and abs(v.err) < 0.35, f"max free {v.depth_max:.2f} err {v.err:+.2f}")
    for zc in (0.15, 0.20, 0.25):
        v = ground(z_line=9, ox=False, cross=zc)
        check(f"길을 가로지른 경계석 {zc}m 는 너머에 도로가 보여도 안 건너뜀",
              v.depth_max < 0.55, f"max free {v.depth_max:.2f}")

    st = Steering()
    vis = run("left_curve")
    left, right, _ = st.update(vis, p, 0.0)
    check("왼쪽 목표 → 왼쪽 바퀴 < 오른쪽 바퀴", left < right, f"L {left:+.0f} R {right:+.0f}")
    for kind in ("left_curve", "right_curve", "drift_right"):
        for over in ({}, {"speed_max": 150, "speed_min": 150, "steer": 40}):
            st = Steering()
            l, r, _ = st.update(run(kind), dict(p, **over), 0.0)
            check(f"{kind} {over.get('speed_max', p['speed_max'])}: 두 바퀴 모두 앞으로 (제자리 회전 없음)",
                  min(l, r) >= 0 and max(l, r) <= 255 and max(l, r) > 0, f"L {l:+.0f} R {r:+.0f}")
    st = Steering()
    vis = run("straight")
    left, right, _ = st.update(vis, p, 0.0)
    check("직선 → 거의 최고 속도", (left + right) / 2 > p["speed_max"] * 0.8, f"v {(left + right) / 2:.1f}")
    print("=====================================", "ALL PASS" if ok else "SOME FAILED")
    return ok


if __name__ == "__main__":
    main()
