from datetime import timedelta

from decouple import config
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db_models import Collaborator, Profile
from app.depends.factory import Employee
from app.lang import trans
from app.shared.enums.collaborator_enum import EventEnum, WorkflowEnum
from app.utils import handle_care_modes, handle_contents, handle_fields
from cores.depends.authorization import TokenService

ROUTE_HANDLE_FAST_PROCESS = "collaborator/mail-public"


def get_route_handle_fast_process():
    return "collaborator/mail-public"


def render_btn(
    collaborator_id: int, actions: list[str], secret, custom_url: str = None
):
    # Ensure secret is a string
    if not isinstance(secret, str):
        secret = str(secret)

    token = TokenService.generate_token({"id": 1}, secret, timedelta(days=999))
    result = ""
    for action in actions:
        params = [
            f"token={token}",
            f"action={action}",
            f"collaborator_id={collaborator_id}",
        ]
        if custom_url:
            url = custom_url
        else:
            url = (
                config("FE_BASE_URL")
                + ROUTE_HANDLE_FAST_PROCESS
                + "?"
                + "&".join(params)
            )

        if action in ["approve", "approve_delete"]:
            html = f"""<a style="padding: 5px 30px; color: #FFF; background: #29B171;margin-right: 10px; text-decoration: none; " href="{url}">Duyệt đề xuất</a>"""
        elif action == "reject":
            html = f"""<a target="_blank" style="padding: 5px 50px; color: #29B171; background: #FFF;margin-right: 10px; text-decoration: none; border: 1px solid #29B171;" href="{url}">Hủy</a>"""
        elif action == "list":
            html = f"""<a style="padding: 5px 30px; color: #FFF; background: #29B171;margin-right: 10px; text-decoration: none; " href="{url}">Xem danh sách</a>"""

        else:
            return ""
        # html = f"""<a href="{url}" target="_blank" class="{class_name}">{text}</a>"""
        result += html
    return result


async def get_tp_by_dep_id(db, collaborator):
    from app.utils.db_utils import build_department_position_search

    dept_id = collaborator.department_id  # Truyền int thay vì str
    identifier = WorkflowEnum.TARGET_TRUONG_PHONG_IDENTIFIER

    # Sử dụng hàm build_department_position_search để tạo điều kiện SQL đúng cách
    q_tp_sql = build_department_position_search(db, dept_id, identifier)

    q = select(Profile.full_name).select_from(Profile).where(text(q_tp_sql))
    return await db.scalar(q)


async def render_info_step(db: AsyncSession, collaborator: Collaborator):
    if collaborator.state == "DONE":
        return ""

    # Sửa subquery cho MySQL (ONLY_FULL_GROUP_BY) bằng cách dùng MAX(id) + COALESCE
    # Trước đây dùng CASE WHEN COUNT(*) = 0 THEN 0 ELSE id END + ORDER BY gây lỗi cú pháp
    transfer_sql = f"""
from_target_id, step_id
FROM transfer
WHERE collaborator_id = {collaborator.id}
  AND id > (
    SELECT COALESCE(MAX(id), 0)
    FROM transfer
    WHERE after_state = 'REJECTED'
      AND collaborator_id = {collaborator.id}
  )
"""
    transfer = (await db.execute(select(text(transfer_sql)))).all()
    tpdaduyet = False
    nhansudaduyet = False
    bbtdaduyet = False
    for item in transfer:
        if item.step_id == None:
            bbtdaduyet = True
        elif item.step_id == 2:
            tpdaduyet = True
        elif item.step_id == 3:
            nhansudaduyet = True
    tp = await get_tp_by_dep_id(db, collaborator)

    html = f"""
    <tr>
        <td class="Info_step" style="font-size: 14px;text-align:left;">
            <h3>Trưởng phòng {collaborator.department.name}: {"Đã duyệt" if tpdaduyet else ""}</h3>
        </td>
    </tr>
    <tr>
        <td class="Info_step" style="font-size: 14px;text-align:left;">
            <h3>Nhân sự: {"Đã duyệt" if nhansudaduyet else ""}</h3>
        </td>
    </tr>
    """
    return html


def get_gender_text_attribute(gender):
    gender_to_map = {
        0: "Anh/Chị",
        1: "Anh",
        2: "Chị",
    }
    if gender is None:
        return "Anh/Chị"
    return gender_to_map[int(gender)]


def collaborator_mail_info(collaborator: Collaborator, is_import_excel):
    if is_import_excel == False:
        return f"""
            <tr>
                <td class="Info_discription">
                    <table class="Info_discription-steps">
                        <tbody>
                            <!-- Thông tin hồ sơ -->
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> Tên chuyên gia:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{collaborator.full_name if collaborator.full_name else ""}</span>
                                </td>
                            </tr>
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> Phòng ban cộng tác:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{collaborator.department.name if collaborator.department else ""}</span>
                                </td>
                            </tr>
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> {trans("collaborator_position")}:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{collaborator.collaborator_position if collaborator.collaborator_position else ""}</span>
                                </td>
                            </tr>
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> {trans("fields")}:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{handle_fields(collaborator)}</span>
                                </td>
                            </tr>
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> {trans("contents")}:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{handle_contents(collaborator)}</span>
                                </td>
                            </tr>
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> {trans("care_modes")}:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{handle_care_modes(collaborator)}</span>
                                </td>
                            </tr>
                            <tr style="text-align: left;" class="Info_discription-step">
                                <td style="padding-bottom: 10px;">
                                    <span style="color: #3F4254; font-weight: 500;margin-right: 5px;"> {trans("note")}:</span>
                                    <span style="color: #7E8299;font-weight: 300;">{collaborator.note if collaborator.note else ""}</span>
                                </td>
                            </tr>
                        </tbody>
                        
                    </table>
                </td>
            </tr>
        """
    return ""


async def get_email_template(
    db,
    content,
    collaborator,
    actions: list[str],
    secret: str,
    custom_url: str = None,
    receiver_text=None,
    is_import_excel=False,
):
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:ital,wght@0,100;0,200;0,300;0,400;0,500;0,600;0,700;0,800;0,900;1,100;1,200;1,300;1,400;1,500;1,600;1,700;1,800;1,900&display=swap" rel="stylesheet">
    <title>Thông báo mail dự án cộng tác viên chuyên gia</title>
    <style>
      html,
      tr,
      td,
      h3,
      th {{
        font-family: "Poppins", sans-serif;
        font-weight: 400;
        font-style: normal;
        padding: 0;
        margin: 10px 0;
      }}

      .Container {{
        width: 600px;
        height: 632px;
        margin: 0;
        padding: 0;
        background-color: #fafafa;
        margin: 0 auto;
      }}

      .Container_box_body > tbody > tr:not(:nth-child(1)) > td {{
        text-align: left;
      }}

      .Container_box_body {{
        margin: 0 auto;
        background: #fff;
        padding: 10px;
        width: 530px;
      }}

      .Info_title,
      .Info_content {{
        text-align: left;
        margin-bottom: 10px;
      }}

      .Info_title > h3 {{
        color: #3f4254;
        font-size: 18px;
        font-weight: bold;
      }}

      .Info_content > h3 {{
        font-size: 14px;
        color: #7e8299;
        font-weight: 300;
      }}

      .Info_discription-steps {{
        padding: 10px 0;
      }}

      .Info_discription-steps > tbody > tr > td {{
        font-size: 14px;
      }}

      .Info_discription-steps > tbody > tr > td:first-child > span:first-child {{
        font-weight: 500;
        color: #3f4254;
      }}

      .Info_discription-steps > tbody > tr > td:last-child {{
        font-weight: 300;
        color: #7e8299;
      }}

      .Info_discription-step > td {{
        width: 100%;
      }}

      .Info_discription-btn {{
        display: flex;
        align-items: center;
        justify-content: flex-end;
      }}

      .Container_box_body > tbody > tr:nth-child(5) > td {{
        text-align: center;
        padding: 30px 0;
      }}
      .Info_step {{
          text-align:left;
          font-size: 14px;
      }}
    </style>
</head>
<body>
    <table style="margin: 0 auto">
      <table
        style="
          width: 600px;
          height: 632px;
          margin: 0;
          padding: 0;
          background-color: #fafafa;
          margin: 0 auto;
        "
      >
        <thead class="Container_box">
          <tr>
            <th style="height: 180px; background: #29b171; display: block">
              <table style="height: 40px; background: #29b171"></table>
              <table
                style="
                  margin: 0 auto;
                  background: #fff;
                  padding: 10px;
                  width: 530px;
                "
              >
                            <tr>
                                <td>
                                    <img width="120" src="https://haiduong.com.vn/wp-content/uploads/2020/08/B%C3%A1o-Tu%E1%BB%95i-Tr%E1%BA%BB.png" alt="Báo Tuổi Trẻ">
                                </td>
                            </tr>
                            <tr>
                                {f'<td class="Info_title"><h3>Kính gửi {receiver_text}</h3></td> ' if receiver_text else ""}
                            </tr>
                            <tr>
                                <td class="Info_content" style="text-align:left">
                                    <h3>{content}</h3>
                                </td>
                            </tr>
                            {await render_info_step(db, collaborator)}
                            {collaborator_mail_info(collaborator, is_import_excel)}
           
                            <tr>
                                <td class="Info_discription-btn" style="text-align: right;">
                                    {render_btn(collaborator.id, actions, secret, custom_url=custom_url)}
                                </td>
                            </tr>
                        </table>
                    </th>
                </tr>
            </thead>
        </table>
    </table>
</body>
</html>

"""


async def get_data_for_send_email(
    db, type, collaborator: Collaborator, receiver, employee: Employee
):
    subject_tag = "[Cộng tác viên chuyên gia]"
    subject = ""
    html_content = ""

    # Kiểm tra receiver có dữ liệu không
    if not receiver or len(receiver) < 3 or not receiver[2] or not receiver[1]:
        return "", "", []

    gender_text = get_gender_text_attribute(receiver[2][0])
    receiver_text = f"{gender_text} {receiver[1][0]}"
    if collaborator.followers:
        proposer_text = f"{get_gender_text_attribute(collaborator.followers[0].gender)} {collaborator.followers[0].full_name}"
    else:
        proposer_text = f"{get_gender_text_attribute(collaborator.proposer.gender)} {collaborator.proposer.full_name}"
    # if isinstance(employee, AnyOne):
    # employee.current_profile.full_name
    match type:
        case EventEnum.PROPOSE_NEW_PROFILE.value:
            # nếu bbt tạo đề xuất thì k cần gửi mail
            # if isinstance(self.employee, BanBienTap) == True:
            # return

            subject = f"{subject_tag} {proposer_text} đã đề xuất ông/bà {collaborator.full_name} trở thành cộng tác viên chuyên gia của báo Tuổi Trẻ."
            content = f"{proposer_text} đã đề xuất ông/bà {collaborator.full_name} trở thành cộng tác viên chuyên gia của báo Tuổi Trẻ. Đề nghị {receiver_text} xem xét"
            html_content = await get_email_template(
                db,
                content,
                collaborator,
                ["reject", "approve"],
                employee.secret,
                receiver_text=receiver_text,
            )

        case EventEnum.PROPOSE_EDIT_PROFILE.value:
            subject = f"{subject_tag} {proposer_text} đã đề xuất chỉnh sửa thông tin của chuyên gia {collaborator.full_name}."
            content = ""
            html_content = await get_email_template(
                db,
                content,
                collaborator,
                ["approve"],
                employee.secret,
                receiver_text=receiver_text,
            )

        case EventEnum.PROPOSE_END_COLLABORATION.value:
            subject = f"{subject_tag} {proposer_text} đã đề xuất ngừng hợp tác với chuyên gia {collaborator.full_name}."
            content = f"{proposer_text} đã đề xuất ngừng hợp tác với chuyên gia {collaborator.full_name}. Đề nghị {receiver_text} xem xét."
            html_content = await get_email_template(
                db,
                content,
                collaborator,
                ["reject", "approve"],
                employee.secret,
                receiver_text=receiver_text,
            )

        # case EventEnum.SUCCESSFUL_IMPORT.value:
        #     subject = f"{subject_tag} Danh sách hồ sơ chuyên gia vừa được thêm vào phòng ban."
        #     content = f"Vừa có danh sách hồ sơ chuyên gia được đề thêm vào phòng ban của {gender_text}. Đề nghị {gender_text} xem xét phân công người phụ trách để chăm sóc chuyên gia."
        #     html_content = await get_email_template(db, content, collaborator, ['list'], employee.secret, custom_url=url, receiver_text=receiver_text)

        case EventEnum.EDITORIAL_BOARD_APPROVAL.value:
            subject = f"{subject_tag} Ban Biên Tập vừa duyệt hồ sơ của chuyên gia {collaborator.full_name}."
            content = ""
            html_content = await get_email_template(
                db, content, collaborator, [], employee.secret, receiver_text=None
            )

        case EventEnum.EDITORIAL_BOARD_APPROVAL_END.value:
            subject = f"{subject_tag} Ban Biên Tập vừa duyệt đề xuất ngừng hợp tác với chuyên gia {collaborator.full_name}."
            content = ""
            html_content = await get_email_template(
                db, content, collaborator, [], employee.secret, receiver_text=None
            )

        case EventEnum.CHANGE_PROFILE_DEPARTMENT.value:
            subject = f"{subject_tag} Hố sơ của chuyên gia {collaborator.full_name} vừa được thêm vào phòng ban."
            from app.modules.collaborator.application.service import CollaboratorService

            receiver = await CollaboratorService(
                db, employee
            ).get_receiver_ids_by_current_step_id(
                employee.workflow.next_step_id, collaborator, True
            )
            gender_text = get_gender_text_attribute(receiver[2][0])
            receiver_text = f"{gender_text} {receiver[1][0]}"
            content = f"Hồ sơ của chuyên gia {collaborator.full_name} vừa được thêm vào phòng ban {collaborator.department.name}. Mong {receiver_text} xem xét phân công người phụ trách chuyên gia."
            html_content = await get_email_template(
                db,
                content,
                collaborator,
                [],
                employee.secret,
                receiver_text=receiver_text,
            )
        case EventEnum.ASSIGN_CARETAKER.value:
            subject = f"{subject_tag} Thông báo phụ trách để chăm sóc chuyên gia."
            content = f"Anh/Chị vừa được phân công phụ trách chăm sóc chuyên gia {collaborator.full_name}"
            from app.modules.collaborator.application.service import CollaboratorService

            statement = (
                select(Profile.user_id, Profile.full_name, Profile.gender)
                .join(Collaborator.followers)
                .where(Collaborator.id == collaborator.id)
            )
            receiver = (await db.execute(statement)).all()
            gender_text = get_gender_text_attribute(receiver[0][2])
            receiver_text = f"{gender_text} {receiver[0][1]}"
            html_content = await get_email_template(
                db,
                content,
                collaborator,
                [],
                employee.secret,
                receiver_text=receiver_text,
            )
            return subject, html_content, [receiver[0][0]]
        case EventEnum.REJECT_PROFILE.value:
            subject = f"{subject_tag} Thông báo kết quả duyệt hồ sơ của chuyên gia {collaborator.full_name}"
            content = f"Hồ sơ của chuyên gia {collaborator.full_name} đã bị từ chối. Lý do: {collaborator.reject_reason}"
            html_content = await get_email_template(
                db,
                content,
                collaborator,
                [],
                employee.secret,
                receiver_text=receiver_text,
            )
    receiver_ids = receiver[0]
    return subject, html_content, receiver_ids
