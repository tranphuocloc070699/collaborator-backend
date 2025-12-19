
| State Hiện Tại (State Machine) | Actor (RoleEnum)                                                      | Action             | Next State (WorkflowEnum)      | Enum Mapping                                | Ghi chú                           |
| ------------------------------ | --------------------------------------------------------------------- | ------------------ | ------------------------------ | ------------------------------------------- | --------------------------------- |
| **NEW**                        | ROLE\_TRUONG\_PHONG (C2)                                              | approve            | STATE\_TRUONG\_PHONG\_APPROVED | WorkflowEnum.STATE\_TRUONG\_PHONG\_APPROVED | TP duyệt đề xuất từ Nhân viên     |
| NEW                            | ROLE\_TRUONG\_PHONG (C2)                                              | reject             | STATE\_REJECTED                | WorkflowEnum.STATE\_REJECTED                |                                   |
| STATE\_TRUONG\_PHONG\_APPROVED | ROLE\_TRINH\_THI\_LE (C3)                                             | approve            | STATE\_LE\_APPROVED            | WorkflowEnum.STATE\_LE\_APPROVED            | Chị Lệ duyệt                      |
| STATE\_TRUONG\_PHONG\_APPROVED | ROLE\_TRINH\_THI\_LE (C3)                                             | reject             | STATE\_REJECTED                | WorkflowEnum.STATE\_REJECTED                |                                   |
| STATE\_LE\_APPROVED            | ROLE\_BBT (C4)                                                        | approve            | STATE\_BBT\_APPROVED           | WorkflowEnum.STATE\_BBT\_APPROVED           | BBT duyệt                         |
| STATE\_LE\_APPROVED            | ROLE\_BBT (C4)                                                        | reject             | STATE\_REJECTED                | WorkflowEnum.STATE\_REJECTED                |                                   |
| STATE\_BBT\_APPROVED           | ROLE\_ANYONE / ROLE\_TRUONG\_PHONG / ROLE\_TRINH\_THI\_LE / ROLE\_BBT | re\_update         | STATE\_NEW (clone)             | WorkflowEnum.STATE\_NEW                     | Tạo bản sao để chỉnh sửa          |
| STATE\_BBT\_APPROVED           | ROLE\_TRUONG\_PHONG / ROLE\_TRINH\_THI\_LE / ROLE\_BBT                | request\_stop      | STATE\_DELETION\_REQUEST\_NS   | WorkflowEnum.STATE\_DELETION\_REQUEST       | TP/NS/BBT đề xuất ngừng hợp tác   |
| STATE\_DELETION\_REQUEST\_NS   | ROLE\_TRINH\_THI\_LE (C3)                                             | approve            | STATE\_DELETION\_REQUEST\_BBT  | WorkflowEnum.STATE\_DELETION\_REQUEST       | NS duyệt tiếp                     |
| STATE\_DELETION\_REQUEST\_NS   | ROLE\_TRINH\_THI\_LE (C3)                                             | reject             | STATE\_BBT\_APPROVED           | WorkflowEnum.STATE\_BBT\_APPROVED           | Quay lại trạng thái active        |
| STATE\_DELETION\_REQUEST\_BBT  | ROLE\_BBT (C4)                                                        | approve            | STATE\_STOPPED                 | WorkflowEnum.STATE\_STOPPED                 | Ngừng hợp tác chính thức          |
| STATE\_DELETION\_REQUEST\_BBT  | ROLE\_BBT (C4)                                                        | reject             | STATE\_BBT\_APPROVED           | WorkflowEnum.STATE\_BBT\_APPROVED           | Vẫn duy trì hợp tác               |
| STATE\_REJECTED                | ROLE\_ANYONE                                                          | update / resubmit  | STATE\_NEW                     | WorkflowEnum.STATE\_NEW                     | Người đề xuất chỉnh sửa & gửi lại |
| **IMPORT\_DONE**               | ROLE\_TRINH\_THI\_LE (C3)                                             | import\_successful | STATE\_BBT\_APPROVED           | WorkflowEnum.STATE\_BBT\_APPROVED           | Noti TP/TB, gán người phụ trách   |

---

✅ **Giải thích cách đọc bảng:**

1. **State Hiện Tại:** tương ứng với `WorkflowEnum.STATE_*`.
2. **Actor:** mapped với `RoleEnum`.
3. **Action:** là hành động hợp lệ trên trạng thái hiện tại.
4. **Next State:** trạng thái tiếp theo nếu hành động thành công.
5. **Enum Mapping:** để AI dùng enum trực tiếp trong code.
6. **Ghi chú:** thông tin nghiệp vụ bổ sung.

