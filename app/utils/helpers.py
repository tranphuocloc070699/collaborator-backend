import binascii
import os
from datetime import datetime


def handle_fields(item):
    fields = item.fields
    fields_as_arr = [f.field for f in fields]
    return ". ".join(fields_as_arr) if fields_as_arr else ""


def handle_contents(item):
    contents = item.contents
    contents_as_arr = [content.content for content in contents]
    return ". ".join(contents_as_arr) if contents_as_arr else ""


def handle_care_modes(item):
    care_modes = item.care_modes
    care_modes_as_arr = [care_mode.mode for care_mode in care_modes]
    return ". ".join(care_modes_as_arr) if care_modes_as_arr else ""


def handle_gender(item):
    obj = {0: "Khác", 1: "Nam", 2: "Nữ"}
    # Use `.get()` to handle None gracefully
    return obj.get(item.gender, "")


def handle_department_id(item):
    return item.department.name if item.department else ""


def handle_type_id(item):
    return item.type.type if item.type else ""


def get_binascii():
    # return '123'
    return binascii.hexlify(os.urandom(6)).decode()


def clean_str_to_import(data):
    if not data:
        return None
    if type(data) is not str:
        data = str(data)
    data = data.strip()
    data = data.replace("\n", ". ")
    data = data.replace('"', "'")
    return data


def format_date(date):
    if date and type(date) is not datetime:
        # print(date, 22)
        # thang,ngay,nam = date.split('/')
        try:
            ngay, thang, nam = date.split("/")
            return datetime(int(nam), int(thang), int(ngay))
        except:
            nam, thang, ngay = date.split("-")
            ngay = ngay.split(" ")[0]
            return datetime(int(nam), int(ngay), int(thang))
    return None


def format_date_import_excel(date):
    if isinstance(date, datetime):
        formatted_date = date.strftime("%Y-%m-%d")
    else:
        formatted_date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
        formatted_date = formatted_date.strftime("%Y-%m-%d")
    return formatted_date
