---
name: loop-architect
description: >-
  Principle-first, scale-adaptive Loop Engineering & Harness Engineering architect for any autonomous task: coding/bug-fixing, metric optimization (hill-climbing), browser/web automation, or general batch/research loops. Checks repo readiness, selects right-sized loop scale (S/M/L), designs verification sensors, flexible rules, helper tools, and anti-compact memory without forcing rigid boilerplate.
  ใช้สกิลนี้เมื่อผู้ใช้ขอออกแบบแผน loop, ทำ loop engineering / harness engineering, เช็กความพร้อมของ repo ก่อนวนลูป, หรือวางระบบรันงานวนซ้ำอัตโนมัติ (งานแก้โค้ด, ปรับจูนตัวเลข, เข้าเว็บทำงานซ้ำ, หรืองานทั่วไป)
---

# Loop Architect — ออกแบบระบบ Loop Engineering แบบยึดหลักการและปรับขนาดตามงาน

> **แก่นความคิด:** $\text{Agent} = \text{Model} + \text{Harness}$ — อย่าบังคับโครงสร้างโฟลเดอร์หรือ Subagent ชุดเดียวกับทุกงาน ให้วิเคราะห์งานจริงแล้ว **หยิบเฉพาะองค์ประกอบที่คุ้มค่า** ตามหลักการสากลด้านล่าง

---

## ขั้นตอนการทำงาน (Workflow)

### 1. วินิจฉัยงานและความพร้อมของพื้นที่ทำงาน (Diagnose First)
ก่อนออกแบบลูป ให้สำรวจสั้นๆ (ห้ามเดา):
- **ประเภทงาน:** (A) แก้โค้ด/UI, (B) ปรับจูนตัวเลข/ประสิทธิภาพ (Hill-Climbing), (C) เข้าเว็บทำงานวนซ้ำ (Browser Automation), หรือ (D) งานทั่วไป/เอกสาร/Batch Research
- **ความยาวและความเสี่ยง:** คาดว่าต้องวนกี่รอบ? มีโอกาสชน `/compact` หลายรอบไหม? ความเสียหายถ้าพลาดสูงแค่ไหน?
- **Repo Readiness Check:** มี Git ไหม? `.gitignore` กันไฟล์ชั่วคราวแล้วหรือยัง? มีเครื่องมือรัน/เทสหรือ `browser` subagent พร้อมไหม? เอกสาร `.md` (`AGENTS.md`, `docs/`) รกหรือขัดกับโค้ดจริงไหม?
  - *หาก `.md` รก ซ้ำซ้อน หรือล้าสมัย:* แนะนำให้ผู้ใช้รันสกิล **`repo-hygiene`** เคลียร์ก่อนเริ่มลูป

### 2. เลือกขนาดลูปให้พอดีงาน (Scale S / M / L — ห้าม Over-Engineer!)
| ขนาด | เหมาะกับงานแบบไหน | องค์ประกอบที่ควรเตรียม (หยิบเท่าที่จำเป็น) |
|---|---|---|
| **Scale S** *(เล็ก / สั้น)* | งานเว็บ 10–50 รายการ, สคริปต์สั้น, ลูปทั่วไปไม่เกิน 2–4 รอบ, โฟลเดอร์ไม่มี Git | ไฟล์สถานะ/คิว 1 ไฟล์ (`queue.json` / `state.md`) + เกณฑ์หยุดชัด + ตัวตรวจผล 1 ชั้น + กฎหยุดฉุกเฉิน **(ไม่ต้องสร้าง Subagent หรือโฟลเดอร์ docs หลายไฟล์)** |
| **Scale M** *(กลาง)* | แก้โค้ดหลายไฟล์, ปรับจูนคะแนน/ความเร็วแบบ `autoresearch` (4–8 รอบ) | ตัววัดผล/Harness ที่แยกอิสระ (Read-Only Sensor) + `STATE.md` กระชับ + `git checkpoint` (Keep/Revert ตามผลจริง) + Fast Local Loop |
| **Scale L** *(ใหญ่ / หลายเฟส)* | งานระดับ Repo ซับซ้อน, เสี่ยง `/compact` 4+ รอบ, ต้องตรวจทั้งโค้ด+UI+Export | ความจำ 3 ชั้นกันลืมหลัง `/compact` + Harness กลาง + Independent Evaluator/Blind QA + Sequential Fresh Watchdog + `/scrutinize` ปิดงาน |

### 3. ออกแบบลูปด้วย 6 หลักการสากล (Universal Loop Engineering Principles)
กลั่นจาก *Anthropic Effective Harnesses*, *Ralph Loop*, *Karpathy autoresearch*, *ThoughtWorks Guides vs. Sensors* และบทเรียนงานจริง:

1. **P1. Externalize Memory (ความจำอยู่บนดิสก์ ไม่ใช่ในหัวแชท):**
   - เก็บความจริงปัจจุบันไว้ในไฟล์สถานะสั้นๆ ที่เขียนทับ (Overwrite) แบบ **Event-Driven** (หลังทุก checkpoint / ผลตรวจ / เมื่อเจอทางตัน) แทนการอ่านประวัติยาวๆ
   - จด **Dead-Ends / Do-Not-Retry List** (สิ่งที่ลองแล้วพัง ห้ามวนซ้ำ)
   - สำหรับ **Scale L** (เสี่ยง `/compact` 4+ รอบ): เพิ่มกฎ 1 บรรทัดใน `AGENTS.md` ให้เปิดอ่าน `STATE.md` ทันทีเมื่อเห็น `<CONTEXT_SUMMARY>` (เพราะ `AGENTS.md` ไม่โดน `/compact` ย่อทิ้ง) และโปรโมตความรู้ถาวรเข้าไฟล์ที่ Git track ตอนจบเฟส
2. **P2. Guides vs. Sensors (Default-FAIL Verification):**
   - ห้ามเชื่อคำประกาศ "เสร็จแล้ว" ของตัวลงมือทำเอง ต้องมี **Sensor ที่ตรวจสอบได้จริง** และเริ่มจากสถานะ `FAIL` จนกว่าจะมีหลักฐานพิสูจน์ว่า `PASS` (เช่น E2E Harness, สคริปต์วัดผล Read-Only, ภาพ Contact Sheet ตรวจด้วยตา, หรือการตรวจคิวงานที่ทำครบไม่ซ้ำ)
   - ห้ามให้ Agent แก้ข้อสอบหรือแก้ชุดวัดผลเพื่อให้ผ่าน
3. **P3. Scale-Matched Tooling (กฎใช้ซ้ำ ≥ 2 รอบ / Rule of 2+):**
   - สร้างเครื่องมือทุ่นแรง (เช่น CLI Harness, Queue Runner, Metric Script) หรือแยก Subagent **เฉพาะเมื่อลดงานซ้ำได้ตั้งแต่ 2 รอบขึ้นไป หรือปิดจุดบอดในการตรวจรับจริง** — ห้ามสร้าง framework ใหญ่โตสำหรับงานใช้ครั้งเดียว
4. **P4. Hard Invariants vs. Operational Rules (กฎเหล็ก vs กฎยืดหยุ่น):**
   - แยกชัดเจนระหว่าง **Hard Invariants** (ห้ามละเมิดเด็ดขาด: ข้อมูลต้นฉบับ READ-ONLY, ห้าม hardcode/โกงเทส, ห้าม `git push`/reset ทำลายงาน, หยุดทันทีเมื่อเจอ Login/CAPTCHA/Payment) กับ **Operational Rules** (ปรับได้ตามหน้างาน: timeout, ขนาด batch, flag ของเครื่องมือ)
   - *กับดักเครื่องมือสำคัญ:* หากโหมด Read-Only ตัดสิทธิ์ Shell (`EnableWriteTools=False`) ทั้งที่ Auditor/Watchdog ต้องรัน `git diff` / `git status` / เทส ให้เปิด Shell แล้วคุมด้วยกฎ Read-Only ใน System Prompt + เทียบ `git status --porcelain` ก่อน-หลังแทน
   - *ช่องยืดหยุ่นสำหรับ Subagent (Scale M/L):* อนุญาตให้ Subagent **แจ้งขอปรับ/ผ่อนปรนกฎเชิงปฏิบัติการที่ขัดขวางงาน** หรือขอเพิ่มเครื่องมือทุ่นแรง (กฎใช้ซ้ำ ≥ 2 รอบ, Main Agent มีสิทธิ์ปฏิเสธ) โดย **ห้ามขอผ่อนปรน Hard Invariants หรือความเข้มงวดของเกณฑ์ตรวจรับ**
5. **P5. Token & Time Hygiene:**
   - **Fast Local Loop ก่อน Full Gate:** ทดลองจูนบนชุดย่อยเล็กๆ แล้วค่อยรันชุดใหญ่ตอนตรวจรับ
   - **Fail-Fast & Early-Stop:** พังตั้งแต่ขั้นต้นไม่ต้องฝืนรันขั้นท้าย, เจอบั๊กหนักซ้ำต้นตอเดิมให้หยุดส่งแก้ทันที
   - รวมภาพตรวจเป็น **Contact Sheet**, จำกัด stdout (`≤ 25 บรรทัด` รายละเอียดลง JSON), ลบไฟล์ชั่วคราวขนาดใหญ่ใน `finally:`
   - เรียก Auditor/Watchdog แบบ **Sequential + Fresh Subagent** (ห้ามรันขนานหลับรอ และกัน Context บวมแบบ O(N²) + Confirmation Bias) โดยให้มีหน้าที่ **ตรวจและสั่งปรับแผนกลยุทธ์การลูป (`PIVOT_STRATEGY` / ปรับ Operational Rules, วิธีวัดผล, หรือลำดับเฟส)** ด้วยเมื่อพบว่าสมมติฐานตอนวางแผนครั้งแรกไม่ตรงกับหน้างานจริงหรือแก้บั๊กเดิมพังซ้ำ 2 รอบ
6. **P6. Explicit Stopping Criteria & Honest Safety Cap:**
   - กำหนดเกณฑ์หยุดที่วัดผลได้จริง + เพดานจำนวนรอบ/เวลา + ทางออกอย่างซื่อสัตย์พร้อมหลักฐานเมื่อชนข้อจำกัดทางกายภาพหรือข้อจำกัดภายนอก (เช่น anti-bot, ภาพสแกนเสื่อมเกินแก้)

### 4. ส่งมอบแผนที่พอดีขนาด (Deliver Right-Sized Package)
- **Scale S:** ส่งแผนสั้นๆ + กฎความปลอดภัย + โครงไฟล์คิว/สถานะในแชทได้เลย (ไม่ต้องสร้างโฟลเดอร์เอกสารรก repo)
- **Scale M / L:** เตรียมไฟล์เท่าที่จำเป็น (เช่น `STATE` template, บทบาท Subagent ถ้าใช้, และพรอมต์พร้อมคัดลอกสำหรับเปิดแชทใหม่) และเสนอให้รัน `/scrutinize` ตรวจแผน 1 รอบก่อนเริ่มรันจริงเมื่อเป็นงานใหญ่

---

## คลังองค์ประกอบเสริม (Optional Reference Menu)
> หากออกแบบงาน **Scale M หรือ Scale L** หรือต้องการดูตัวอย่างแม่แบบสำหรับงานเฉพาะทาง (Code/UI, Hill-Climbing, Browser Queue, General Batch, หรือโค้ดข้อความสำเร็จรูป) ให้เปิดอ่าน **`references/patterns.md`** — **เป็นแค่ตัวเลือกให้หยิบใช้ตามความเหมาะสม ไม่ใช่กฎบังคับ!**
