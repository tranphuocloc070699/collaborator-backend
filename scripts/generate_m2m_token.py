import os
from datetime import datetime, timedelta

import jwt
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Xác định môi trường từ biến môi trường APP_ENV, mặc định là 'local'
load_dotenv()
APP_ENV = os.getenv("APP_ENV", "local")
print(f"INFO:     Loading configuration for environment: {APP_ENV}")
# Tạo đường dẫn tới file .env tương ứng
env_file_path = f".env.{APP_ENV}"
print(f"INFO:     Using environment file: {env_file_path}")


# --- Configuration ---
# Đọc M2M_AUTH_SECRET_KEY từ file .env để không hardcode secret
class TestConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=env_file_path, env_file_encoding="utf-8", extra="ignore"
    )
    M2M_AUTH_SECRET_KEY: str = 'staging_auth_secret_key'


try:
    config = TestConfig()
    SECRET_KEY = config.M2M_AUTH_SECRET_KEY
except Exception:
    print(
        "Lỗi: Không tìm thấy M2M_AUTH_SECRET_KEY trong file .env. Vui lòng kiểm tra lại."
    )
    exit(1)


# --- Token Generation ---
def create_m2m_token(service_id: str, minutes_to_expire: int = 60 * 24):
    """
    Tạo một JWT token cho việc test giao tiếp giữa các service.

    Args:
        service_id (str): Tên của service giả lập đang gọi (ví dụ: 'school-service').
        minutes_to_expire (int): Thời gian token hết hạn (phút).

    Returns:
        str: Chuỗi JWT token.
    """
    try:
        payload = {
            "service_id": service_id,
            "exp": datetime.utcnow() + timedelta(minutes=minutes_to_expire),
            "iat": datetime.utcnow(),
            "token_type": "M2M",  # Thêm loại token để dễ nhận biết
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return token
    except Exception as e:
        return f"Lỗi khi tạo token: {e}"


if __name__ == "__main__":
    # Giả lập token được tạo bởi "school-service"
    service_name = "school-service"
    test_token = create_m2m_token(service_id=service_name)

    print("--- JWT Token để Test ---")
    print(f"Giả lập service: {service_name}")
    print("Sử dụng token này trong Header 'Authorization: Bearer <token>'")
    print("-" * 25)
    print(test_token)
    print("-" * 25)

