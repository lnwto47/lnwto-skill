---
name: ui-copy-no-slop
description: Use whenever creating, editing, or refactoring user-facing UI copy (buttons, labels, forms, modals, errors, loading/empty states, toasts, tooltips, helper text) in web or app interfaces. Prevents prompt leakage, verbose labels, cluttered microcopy, and ambiguous UI text. ใช้เมื่อสร้าง แก้ไข หรือรื้อข้อความบนหน้าจอ UI (ปุ่ม, ฟอร์ม, Modal, Error, Empty state, Helper text) เพื่อกันข้อความรกหรือหลุดจาก Prompt
---

# UI Copy Anti-Slop Rules

## Core Rules
1. **Separate UI Copy from Behavior Spec:**
   - แยก "ข้อความที่แสดงบนหน้าจอ" ออกจาก "ตรรกะการทำงาน" เสมอ ห้ามนำคำอธิบายการทำงานหรือผลลัพธ์จาก Prompt มายัดลงในชื่อปุ่มหรือข้อความบนหน้าจอ
   - ห้ามใส่วงเล็บอธิบายพฤติกรรมต่อท้ายชื่อปุ่มเด็ดขาด (เช่น ห้ามเขียน `เลือก (กดแล้วขึ้นกรอบเขียว)`)
2. **Specific & Concise Actions (Mystery ≠ Minimalism):**
   - ชื่อปุ่มหลักและเมนูต้องสั้นกระชับ (เช่น 1–3 คำ) แต่ต้องชัดเจนว่าเกิดอะไรขึ้น ห้ามย่อจนคลุมเครือ
   - ใช้กริยา+กรรมเฉพาะเจาะจงสำหรับปุ่มยืนยันการกระทำ (Action/Confirmation Modal) โดยเฉพาะงานเสี่ยงเสียหาย (เช่น `ลบโปรเจกต์`, `บันทึกการตั้งค่า`) ห้ามใช้คำกำกวม (`ตกลง`, `ยืนยัน`, `OK`, `Submit`) ใน Modal ลักษณะนี้ และห้ามใช้คำสั่งท่าทาง (`คลิกที่นี่`, `กดเพื่อ...`)
   - ใช้คำเรียกเดิมสำหรับ concept เดิมทั้งแอป (อย่าสลับ `ลบ` / `นำออก` / `เอาทิ้ง`)
3. **Silence by Default (No Redundant or Instructional Microcopy):**
   - ห้ามเติมข้อความที่พูดซ้ำสิ่งที่เห็นอยู่แล้วหรือสอนวิธีคลิก (เช่น Helper text ใต้ปุ่ม, กล่องแนะนำวิธีใช้, Subtitle รกๆ, Tooltip ที่พูดซ้ำชื่อปุ่ม) หากผู้ใช้ไม่ได้สั่ง ให้ UI สื่อสารด้วยลำดับชั้นและสถานะแทน
   - อนุญาตให้มีข้อความสั้นๆ เฉพาะเมื่อสื่อข้อมูลที่ผู้ใช้เดาเองไม่ได้ เช่น:
     - ความเสี่ยงถาวรหรือผลกระทบสำคัญ (เช่น การลบถาวร, ผลกระทบต่อสิทธิ์/การเงิน)
     - เงื่อนไขก่อนกดส่ง (เช่น `ไฟล์ .pdf ขนาดไม่เกิน 5MB`) หรือเหตุผลที่ control ถูก `disabled`
     - คำอธิบาย Setting/Toggle ที่ไม่ชัดเจนจากชื่อ และ Subtitle ที่เป็นข้อมูล/เนื้อหาจริง (ไม่ใช่คำขยายความซ้ำ)
     - `aria-label` หรือ Tooltip สั้นๆ (1–3 คำ) สำหรับปุ่มที่มีเฉพาะไอคอน (icon-only button)
4. **Surface-Specific Copy Rules:**
   - **Form & Placeholder:** คง Label ไว้เสมอ ห้ามใช้ Placeholder แทน Label — Placeholder ใช้ใส่ตัวอย่างค่าเท่านั้น (เช่น `name@company.com`) ห้ามใส่คำอธิบายวิธีกรอก
   - **Error / Validation:** ระบุให้ชัดว่าผิดอะไร + แก้ยังไง ห้ามตำหนิผู้ใช้ ห้ามแสดง raw error code แทนข้อความที่คนอ่านเข้าใจ (แนบ ref ID สั้นๆ สำหรับ support ได้) และห้ามคลุมเครือ (`เกิดข้อผิดพลาด`)
   - **Loading:** ระบุงานจริงที่กำลังทำ (`กำลังส่งออกไฟล์...`) ห้ามใส่ข้อความปลอบใจยาวๆ หรือหลอก progress
   - **Empty State & Toast:** Empty state แยกให้ชัดระหว่าง "ยังไม่มีข้อมูล" vs "ค้นหาไม่เจอ" (จบใน 1 ประโยคสั้น + 1 action ถ้าจำเป็น); Toast แจ้งผลสั้นกระชับไม่เกิน 1 ประโยค

## Examples

**Bad (Slop):**
- Button: `เลือก (กดแล้วคลิกชิ้นงานจะขึ้นกรอบสีเขียว)`
- Helper text: `กดปุ่มเลือกด้านบนเพื่อเข้าสู่โหมดเลือกชิ้นงาน`
- Confirm modal button: `ตกลง` / Error: `เกิดข้อผิดพลาด (ERR_422)`

**Good (Clean):**
- Button: `เลือก` *(ไม่มี Helper text — แสดงกรอบสีเขียวตาม Behavior)*
- Confirm modal button: `ลบโปรเจกต์` / Error: `อีเมลไม่ถูกต้อง กรุณาตรวจสอบรูปแบบ เช่น name@company.com`

## Pre-Delivery Quick Check
ก่อนจบงาน ให้สแกนข้อความ UI ที่สร้างหรือแก้ใหม่:
- ไม่มีวงเล็บอธิบายพฤติกรรม และไม่มีคำว่า `กดเพื่อ...` / `คลิกที่นี่`
- ไม่มี Helper text หรือคำอธิบายที่พูดซ้ำชื่อปุ่ม/หัวข้อ
- ไม่มีปุ่มกำกวม (`ตกลง`, `OK`, `Submit`) ใน Action/Confirmation Modal และ Error บอกวิธีแก้ชัดเจน
- คำเรียก action เดียวกันใช้ตรงกันทั้งหน้า และปุ่มไอคอนล้วนยังมี `aria-label` ครบ

## When Editing or Refactoring Existing UI
- **Shared i18n Key Guard:** ห้ามแก้ค่าของ shared i18n key (เช่น `common.confirm`, `actions.ok`) ให้กลายเป็นข้อความเฉพาะจุด — ให้สร้าง key ใหม่เฉพาะหน้าจอ/action นั้นเพื่อกันหน้าอื่นพังเงียบๆ
- **Test Impact Check:** เมื่อแก้ข้อความเดิม ให้เช็กจุดอ้างอิงใน Automated Tests (`getByText`, `getByRole`, `getByLabel`, `getByPlaceholder`, E2E locators, snapshots) และรัน test ที่เกี่ยวข้องหากมี
- **Bulk Refactor Confirmation:** หากถูกสั่งให้รื้อแก้ข้อความหลายไฟล์หรือทั้งหน้า ให้สรุปตาราง `ไฟล์/Component | ข้อความเดิม | ข้อความที่เสนอ | ผลกระทบ (Test/i18n)` ให้ผู้ใช้ยืนยันก่อนลงมือแก้ทับ
