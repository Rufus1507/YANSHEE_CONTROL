# Prompt: Fix 3 lỗi còn lại trong yanshee_3d_sim.html

## Bối cảnh

File `yanshee_3d_sim.html` đã được sửa theo prompt trước (5 lỗi về neutral, negate, pivot, chiều cao, tỉ lệ). Sau khi kiểm tra kỹ bằng cách tính toán từ data thực tế, vẫn còn **3 lỗi nghiêm trọng** khiến robot đi loạn. Dưới đây là phân tích cụ thể từng lỗi và cách sửa chính xác.

---

## Lỗi A — SERVO_NEUTRAL sai ở 3 servo quan trọng nhất

### Vấn đề

Code hiện tại đang dùng:
```javascript
const SERVO_NEUTRAL = {
  LeftKneeFlex:  152,   // SAI
  LeftAnkleFB:    38,   // SAI  
  RightKneeFlex:  27,   // SAI
  RightAnkleFB:  142,   // gần đúng nhưng không chính xác
  LeftHipFB:     130,   // lệch 10 so với thực
  RightHipFB:     50,   // lệch 10 so với thực
  // các servo còn lại đúng rồi
};
```

Lý do sai: code lấy giá trị từ frame đầu của action `Reset` là chưa đủ chuẩn, hoặc dùng trung bình thống kê. Tôi đã đọc trực tiếp từ file `servo_recording.json`, action `Reset` frame duy nhất chứa tư thế idle thực sự của robot:

```json
{
  "LeftAnkleFB": 70, "LeftAnkleUD": 90, "LeftElbowFlex": 15,
  "LeftHipFB": 120, "LeftHipLR": 90, "LeftKneeFlex": 104,
  "LeftShoulderFlex": 40, "LeftShoulderRoll": 90, "NeckLR": 90,
  "RightAnkleFB": 110, "RightAnkleUD": 90, "RightElbowFlex": 165,
  "RightHipFB": 60, "RightHipLR": 90, "RightKneeFlex": 76,
  "RightShoulderFlex": 140, "RightShoulderRoll": 90
}
```

**Hậu quả của neutral sai:**
- `LeftKneeFlex=152` thay vì `104`: delta khi đứng thẳng = `(104-152) * π/180 = -0.84 rad` → gối trái bị gập ~48° ngay từ đầu
- `LeftAnkleFB=38` thay vì `70`: delta = `(70-38) * π/180 = +0.56 rad` → cổ chân luôn dorsiflexed ~32° → bàn chân chỉ xuống
- `RightKneeFlex=27` thay vì `76`: delta = `(76-27) * π/180 = +0.855 rad` → gối phải gập ~49° theo chiều ngược

### Cách sửa — chỉ thay đúng object SERVO_NEUTRAL (tìm bằng `const SERVO_NEUTRAL`):

```javascript
const SERVO_NEUTRAL = {
  LeftShoulderRoll:  90,  LeftShoulderFlex:  40,  LeftElbowFlex:  15,
  RightShoulderRoll: 90,  RightShoulderFlex: 140, RightElbowFlex: 165,
  LeftHipLR:   90,  LeftHipFB:   120,  LeftKneeFlex:  104,
  LeftAnkleFB:  70,  LeftAnkleUD:  90,
  RightHipLR:  90,  RightHipFB:    60,  RightKneeFlex:  76,
  RightAnkleFB: 110, RightAnkleUD:  90,
  NeckLR: 90
};
```

---

## Lỗi B — HipFB không cần negate — nhưng KneeFlex và AnkleFB cần negate cho Right side

### Vấn đề

Tôi đã tính phase của từng servo trong action `Forward` (đi bộ thẳng) dùng neutral đúng từ Lỗi A:

**HipFB — KHÔNG cần negate (đúng rồi):**
Với neutral đúng (120/60), Left và Right HipFB đã tự nhiên đối pha 8/8 frames → code hiện tại đúng, KHÔNG cần sửa.

**KneeFlex — CẦN negate Right:**
```
Forward frame 0: LeftKnee = -0.349 rad, RightKnee = +0.419 rad
→ 2 gối gập NGƯỢC CHIỀU NHAU trong cùng 1 bước = robot bị "split"
```
Gối luôn phải gập cùng hướng (âm = gập). RightKneeFlex cần được negate.

**AnkleFB — CẦN negate Right:**
```
Forward frame 0: L_ankle delta = +20,  R_ankle delta = -11
→ Left cổ chân dorsiflexed (+), Right plantarflexed (-) = 2 bàn chân chỉ theo chiều khác nhau
```
Cần negate RightAnkleFB để 2 cổ chân phối hợp đúng.

### Cách sửa — thay toàn bộ hàm applyFrame:

```javascript
function applyFrame(frame) {
  const s = frame.servos;
  const r = (key, sign = 1) =>
    s[key] !== undefined ? sign * servoToRad(s[key], SERVO_NEUTRAL[key]) : 0;

  // ── Left Arm ──────────────────────────────────────────────────────────────
  leftShoulderJoint.rotation.z  =  r('LeftShoulderRoll');   // abduction → đối xứng
  leftShoulderJoint.rotation.x  =  r('LeftShoulderFlex');   // flex → không negate
  leftElbowJoint.rotation.x     =  r('LeftElbowFlex');

  // ── Right Arm — chỉ negate Roll ───────────────────────────────────────────
  rightShoulderJoint.rotation.z  = r('RightShoulderRoll', -1); // mirror abduction
  rightShoulderJoint.rotation.x  = r('RightShoulderFlex');     // không negate
  rightElbowJoint.rotation.x     = r('RightElbowFlex');        // không negate

  // ── Left Leg ──────────────────────────────────────────────────────────────
  leftHipJoint.rotation.z   =  r('LeftHipLR');     // lateral → đối xứng
  leftHipJoint.rotation.x   =  r('LeftHipFB');     // sagittal → không negate (đã anti-phase tự nhiên)
  leftKneeJoint.rotation.x  =  r('LeftKneeFlex');  // gập gối
  leftAnkleJoint.rotation.x =  r('LeftAnkleFB');   // cổ chân
  leftAnkleJoint.rotation.z =  r('LeftAnkleUD');   // inversion → đối xứng

  // ── Right Leg ─────────────────────────────────────────────────────────────
  rightHipJoint.rotation.z   = r('RightHipLR', -1);  // mirror lateral
  rightHipJoint.rotation.x   = r('RightHipFB');       // không negate (đã anti-phase tự nhiên)
  rightKneeJoint.rotation.x  = r('RightKneeFlex', -1); // ← PHẢI negate: servo gối phải mount ngược
  rightAnkleJoint.rotation.x = r('RightAnkleFB', -1);  // ← PHẢI negate: servo cổ chân phải mount ngược
  rightAnkleJoint.rotation.z = r('RightAnkleUD', -1);  // mirror inversion

  // ── Neck ──────────────────────────────────────────────────────────────────
  neckJoint.rotation.y = r('NeckLR');
}
```

---

## Lỗi C — robotRoot.y cần điều chỉnh nhỏ do neutral pose thực có gối hơi gập

### Vấn đề

Với neutral mới (`LeftKneeFlex=104`, `RightKneeFlex=76`), robot trong tư thế idle **không đứng hoàn toàn thẳng gối** — đây là đặc điểm của Yanshee thực (gối hơi gập nhẹ khi đứng). Điều này có nghĩa chân chiếm chiều cao thực tế ít hơn khi thẳng hoàn toàn.

Ước tính: gối gập trung bình ~15° → chiều cao chân giảm khoảng 0.03–0.04m

### Cách sửa — chỉ đổi 1 dòng:

```javascript
// Tìm dòng: robotRoot.position.set(0, 0.56, 0);
// Đổi thành:
robotRoot.position.set(0, 0.52, 0);
```

---

## Tóm tắt — chỉ cần thay 3 chỗ trong file

**Chỗ 1** — tìm `const SERVO_NEUTRAL` → thay toàn bộ object bằng giá trị mới ở Lỗi A.

**Chỗ 2** — tìm `function applyFrame` → thay toàn bộ hàm bằng code ở Lỗi B (chú ý 2 dòng có negate mới: `RightKneeFlex, -1` và `RightAnkleFB, -1`).

**Chỗ 3** — tìm `robotRoot.position.set(0, 0.56, 0)` → đổi `0.56` thành `0.52`.

**Không thay đổi** bất cứ thứ gì khác: model geometry, AnimationPlayer, UI, camera, fade logic.

---

## Kiểm tra sau khi sửa

1. **Nhấn Reset** → robot phải đứng tư thế tự nhiên với gối hơi gập nhẹ, 2 chân chạm sàn grid, tay xuôi hai bên.

2. **Chạy `Forward`** → 2 chân phải đan xen đúng nhịp bước, 2 tay đánh nhẹ ngược chiều chân cùng bên.

3. **Chạy `RaiseRightHand`** → chỉ tay phải giơ lên, tay trái không bị ảnh hưởng.

4. **Chạy `Victory`** → 2 tay giơ lên đối xứng.

5. **Chạy `Football_RKick`** → chân phải đá, chân trái giữ thăng bằng.

Nếu một động tác nào đó bị ngược chiều dọc (ví dụ tay giơ xuống thay vì lên), chỉ cần đổi dấu của đúng 1 servo đó trong `applyFrame` — không sửa logic chung.
