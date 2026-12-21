# Loop Architect — คลังองค์ประกอบและแม่แบบเสริม (Optional Building Blocks)

> **คำเตือน:** นี่คือ "เมนูตัวเลือก" สำหรับหยิบใช้เฉพาะชิ้นส่วนที่เข้ากับงาน **ห้ามคัดลอกทั้งหมดไปยัดใส่ทุกโปรเจกต์**

---

## 1. แม่แบบตามประเภทงาน (4 Archetypes)

### A. Code / Bug-Fix & UI Loop (Scale M–L)
- **Sensor ที่ควรมี:** CLI E2E Harness กลางที่รัน flow จริงแบบ non-blocking (กัน modal `exec()` ค้าง, มี timeout + hang guard, ลบไฟล์ชั่วคราวใน `finally:`, พิมพ์ stdout ≤ 25 บรรทัด) + Visual Contact Sheet ถ้าเป็นงาน UI/PDF
- **Subagent (เฉพาะ Scale L):**
  - *Blind Real-User QA* (โมเดลเร็ว เช่น `flash`): รันผ่าน Harness CLI เท่านั้น ห้ามอ่านไส้ในโค้ดเอนจิน ห้ามแก้ `src/` สุ่มเคสใหม่ไม่ซ้ำผ่านดัชนีประวัติ + Early-Stop
  - *Loop Strategy Watchdog* (โมเดลหลัก `inherit`): เรียกแบบ **Sequential + Fresh** ทุกจุดเปลี่ยนเฟส / ทุก 3 รอบที่ยังไม่ผ่าน / เมื่อบั๊กเดิมพังซ้ำ 2 รอบ; ตรวจ `git diff <last_audited>..HEAD` + `git status` + คุณภาพ QA + Dead-Ends **และประเมินว่าแผนกลยุทธ์การลูปที่วางไว้ครั้งแรกยังเข้ากับหน้างานจริงหรือไม่ พร้อมมีอำนาจสั่ง `PIVOT_STRATEGY` / ปรับแผนลูปและ Operational Rules ได้ทันที**
  - *`/scrutinize`* ปิดท้ายครั้งเดียวก่อนหยุดลูป

### B. Optimization / Hill-Climbing Loop (แบบ Karpathy `autoresearch` — Scale M)
- **โครงสร้าง:** แยกไฟล์ชุดข้อมูล + สคริปต์วัดคะแนน (`eval`) เป็น **Read-Only** ห้ามแก้เด็ดขาด; อนุญาตให้แก้เฉพาะไฟล์โค้ดเป้าหมาย
- **วงรอบ:** วัด Baseline → ตั้งสมมติฐาน → แก้ 1 อย่าง → รันวัดคะแนน (จำกัด time budget) → **ดีขึ้นให้ `git commit` + บันทึกตัวเลข**, **แย่ลงให้ revert + จดลง Dead-Ends** → วนจนถึงเป้าหรือชนเพดานรอบ
- **Sensor:** ตัวเลข metric เชิงวัตถุวิสัย (accuracy, latency, memory) + regression test กันพังด้านอื่น

### C. Browser / Web Activity Loop (Scale S–M)
- **โครงสร้าง:** ใช้ `browser` subagent + ไฟล์คิวงานบนดิสก์ (`queue.json` หรือ `done_ids.txt`) ที่เก็บสถานะแต่ละรายการ (`pending | done | skipped | failed`) เพื่อทำซ้ำ/Resume ได้โดย **ไม่ทำรายการเดิมซ้ำ (Idempotency)**
- **Batching & Checkpoint:** ทำเป็นชุด (เช่น 10–25 รายการ/batch) แล้วอัปเดตไฟล์คิวทันทีหลังจบแต่ละ batch
- **Hard Invariants (ห้ามละเมิดเด็ดขาด):**
  - **หยุดทันทีและส่งต่อให้ผู้ใช้** เมื่อเจอ Login, CAPTCHA/anti-bot, 2FA, หรือหน้า Payment (ห้ามพยายาม bypass)
  - ไม่กระทำที่เป็นการละเมิด/ปั่นยอดบัญชีผู้อื่น (ทำเฉพาะงานจัดการบัญชี/ข้อมูลของผู้ใช้เอง)
- **Sensor:** ตรวจยืนยันผลบนหน้าเว็บจริง (เช่น จำนวนรายการคงเหลือ, ข้อความยืนยัน, หรือ screenshot จุดสุ่มตรวจ)

### D. General / Research / Batch Content Loop (Scale S–M)
- **โครงสร้าง:** ไฟล์สถานะตาราง `Item ID | Status (TODO/DONE/FAILED) | Output Path | Note`
- **วงรอบ:** ดึง batch ขนาดพอดี Context → ประมวลผล → เขียนผลลงไฟล์แยก (ไม่เก็บทั้งหมดใน Context) → อัปเดตตารางสถานะ
- **Sensor:** สคริปต์ตรวจความครบถ้วน/รูปแบบไฟล์ (เช่น schema/word-count/non-empty) + สุ่มตรวจคุณภาพด้วย Evaluator หรือผู้ใช้เมื่อจบครึ่งทาง

---

## 2. ชิ้นส่วนข้อความสำเร็จรูป (หยิบใช้เมื่อต้องการ)

### 2.1 โครง `STATE.md` แบบ Event-Driven (คุม ≤ 80 บรรทัด, เขียนทับทุกครั้งหลัง checkpoint / ผลตรวจ / Dead-End)
```markdown
# Loop State
- **Phase:** ... | **Iterations:** X / MAX | **Baseline Commit:** <hash> | **Last Audited:** <hash>
## Status Table
| ID | Task / Bug | Status (`OPEN/FIXED/VERIFIED/LIMIT`) | Evidence |
## Active Mandatory Actions (จาก Auditor/ผู้ใช้)
- ...
## Dead-Ends / Do-Not-Retry (ลองแล้วพัง ห้ามวนซ้ำ!)
- ...
## Pinned Invariants (ห้ามลืมหลัง /compact)
- ...
```

### 2.2 กฎ 1 บรรทัดใน `AGENTS.md` กันลืมหลัง `/compact` รอบ 4+ (Scale L)
> *"กู้คืนความจำหลัง `/compact` เสมอ — หากพบไฟล์ `STATE.md` ของลูปงานที่กำลังรันอยู่ และเพิ่งผ่าน `<CONTEXT_SUMMARY>` ให้เปิดอ่าน `STATE.md` + แผนหลักของลูปเป็นอันดับแรกก่อนเริ่มงานอื่นทุกครั้ง"*

### 2.3 ช่องแจ้ง Friction & ขอเครื่องมือทุ่นแรงสำหรับ Subagent (Rule of 2+)
> *"หากกฎเชิงปฏิบัติการหรือข้อจำกัดเครื่องมือใดขัดขวางการทำงานโดยไม่จำเป็น หรือขาดเครื่องมือทุ่นแรง (เช่น flag เพิ่มใน Harness / สคริปต์สรุป read-only) ที่ช่วยลดงานซ้ำได้ตั้งแต่ **2 รอบขึ้นไป** หรือปิดจุดบอดในการตรวจรับ ให้เสนอขอ Main Agent ปรับ/สร้างเพิ่มได้ (Main Agent มีสิทธิ์ปฏิเสธหากไม่คุ้ม) และบันทึกการปรับลง `STATE.md` — ทั้งนี้ห้ามขอผ่อนปรนกฎเหล็กความปลอดภัยหรือเกณฑ์ความเข้มงวดของการตรวจรับ"*

### 2.4 กฎสิทธิ์ Shell สำหรับ Auditor / Watchdog (กันตาบอด Git)
> *"หากโหมด Read-Only ตัดสิทธิ์ Shell ให้เปิด `EnableWriteTools=True` เฉพาะเพื่อให้รันคำสั่งอ่านอย่างเดียว (`git diff <last_audited>..HEAD`, `git log --stat`, `git status --porcelain`, หรือรันเทสพิสูจน์ซ้ำ) โดยห้ามใช้ `write_file`/`edit_file` และห้ามแก้ไขไฟล์หรือ git state เด็ดขาด — เทียบ `git status --porcelain` ก่อน-หลังจบงานทุกครั้ง"*
