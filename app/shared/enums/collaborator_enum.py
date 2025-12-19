from enum import Enum


class CollaboratorEnum:
    STATE_NOT_PROPOSED = 'NOT_PROPOSED'
    STATE_PROPOSED = 'PROPOSED'
    STATE_ACTIVE = 'ACTIVE'

class RoleEnum:
    ROLE_ANYONE = 'ANYONE' #Trong test là NGUYỄN VĂN LỢI (loi)
    ROLE_TRINH_THI_LE = 'TRINH_THI_LE'  #Trong test là TRỊNH THỊ LỆ (le)
    ROLE_XUAN_TOAN = 'XUAN_TOAN' #Trong test là TRẦN XUÂN TOÀN (toan)
    ROLE_TRUONG_PHONG = 'TRUONG_PHONG' #Trong test là PHAN NGHỆ ĐÔ (do)
    ROLE_BBT = 'BBT' #Trong test là ĐINH MINH TRUNG (trung)
    ROLE_SPECIAL = 'SPECIAL' # Để duyệt trong mail

class WorkflowEnum:
    TARGET_ANY_ONE = 'any-one'
    TARGET_TRINH_THI_LE = 'Trịnh Thị Lệ'
    TARGET_DEPARTMENT = 'department'
    TARGET_TRUONG_PHONG = 'Trưởng Phòng'
    TARGET_BTT = 'Ban Biên Tập'
    # TARGET_TRINH_THI_LE = 'TT'
    TARGET_TRUONG_PHONG_IDENTIFIER = 'TPPB'
    TARGET_BTT_IDENTIFIER = 'BBT'
    TARGET_BI_THU_LIEN_CHI_DOAN = 'BTLCĐ'
    TARGET_TO_TRUONG = 'TT'
    TARGET_NHAN_VIEN_KINH_DOANH = 'NVKD'
    TARGET_BI_THU_CHI_BO = 'BTCB'

    STEP_ID_ANY_ONE = 1
    STEP_ID_TRUONG_PHONG = 2
    STEP_ID_TRINH_THI_LE = 3
    STEP_ID_BBT = 4

    STATE_NEW = 'NEW'
    STATE_DELETION_REQUEST = 'DELETION_REQUEST'
    STATE_DELETED = 'DELETED'
    STATE_REJECTED = 'REJECTED'
    STATE_STOPPED = 'STOPPED'
    STATE_TRUONG_PHONG_APPROVED = 'TP_APPROVED'
    STATE_LE_APPROVED = 'LE_APPROVED'
    STATE_BBT_APPROVED = 'DONE'

    REQUEST_TYPE_PROPOSE = 'PROPOSE'
    REQUEST_TYPE_DELETION = 'DELETION'
    REQUEST_TYPE_EDIT = 'EDIT'

    OTHER_EDITOR = 'OTHER'
    TRUONG_PHONG_EDITOR = 'TRUONGPHONG'
    LE_EDITOR = 'LE'
    BBT_EDITOR = 'BBT'

class EventEnum(Enum):
    """
    """
    PROPOSE_NEW_PROFILE = "PROPOSE_NEW_PROFILE" #Đề xuất hồ sơ mới cho Nguyễn Văn A trở thành Cộng tác viên Chuyên gia của báo Tuổi Trẻ
    PROPOSE_EDIT_PROFILE = "PROPOSE_EDIT_PROFILE" #Đề xuất chỉnh sửa thông tin của chuyên gia Nguyễn Văn A.
    PROPOSE_END_COLLABORATION = "PROPOSE_END_COLLABORATION"
    SUCCESSFUL_IMPORT = "SUCCESSFUL_IMPORT" #Thông báo thành công khi import excel danh sách hồ sơ chuyên gia.
    EDITORIAL_BOARD_APPROVAL = "EDITORIAL_BOARD_APPROVAL" #Ban Biên Tập đã duyệt hồ sơ của chuyên gia Nguyễn Văn A.
    EDITORIAL_BOARD_APPROVAL_END = "EDITORIAL_BOARD_APPROVAL_END" #Ban Biên Tập đã duyệt ngừng hợp tác với chuyên gia Nguyễn Văn A.
    CHANGE_PROFILE_DEPARTMENT = "CHANGE_PROFILE_DEPARTMENT" #Đổi phòng ban của chuyên gia Nguyễn Văn A.
    ASSIGN_CARETAKER = "ASSIGN_CARETAKER" #Thông báo phụ trách chăm sóc chuyên gia cho nhân viên được gán.
    REJECT_PROFILE = 'REJECT_PROFILE'

class PositionEnum(Enum):
    TRUONGPHONG='Trưởng phòng'
    TRUONGBAN='Trưởng ban'
    PHOPHONG='Phó phòng'
    PHOTONGBIENTAP='Phó Tổng Biên tập'
    TONGBIENTAP='Tổng Biên tập'

class DepartmentEnum(Enum):
    BANBIENTAP='Ban Biên tập'
    PHONGHANHCHINH='Ban Tổ chức hành chính'
    PHONGCNTT='Ban Công nghệ Thông tin'

class ExpertiseEnum(Enum):
    QUANLYDUAN='Quản lý dự án'
