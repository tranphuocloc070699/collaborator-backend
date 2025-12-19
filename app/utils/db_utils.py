from sqlalchemy.ext.asyncio import AsyncSession
from cores.logger.logging import ApiLogger


def build_json_like_condition_sqlite(
    json_column: str, json_path: str, search_value: str
) -> str:
    """
    Tạo điều kiện LIKE cho SQLite để tìm kiếm trong JSON.

    Args:
        json_column: Tên cột JSON
        json_path: JSON path pattern (ví dụ: '$[*].department.id')
        search_value: Giá trị cần tìm

    Returns:
        Chuỗi điều kiện SQL
    """
    # Xử lý các JSON path patterns phổ biến
    # Sử dụng || để concatenate string trong SQLite để tránh bind parameter
    if "$[*].department_id" in json_path:
        return f"({json_column} LIKE '%\"department_id\":' || '{search_value}' || '%' OR {json_column} LIKE '%\"department_id\":\"' || '{search_value}' || '\"%')"
    elif "$[*].parent.id" in json_path:
        return (
            f"{json_column} LIKE '%\"parent\":%\"id\":\"' || '{search_value}' || '\"%'"
        )
    elif "$[*].parent.parent.id" in json_path:
        return f'{json_column} LIKE \'%"parent":%"parent":%"id":"\' || \'{search_value}\' || \'"%\''
    elif "$[*].department.id" in json_path:
        return f"{json_column} LIKE '%\"department\":%\"id\":\"' || '{search_value}' || '\"%'"
    elif "$[*].position.identifier" in json_path:
        return f"{json_column} LIKE '%\"identifier\":\"' || '{search_value}' || '\"%'"
    else:
        # Fallback: tìm kiếm giá trị trong toàn bộ JSON
        return f"{json_column} LIKE '%' || '{search_value}' || '%'"


def get_database_dialect(session: AsyncSession) -> str:
    """Lấy tên database dialect từ session."""
    try:
        engine = session.get_bind()
        name = engine.dialect.name
        return name
    except (AttributeError, Exception):
        # Fallback to sqlite for test environments or when get_bind is not available
        return "sqlite"


def build_json_search_condition(
    session: AsyncSession, json_column: str, search_value: str, json_path: str
) -> str:
    """Tạo điều kiện JSON search tương thích với cả sqlite và SQLite.

    Args:
        session: SQLAlchemy session
        json_column: Tên cột JSON
        search_value: Giá trị cần tìm kiếm
        json_path: JSON path

    Returns:
        String điều kiện SQL hoàn chỉnh
    """
    # sqlite: sử dụng JSON_SEARCH
    # Sửa json_path nếu cần thiết
    if json_path == "$[*].position.pos_name":
        json_path = "$[*].position.name"
    sql = (
        f"JSON_SEARCH({json_column}, 'one', '{search_value}', NULL, '{json_path}') IS NOT NULL"
    )
    return sql


def build_json_contains_condition(
    session: AsyncSession,
    json_column: str,
    search_value: str,
    json_path: str | None = None,
) -> str:
    """Tạo điều kiện JSON contains tương thích với cả sqlite và SQLite.

    Args:
        session: SQLAlchemy session
        json_column: Tên cột JSON
        search_value: Giá trị cần kiểm tra
        json_path: JSON path (optional)

    Returns:
        String điều kiện SQL hoàn chỉnh
    """
    # Escape single quotes trong search_value để tránh SQL injection
    escaped_value = search_value.replace("'", "''")

    # sqlite: sử dụng JSON_SEARCH thay vì json_contains để tránh lỗi bind parameter
    if json_path:
        sql = (
            f"JSON_SEARCH({json_column}, 'one', '{escaped_value}', NULL, '{json_path}') IS NOT NULL"
        )
    else:
        sql = f"JSON_SEARCH({json_column}, 'one', '{escaped_value}') IS NOT NULL"
    return sql


def build_complex_department_search(session: AsyncSession, dep_names: list[str]) -> str:
    """Tạo điều kiện tìm kiếm department phức tạp cho cả sqlite và SQLite.

    Args:
        session: SQLAlchemy session
        dep_names: Danh sách tên department cần tìm

    Returns:
        String điều kiện SQL
    """
    # sqlite: sử dụng JSON_SEARCH
    dep_conditions = []
    for dep_name in dep_names:
        condition = f"(JSON_SEARCH(pro_dep_pos, 'one', '{dep_name}', NULL, '$[*].department.name') IS NOT NULL OR JSON_SEARCH(pro_dep_pos, 'one', '{dep_name}', NULL, '$[*].department.parent.name') IS NOT NULL OR JSON_SEARCH(pro_dep_pos, 'one', '{dep_name}', NULL, '$[*].department.parent.parent.name') IS NOT NULL)"
        dep_conditions.append(condition)
    sql = " OR ".join(dep_conditions)
    return sql


def build_department_position_search(
    session: AsyncSession, department_id: int, position_identifier: str
) -> str:
    """Tạo điều kiện tìm kiếm department và position tương thích với cả sqlite và SQLite.

    Args:
        session: SQLAlchemy session
        department_id: ID của department
        position_identifier: Identifier của position

    Returns:
        String điều kiện SQL hoàn chỉnh
    """
    dep_id_condition1 = (
        f"json_extract(pro_dep_pos, '$[0].department.id') = {department_id}"
    )
    dep_id_condition2 = (
        f"json_extract(pro_dep_pos, '$[0].parent.id') = {department_id}"
    )
    dep_id_condition3 = (
        f"json_extract(pro_dep_pos, '$[0].parent.parent.id') = {department_id}"
    )
    dep_id_condition4 = (
        f"json_extract(pro_dep_pos, '$[0].department_id') = {department_id}"
    )

    # Tìm kiếm position identifier trong cả hai path
    position_identifier_condition = f"(json_extract(pro_dep_pos, '$[0].position.identifier') = '{position_identifier}' OR json_extract(pro_dep_pos, '$[0].position_management.position_type.identifier') = '{position_identifier}')"

    sql = (
        f"({dep_id_condition1} OR {dep_id_condition2} OR {dep_id_condition3} OR {dep_id_condition4}) AND {position_identifier_condition}"
    )
    return sql
