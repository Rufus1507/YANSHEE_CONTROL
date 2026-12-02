# Prompt: Tạo mô phỏng 3D robot Yanshee từ dữ liệu servo thực

---

## Yêu cầu tổng quan

Tôi cần bạn tạo một **file HTML duy nhất** (self-contained, không cần server) hiển thị robot humanoid 3D mô phỏng các động tác thực tế của robot Yanshee. Dữ liệu servo được ghi từ robot thật và nhúng trực tiếp vào file.

---

## Dữ liệu đầu vào

### Cấu trúc servo_recording.json

```json
{
  "meta": {
    "robot": "Yanshee",
    "poll_interval_sec": 0.1,
    "servo_map": ["right_shoulder_roll", "right_shoulder_flex", ...]
  },
  "actions": {
    "Forward": {
      "frame_count": 97,
      "frames": [
        {
          "t": 0.001,
          "servos": {
            "LeftAnkleFB": 58,
            "LeftAnkleUD": 98,
            "LeftElbowFlex": 34,
            "LeftHipFB": 135,
            "LeftHipLR": 82,
            "LeftKneeFlex": 132,
            "LeftShoulderFlex": 38,
            "LeftShoulderRoll": 80,
            "NeckLR": 90,
            "RightAnkleFB": 131,
            "RightAnkleUD": 100,
            "RightElbowFlex": 148,
            "RightHipFB": 57,
            "RightHipLR": 81,
            "RightKneeFlex": 51,
            "RightShoulderFlex": 144,
            "RightShoulderRoll": 73
          }
        }
        // ... thêm frames
      ]
    }
    // ... thêm actions
  }
}
```

### 39 Actions có trong file

| Action | Frames | Thời lượng |
|---|---|---|
| Forward | 97 | 30.82s |
| Backward | 57 | 17.21s |
| TurnLeft | 13 | 3.72s |
| TurnRight | 11 | 3.67s |
| OneStepForward | 11 | 3.22s |
| OneStepBackward | 9 | 2.75s |
| OneStepTurnLeft | 17 | 4.81s |
| OneStepTurnRight | 12 | 3.56s |
| OneStepMoveLeft | 14 | 3.81s |
| OneStepMoveRight | 13 | 3.85s |
| Move_fast | 57 | 22.10s |
| Stop | 4 | 0.93s |
| Reset | 1 | 0.00s |
| RaiseRightHand | 4 | 0.88s |
| Hug | 11 | 3.21s |
| Victory | 17 | 4.51s |
| GetUp | 89 | 30.14s |
| PushUp | 94 | 30.07s |
| GetupRear | 26 | 7.95s |
| EnterEnergySavingSquat | 6 | 1.69s |
| ExitEnergySavingReset | 8 | 2.33s |
| Football_LKick | 4 | 1.30s |
| Football_RKick | 4 | 0.84s |
| Football_LShoot | 5 | 1.75s |
| Football_RShoot | 5 | 1.20s |
| GoalKeeper1 | 11 | 3.76s |
| GoalKeeper2 | 11 | 3.47s |
| Football_LKeep | 6 | 1.76s |
| Football_RKeep | 8 | 2.35s |
| LeftTackle | 9 | 2.28s |
| RightTackle | 11 | 2.96s |
| Left slide tackle | 11 | 2.96s |
| LeftSidePunch | 7 | 1.79s |
| RightSidePunch | 7 | 1.70s |
| LeftHitForward | 8 | 2.10s |
| RightHitForward | 7 | 2.18s |
| Fight_LSideHit | 7 | 1.98s |
| Fight_RSideHit | 8 | 1.99s |

### 17 Servo — tên, range, và neutral

| Servo key trong JSON | Joint thực tế | Min | Max | Neutral (~đứng thẳng) |
|---|---|---|---|---|
| `LeftShoulderRoll` | Vai trái (roll) | 0 | 180 | 101 |
| `LeftShoulderFlex` | Vai trái (flex/pitch) | 1 | 180 | 43 |
| `LeftElbowFlex` | Khuỷu tay trái | 0 | 178 | 51 |
| `RightShoulderRoll` | Vai phải (roll) | 0 | 180 | 79 |
| `RightShoulderFlex` | Vai phải (flex/pitch) | 2 | 180 | 137 |
| `RightElbowFlex` | Khuỷu tay phải | 0 | 180 | 129 |
| `LeftHipLR` | Hông trái (yaw/LR) | 74 | 174 | 95 |
| `LeftHipFB` | Hông trái (pitch/FB) | 0 | 165 | 124 |
| `LeftKneeFlex` | Gối trái | 18 | 180 | 120 |
| `LeftAnkleFB` | Cổ chân trái (FB) | 0 | 143 | 60 |
| `LeftAnkleUD` | Cổ chân trái (UD) | 30 | 109 | 86 |
| `RightHipLR` | Hông phải (yaw/LR) | 0 | 109 | 83 |
| `RightHipFB` | Hông phải (pitch/FB) | 15 | 180 | 55 |
| `RightKneeFlex` | Gối phải | 0 | 161 | 57 |
| `RightAnkleFB` | Cổ chân phải (FB) | 27 | 180 | 119 |
| `RightAnkleUD` | Cổ chân phải (UD) | 73 | 150 | 93 |
| `NeckLR` | Cổ xoay (yaw) | 88 | 91 | 89 |

**Quy tắc convert servo value → góc 3D:**
- Tất cả servo dùng đơn vị **độ (0–180)** của servo horn
- Neutral pose (đứng thẳng) = các giá trị neutral trong bảng trên
- Convert sang radian để dùng với Three.js: `rad = (value - neutral) * Math.PI / 180`
- Chiều quay cần thử nghiệm và điều chỉnh cho từng joint

---

## Yêu cầu kỹ thuật

### Stack công nghệ
- **Three.js r128** (từ CDN: `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`)
- **Không dùng GLTFLoader** — xây model bằng Three.js primitives (BoxGeometry, CylinderGeometry, SphereGeometry)
- Không cần file ngoài, không cần server. Toàn bộ trong 1 file HTML

### Dữ liệu servo nhúng trực tiếp
Nhúng toàn bộ nội dung của `servo_recording.json` vào trong thẻ `<script>` như sau:

```html
<script>
const SERVO_DATA = { /* toàn bộ JSON ở đây */ };
</script>
```

### Xây dựng mô hình robot 3D bằng primitives

Dùng Three.js để xây humanoid skeleton gồm các segment sau. Kết nối bằng `Object3D` parent-child (không phải SkinnedMesh):

```
ROOT (hips)
├── Waist
│   └── Torso
│       ├── NeckBase → Head
│       ├── LeftShoulderJoint → LeftUpperArm → LeftElbowJoint → LeftForearm → LeftHand
│       └── RightShoulderJoint → RightUpperArm → RightElbowJoint → RightForearm → RightHand
├── LeftHipJoint → LeftThigh → LeftKneeJoint → LeftShin → LeftAnkleJoint → LeftFoot
└── RightHipJoint → RightThigh → RightKneeJoint → RightShin → RightAnkleJoint → RightFoot
```

Gợi ý kích thước (có thể điều chỉnh cho cân đối):
- Torso: 0.25w × 0.35h × 0.15d
- Upper arm / Forearm: cylinder r=0.04, h=0.22
- Thigh / Shin: cylinder r=0.055, h=0.28
- Head: sphere r=0.1
- Foot: box 0.12 × 0.05 × 0.18

### Mapping servo → joint rotation

```javascript
const SERVO_NEUTRAL = {
  LeftShoulderRoll: 101, LeftShoulderFlex: 43, LeftElbowFlex: 51,
  RightShoulderRoll: 79, RightShoulderFlex: 137, RightElbowFlex: 129,
  LeftHipLR: 95, LeftHipFB: 124, LeftKneeFlex: 120,
  LeftAnkleFB: 60, LeftAnkleUD: 86,
  RightHipLR: 83, RightHipFB: 55, RightKneeFlex: 57,
  RightAnkleFB: 119, RightAnkleUD: 93,
  NeckLR: 89
};

function servoToRad(value, neutral) {
  return (value - neutral) * Math.PI / 180;
}

function applyFrame(frame) {
  const s = frame.servos;
  const r = (key) => servoToRad(s[key], SERVO_NEUTRAL[key]);

  leftShoulderJoint.rotation.z  =  r('LeftShoulderRoll');
  leftShoulderJoint.rotation.x  =  r('LeftShoulderFlex');
  leftElbowJoint.rotation.x     =  r('LeftElbowFlex');

  rightShoulderJoint.rotation.z = -r('RightShoulderRoll');
  rightShoulderJoint.rotation.x =  r('RightShoulderFlex');
  rightElbowJoint.rotation.x    =  r('RightElbowFlex');

  leftHipJoint.rotation.y  =  r('LeftHipLR');
  leftHipJoint.rotation.x  =  r('LeftHipFB');
  leftKneeJoint.rotation.x =  r('LeftKneeFlex');
  leftAnkleJoint.rotation.x = r('LeftAnkleFB');
  leftAnkleJoint.rotation.z = r('LeftAnkleUD');

  rightHipJoint.rotation.y  = -r('RightHipLR');
  rightHipJoint.rotation.x  =  r('RightHipFB');
  rightKneeJoint.rotation.x =  r('RightKneeFlex');
  rightAnkleJoint.rotation.x = r('RightAnkleFB');
  rightAnkleJoint.rotation.z = r('RightAnkleUD');

  neckJoint.rotation.y = r('NeckLR');
}
```

### Animation playback engine

```javascript
class AnimationPlayer {
  constructor(frames) {
    this.frames = frames;          // mảng frame từ JSON
    this.startTime = null;
    this.currentIndex = 0;
    this.playing = false;
    this.loop = true;              // loop mặc định
    this.onComplete = null;
  }

  play() {
    this.startTime = performance.now();
    this.currentIndex = 0;
    this.playing = true;
  }

  stop() { this.playing = false; }

  // Gọi trong requestAnimationFrame loop
  update() {
    if (!this.playing || !this.frames.length) return;

    const elapsed = (performance.now() - this.startTime) / 1000; // giây
    const totalDuration = this.frames[this.frames.length - 1].t;

    if (elapsed >= totalDuration) {
      if (this.loop) {
        this.startTime = performance.now(); // restart
      } else {
        this.playing = false;
        applyFrame(this.frames[this.frames.length - 1]); // giữ pose cuối
        if (this.onComplete) this.onComplete();
        return;
      }
    }

    // Tìm 2 frame xung quanh elapsed để interpolate
    let frameA = this.frames[0], frameB = this.frames[0];
    for (let i = 0; i < this.frames.length - 1; i++) {
      if (this.frames[i].t <= elapsed && this.frames[i+1].t >= elapsed) {
        frameA = this.frames[i];
        frameB = this.frames[i+1];
        break;
      }
    }

    // Linear interpolation giữa 2 frames
    const span = frameB.t - frameA.t;
    const alpha = span > 0 ? (elapsed - frameA.t) / span : 0;
    const interpolatedServos = {};
    for (const key of Object.keys(frameA.servos)) {
      interpolatedServos[key] = frameA.servos[key] + (frameB.servos[key] - frameA.servos[key]) * alpha;
    }
    applyFrame({ servos: interpolatedServos });
  }
}
```

---

## Yêu cầu UI

### Layout
- Canvas 3D chiếm **70% bên trái** màn hình
- Panel điều khiển **30% bên phải**
- Nền tối (dark theme), robot màu sáng tương phản

### Panel điều khiển phải có
1. **Danh sách 39 actions** — dạng list có thể click, hiển thị tên action
2. **Khi click một action:**
   - Highlight action đang chạy
   - Phát animation tương ứng (không loop, chạy 1 lần rồi dừng ở pose cuối)
   - Hiện thanh progress bar chạy theo thời gian thực
   - Hiện tên action đang chạy và thời gian `0.0s / 3.2s`
3. **Nút Play All** — tự động chạy lần lượt từng action trong danh sách, khi action xong mới chuyển sang action tiếp theo
4. **Nút Loop** (toggle) — bật/tắt loop cho action hiện tại
5. **Nút Reset** — về pose đứng thẳng (neutral)

### Camera controls
- **OrbitControls** KHÔNG có sẵn trong Three.js r128 CDN — implement thủ công:
  - **Drag chuột trái**: xoay camera quanh robot
  - **Scroll**: zoom in/out
  - Camera mặc định: nhìn từ phía trước hơi cao (position: 0, 1.5, 3)
  - Target: trung tâm robot (0, 0.8, 0)

### Lighting
- AmbientLight (0x404040, intensity 0.5)
- DirectionalLight từ trên (0xffffff, intensity 0.8)
- HemisphereLight sky/ground để tạo chiều sâu

### Sàn nhà
- GridHelper + PlaneGeometry dưới chân robot, màu tối nhẹ

---

## Yêu cầu chất lượng

1. **Smooth interpolation** — bắt buộc dùng linear interpolation giữa các frames (không nhảy cóc)
2. **Timing chính xác** — dùng `frame.t` thực tế (không phải fixed FPS), vì frames không đều nhau
3. **"Play All" phải đợi action xong** — dùng `onComplete` callback, không dùng setTimeout với thời gian cố định
4. **Robot phải đứng thẳng** ở trạng thái idle (không bị vặn vẹo kỳ lạ)
5. **Không bị giật** khi chuyển action — fade về neutral pose trong 0.3s trước khi chạy action mới

---

## File output

Một file `yanshee_3d_sim.html` duy nhất, tự chạy được khi mở bằng browser (Chrome/Firefox). Toàn bộ JS và CSS inline trong file, không cần kết nối internet ngoài CDN Three.js.

Nhúng dữ liệu từ `servo_recording.json` trực tiếp vào file tại phần:
```html
<script>
const SERVO_DATA = /* DÁN TOÀN BỘ NỘI DUNG servo_recording.json VÀO ĐÂY */;
</script>
```
