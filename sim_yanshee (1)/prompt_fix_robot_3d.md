# Prompt: Fix robot 3D Yanshee bị chuyển động loạn xạ

## Bối cảnh

Tôi có file `yanshee_3d_sim.html` — mô phỏng robot Yanshee bằng Three.js r128 với dữ liệu servo thực từ robot. Robot hiển thị được nhưng **chuyển động loạn xạ, các khớp bị vặn sai hướng**. Dưới đây là phân tích lỗi cụ thể và yêu cầu sửa.

---

## Phân tích 5 lỗi cần sửa

---

### Lỗi 1 — Neutral pose sai → robot đứng vẹo ngay từ đầu

**Chỗ sai trong code hiện tại (dòng ~15887):**
```javascript
const SERVO_NEUTRAL = {
  LeftShoulderRoll: 101, LeftShoulderFlex: 43,  LeftElbowFlex: 51,
  RightShoulderRoll: 79, RightShoulderFlex: 137, RightElbowFlex: 129,
  LeftHipLR: 95,  LeftHipFB: 124,  LeftKneeFlex: 120,
  LeftAnkleFB: 60, LeftAnkleUD: 86,
  RightHipLR: 83, RightHipFB: 55,  RightKneeFlex: 57,
  RightAnkleFB: 119, RightAnkleUD: 93,
  NeckLR: 89
};
```

**Vấn đề:** Neutral được tính bằng cách lấy trung bình của TẤT CẢ actions, kể cả các động tác như `PushUp`, `GetUp`, `Football_LKick` — làm lệch hẳn so với tư thế đứng thẳng thực tế.

**Cách sửa:** Thay bằng giá trị neutral đọc trực tiếp từ frame đầu tiên của action `Reset` hoặc `Stop` (những action này là tư thế idle thực sự của robot):

```javascript
const SERVO_NEUTRAL = {
  // Lấy từ frame đầu của action "Reset" trong servo_recording.json
  LeftShoulderRoll:  90,  LeftShoulderFlex:  40,  LeftElbowFlex:  15,
  RightShoulderRoll: 90,  RightShoulderFlex: 140, RightElbowFlex: 165,
  LeftHipLR:   90,  LeftHipFB:   130, LeftKneeFlex:   152,
  LeftAnkleFB:  38,  LeftAnkleUD:  90,
  RightHipLR:  90,  RightHipFB:   50,  RightKneeFlex:  27,
  RightAnkleFB: 142, RightAnkleUD: 90,
  NeckLR: 90
};
```

---

### Lỗi 2 — Right side không cần negate toàn bộ

**Chỗ sai trong code hiện tại (dòng ~16134):**
```javascript
const rR = (key) => s[key] !== undefined ? -servoToRad(s[key], SERVO_NEUTRAL[key]) : 0;

// Áp dụng negate cho TẤT CẢ right joints:
rightShoulderJoint.rotation.z  = rR('RightShoulderRoll');
rightShoulderJoint.rotation.x  = rR('RightShoulderFlex');
rightElbowJoint.rotation.x     = rR('RightElbowFlex');
rightHipJoint.rotation.z       = rR('RightHipLR');
rightHipJoint.rotation.x       = rR('RightHipFB');
rightKneeJoint.rotation.x      = rR('RightKneeFlex');
rightAnkleJoint.rotation.x     = rR('RightAnkleFB');
rightAnkleJoint.rotation.z     = rR('RightAnkleUD');
```

**Vấn đề:** Không phải mọi right joint đều cần negate. Chỉ những joint nằm trên trục đối xứng trái/phải mới cần negate. Quy tắc cụ thể:

- `ShoulderRoll` (abduction): **negate** — tay trái giơ lên +Z, tay phải giơ lên là -Z trong world space
- `ShoulderFlex` (swing trước/sau): **KHÔNG negate** — cả 2 tay đều swing theo cùng hướng X
- `ElbowFlex`: **KHÔNG negate** — cả 2 khuỷu đều gập theo cùng hướng
- `HipLR` (sway ngang): **negate** — đối xứng
- `HipFB` (bước chân): **KHÔNG negate** — cả 2 chân swing theo cùng X
- `KneeFlex`: **KHÔNG negate**
- `AnkleFB`: **KHÔNG negate**
- `AnkleUD`: **negate** — đối xứng

**Cách sửa:**
```javascript
function applyFrame(frame) {
  const s = frame.servos;
  const r = (key, sign = 1) =>
    s[key] !== undefined ? sign * servoToRad(s[key], SERVO_NEUTRAL[key]) : 0;

  // Left Arm
  leftShoulderJoint.rotation.z  =  r('LeftShoulderRoll');   // abduction
  leftShoulderJoint.rotation.x  =  r('LeftShoulderFlex');   // flex
  leftElbowJoint.rotation.x     =  r('LeftElbowFlex');

  // Right Arm — chỉ negate Roll (abduction), không negate Flex/Elbow
  rightShoulderJoint.rotation.z  = r('RightShoulderRoll', -1); // mirror
  rightShoulderJoint.rotation.x  = r('RightShoulderFlex');     // KHÔNG mirror
  rightElbowJoint.rotation.x     = r('RightElbowFlex');        // KHÔNG mirror

  // Left Leg
  leftHipJoint.rotation.z   =  r('LeftHipLR');    // lateral — mirror
  leftHipJoint.rotation.x   =  r('LeftHipFB');    // sagittal
  leftKneeJoint.rotation.x  =  r('LeftKneeFlex');
  leftAnkleJoint.rotation.x =  r('LeftAnkleFB');
  leftAnkleJoint.rotation.z =  r('LeftAnkleUD');  // inversion

  // Right Leg — chỉ negate HipLR và AnkleUD
  rightHipJoint.rotation.z   = r('RightHipLR', -1);  // mirror
  rightHipJoint.rotation.x   = r('RightHipFB');       // KHÔNG mirror
  rightKneeJoint.rotation.x  = r('RightKneeFlex');    // KHÔNG mirror
  rightAnkleJoint.rotation.x = r('RightAnkleFB');     // KHÔNG mirror
  rightAnkleJoint.rotation.z = r('RightAnkleUD', -1); // mirror

  // Neck
  neckJoint.rotation.y = r('NeckLR');
}
```

---

### Lỗi 3 — Pivot point sai trên cánh tay → tay xoay quanh trung tâm thay vì khớp vai

**Chỗ sai trong code hiện tại (dòng ~16013):**
```javascript
const leftShoulderJoint = new THREE.Object3D();
leftShoulderJoint.position.set(0.155, 0.12, 0);  // đặt ở cạnh torso
torso.add(leftShoulderJoint);

const leftUpperArm = makeCylinder(0.035, 0.04, 0.22, MAT_LIMB);
leftUpperArm.position.set(0, -0.11, 0);  // ← center của cylinder ở -0.11
leftShoulderJoint.add(leftUpperArm);
```

**Vấn đề:** Cylinder height=0.22, center tại -0.11 là đúng về mặt hình học. NHƯNG `leftShoulderJoint` position y=0.12 đặt tại **giữa torso** thay vì **đỉnh torso**. Khi rotate, toàn bộ arm xoay quanh điểm giữa torso chứ không phải khớp vai thực sự.

**Cách sửa:** Đặt `shoulderJoint` tại đỉnh torso (y = +0.17, tức là top edge của torso box):
```javascript
// Torso cao 0.34, center tại y=0.17 → top edge tại 0.17 + 0.17 = 0.34 từ waist
// Shoulder nên ở gần top torso, khoảng y = +0.13 (tính từ torso center)
const leftShoulderJoint = new THREE.Object3D();
leftShoulderJoint.position.set(0.14, 0.13, 0);  // x ra cạnh vai, y lên gần đỉnh torso
torso.add(leftShoulderJoint);

// Upper arm treo xuống từ shoulder joint
const leftUpperArm = makeCylinder(0.035, 0.04, 0.22, MAT_LIMB);
leftUpperArm.position.set(0, -0.11, 0);  // center ở giữa arm, treo xuống từ joint
leftShoulderJoint.add(leftUpperArm);

// Elbow joint ở cuối upper arm
const leftElbowJoint = new THREE.Object3D();
leftElbowJoint.position.set(0, -0.22, 0);  // cuối upper arm
leftShoulderJoint.add(leftElbowJoint);
```

Tương tự cho right arm với `position.set(-0.14, 0.13, 0)`.

---

### Lỗi 4 — Hip joint sai → chân xoay quanh giữa hông thay vì ổ khớp háng

**Chỗ sai trong code hiện tại (dòng ~16055):**
```javascript
const leftHipJoint = new THREE.Object3D();
leftHipJoint.position.set(0.06, -0.05, 0);  // y = -0.05 → quá cao, gần giữa hông
hips.add(leftHipJoint);
```

**Vấn đề:** `hips` box cao 0.1. Bottom edge của hips là y = -0.05. Hip joint đặt tại y = -0.05 đúng là bottom edge, nhưng `robotRoot` được đặt ở y = 0.95 và chân cao 0.28 + 0.26 = 0.54 → tổng từ ground = 0.95 - 0.05 - 0.54 = 0.36 → robot nổi trên sàn hoặc chân xuyên sàn.

**Cách sửa:** Tính lại chiều cao toàn thân và đặt robotRoot đúng:
```javascript
// Chiều cao từ foot đến hip:
// foot: 0.05 height, ankle đặt ở bottom shin
// shin: 0.26, knee ở bottom thigh  
// thigh: 0.28
// Tổng leg height ≈ 0.05 + 0.26 + 0.28 = 0.59

// robotRoot nên ở y = leg_height + hips_half = 0.59 + 0.05 = 0.64
robotRoot.position.set(0, 0.64, 0);

// Hip joints ở bottom của hips box
const leftHipJoint = new THREE.Object3D();
leftHipJoint.position.set(0.065, -0.05, 0);  // bottom edge của hips
hips.add(leftHipJoint);

const rightHipJoint = new THREE.Object3D();
rightHipJoint.position.set(-0.065, -0.05, 0);
hips.add(rightHipJoint);
```

---

### Lỗi 5 — Tỉ lệ cơ thể không giống Yanshee thực

**Vấn đề:** Robot Yanshee thực tế có đặc điểm:
- Thân ngắn, vai hẹp (không phải người lớn)  
- Đầu to hơn so với tỉ lệ người  
- Chân tương đối dài so với thân

**Sửa lại tỉ lệ cho giống Yanshee hơn:**

```javascript
// Hips: rộng hơn, dẹt hơn
const hips = makeBox(0.20, 0.08, 0.14, MAT_BODY);

// Torso: ngắn hơn, hơi rộng hơn (Yanshee có ngực rộng)
const torso = makeBox(0.26, 0.28, 0.15, MAT_BODY);
torso.position.set(0, 0.14, 0);  // nhích lên vì torso ngắn hơn

// Head: to hơn một chút so với thân (đặc trưng robot mini)
const head = makeSphere(0.115, MAT_HEAD);

// Vai: thêm sphere joint để trông giống robot hơn
const leftShoulderBall = makeSphere(0.048, MAT_JOINT);
leftShoulderBall.position.set(0, 0, 0);
leftShoulderJoint.add(leftShoulderBall);

// Upper arm: hơi ngắn hơn (Yanshee tay ngắn)
const leftUpperArm = makeCylinder(0.033, 0.038, 0.19, MAT_LIMB);

// Thigh: hơi ngắn hơn
const leftThigh = makeCylinder(0.048, 0.053, 0.24, MAT_LIMB);

// Shin: tương đương thigh
const leftShin = makeCylinder(0.038, 0.048, 0.23, MAT_LIMB);

// Foot: nhỏ hơn (Yanshee chân nhỏ)
const leftFoot = makeBox(0.10, 0.04, 0.15, MAT_FOOT);
leftFoot.position.set(0.01, -0.02, 0.02);  // lệch nhẹ ra ngoài và về trước
```

---

## Tóm tắt những gì cần sửa

**Chỉ sửa trong phần JavaScript**, không thay đổi HTML/CSS, không thay đổi data, không thay đổi UI:

1. **Thay `SERVO_NEUTRAL`** bằng giá trị từ frame đầu của action `Reset` như đã nêu trên.

2. **Thay toàn bộ hàm `applyFrame`** với logic negate đúng (chỉ negate Roll và LR, không negate Flex).

3. **Sửa `leftShoulderJoint` và `rightShoulderJoint` position** — y lên +0.13 (gần đỉnh torso).

4. **Sửa `robotRoot.position.y`** từ 0.95 xuống 0.64 và kiểm tra robot đứng đúng trên sàn grid.

5. **Sửa tỉ lệ robot** theo gợi ý trên cho giống Yanshee thực tế hơn. Thêm sphere tại mỗi shoulder joint và knee joint để nhìn "có khớp" rõ ràng hơn.

6. **KHÔNG thay đổi** AnimationPlayer, camera controls, UI, fade logic — những phần này hoạt động đúng.

---

## Kiểm tra sau khi sửa

Sau khi sửa, bấm Reset và kiểm tra:
- Robot đứng thẳng, 2 chân chạm sàn, tay xuôi tự nhiên
- Chạy action `Forward` → 2 chân phải đan xen nhau bước tới, tay đánh nhẹ
- Chạy action `RaiseRightHand` → tay phải giơ lên, tay trái không bị ảnh hưởng
- Chạy action `Victory` → 2 tay giơ lên theo hướng đối xứng
- Chạy action `Fight_RSideHit` → chân phải đá sang bên

Nếu một action nào đó bị ngược chiều (ví dụ tay giơ xuống thay vì giơ lên), chỉ cần đổi dấu của đúng servo đó trong `applyFrame`, không sửa logic chung.
