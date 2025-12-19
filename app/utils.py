import binascii
import os
from datetime import datetime
from functools import wraps

# Try to import cache_result from cores.cache. If it fails (e.g., due to unsupported backend),
# fall back to a simple in-memory cache decorator to keep the app running.
try:
    from cores.cache import cache_result  # type: ignore
except Exception:

    def cache_result(cache_key_prefix):
        def decorator(func):
            _cache_store = {}

            @wraps(func)
            async def wrapper(*args, **kwargs):
                key = f"{cache_key_prefix}_{args[0]}" if args else cache_key_prefix
                if key in _cache_store:
                    return _cache_store[key]
                data = await func(*args, **kwargs)
                _cache_store[key] = data
                return data

            return wrapper

        return decorator


@cache_result("profile_by_user_id")
async def get_profile_by_user_id(user_id):
    profile_service = ProfileClient()
    profile = await profile_service.find_by_user_id(user_id)
    if "data" not in profile:
        return {}
    return profile["data"]


@cache_result("pro_dep_pos_by_user_id")
async def get_pro_dep_pos_by_user_id(user_id) -> list:
    profile_service = ProfileClient()
    res = await profile_service.get_pro_dep_pos_by_user_id(user_id)
    if "data" in res:
        return res["data"]
    return []


@cache_result("user_dep_pos_ids")
async def filter_user_dep_pos_ids(user_id):
    profile_service = ProfileClient()
    list_user_dep_pos = await profile_service.get_user_dep_pos_by_user_id(user_id)
    department_position_management_ids = position_management_ids = ""
    if list_user_dep_pos and list_user_dep_pos["status_code"] == 200:
        for index, user_dep_pos in enumerate(list_user_dep_pos["data"]):
            department_id = user_dep_pos["department_id"]
            pos_management_id = user_dep_pos["position"]["pos_management_id"]
            position_management_id = (
                f"{pos_management_id}" if index == 0 else f",{pos_management_id}"
            )
            position_management_ids += position_management_id

            department_position_management_id = (
                f"{department_id},{pos_management_id}"
                if index == 0
                else f"|{department_id},{pos_management_id}"
            )
            department_position_management_ids += department_position_management_id
    return {
        "list_dep_pos": department_position_management_ids,
        "positions": position_management_ids,
    }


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
