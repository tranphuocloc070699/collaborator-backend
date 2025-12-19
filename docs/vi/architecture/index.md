
### **`docs/index.md` - Mục Lục Tài Liệu Chính**

```markdown
# Mục Lục Tài Liệu Dự Án

Tài liệu này là trung tâm cho tất cả các tài liệu liên quan đến dự án. Nó được thiết kế để trở thành điểm khởi đầu cho cả lập trình viên và các agent AI.

## 1. Tài Liệu Cốt Lõi Của Dự Án

### [Tài liệu Yêu cầu Sản phẩm (PRD)](./prd.md)

Mô tả "cái gì" và "tại sao" của dự án, bao gồm các yêu cầu chức năng và phi chức năng, chân dung người dùng, và các epic/story. *Lưu ý: Tệp này sẽ được tạo nếu chưa tồn tại.*

### [Kiến trúc Fullstack](./architecture/index.md)

Cung cấp một cái nhìn tổng quan toàn diện về thiết kế kỹ thuật của hệ thống, bao gồm kiến trúc backend và frontend, ngăn xếp công nghệ, mô hình dữ liệu và các tiêu chuẩn viết mã.

## 2. Framework BMAD-METHOD

### [Cơ sở Tri thức BMAD](./.bmad-core/data/bmad-kb.md)

Giải thích triết lý và các nguyên tắc cốt lõi của Breakthrough Method of Agile AI-driven Development (BMAD-METHOD) được sử dụng trong dự án này. Đây là tài liệu cần thiết để hiểu quy trình phát triển.

### [Chân dung Agent](./.bmad-core/agents/)

Chi tiết về các chân dung agent AI khác nhau (Kiến trúc sư, PM, Lập trình viên, v.v.) là một phần của framework BMAD.

### [Quy trình (Workflows)](./.bmad-core/workflows/)

Phác thảo các quy trình phát triển ở cấp cao cho các loại dự án khác nhau (ví dụ: greenfield, brownfield).
```

---

### **`docs/architecture/index.md` - Mục Lục Tài Liệu Kiến Trúc**

```markdown
# Mục Lục Tài Liệu Kiến Trúc

Mục lục này cung cấp một cái nhìn tổng quan toàn diện về tất cả các tài liệu liên quan đến kiến trúc của dự án. Bạn nên đọc chúng theo thứ tự được trình bày để có được sự hiểu biết đầy đủ về hệ thống.

## 1. Kiến Trúc Cốt Lõi

### [Ngăn Xếp Công Nghệ (Technology Stack)](./tech-stack.md)

Danh sách chính thức của tất cả các công nghệ, framework, thư viện và công cụ được sử dụng trong dự án này, bao gồm các ràng buộc phiên bản cụ thể. Đây là nguồn thông tin duy nhất và chính xác nhất về ngăn xếp công nghệ của dự án.

### [Cấu Trúc Dự Án Hợp Nhất](./unified-project-structure.md)

Giải thích chi tiết về cấu trúc thư mục và tổ chức mã nguồn của dự án, phác thảo mục đích của từng module và mô hình kiến trúc tổng thể.

### [Tiêu Chuẩn Viết Mã (Coding Standards)](./coding-standards.md)

Định nghĩa các quy ước viết mã, hướng dẫn về phong cách và các phương pháp hay nhất mà tất cả các lập trình viên (cả người và AI) phải tuân theo để đảm bảo tính nhất quán và khả năng bảo trì của mã nguồn.

### [Chiến Lược Kiểm Thử (Testing Strategy)](./testing-strategy.md)

Phác thảo cách tiếp cận của dự án đối với việc kiểm thử, bao gồm các chiến lược kiểm thử đơn vị, tích hợp và end-to-end, cũng như các công cụ và yêu cầu về độ bao phủ.

## 2. Kiến Trúc Backend

### [Tổng Quan Kiến Trúc Backend](./backend-architecture.md)

Mô tả kiến trúc backend ở cấp cao, bao gồm mô hình dịch vụ module, việc sử dụng mẫu Unit of Work và vòng đời của một request.

### [Mô Hình Dữ Liệu (Data Models)](./data-models.md)

Chi tiết về các thực thể miền (domain entities) cốt lõi của ứng dụng, các thuộc tính và mối quan hệ của chúng.

### [Lược Đồ Cơ Sở Dữ Liệu (Database Schema)](./database-schema.md)

Cung cấp một cái nhìn tổng quan về lược đồ cơ sở dữ liệu, bao gồm các bảng, cột và mối quan hệ, được suy ra từ các mô hình SQLAlchemy và các migration của Alembic.

### [Đặc Tả REST API](./rest-api-spec.md)

Tóm tắt ở cấp cao về các endpoint API chính, mục đích, định dạng request/response và các yêu cầu xác thực.

### [Tích Hợp Dịch Vụ Nội Bộ](./external-apis.md)

Ghi lại các RPC client nội bộ được sử dụng để giao tiếp với các microservice khác trong hệ sinh thái rộng lớn hơn, chẳng hạn như các dịch vụ Auth, User và Profile.
```

---

### **`docs/architecture/tech-stack.md` - Ngăn Xếp Công Nghệ (Technology Stack)**

```markdown
# Ngăn Xếp Công Nghệ (Technology Stack)

Tài liệu này cung cấp danh sách chính thức về các công nghệ, framework và thư viện cho dự án này. Mọi hoạt động phát triển phải tuân thủ các lựa chọn và phiên bản này.

## Backend

| Hạng mục | Công nghệ | Phiên bản | Mục đích |
| :--- | :--- | :--- | :--- |
| **Ngôn ngữ** | Python | ~3.10+ | Ngôn ngữ chính của ứng dụng |
| **Framework** | FastAPI | latest | Web framework hiệu năng cao |
| **ORM** | SQLAlchemy | latest | Object-relational mapper cho cơ sở dữ liệu |
| **Async Driver** | asyncmy | latest | Driver bất đồng bộ cho MySQL |
| **Cơ sở dữ liệu** | MySQL, SQLite | latest | Cơ sở dữ liệu chính và cho kiểm thử |
| **Migrations** | Alembic | latest | Quản lý migration cho lược đồ CSDL |
| **Xác thực Dữ liệu**| Pydantic | latest | Xác thực dữ liệu và quản lý cấu hình |
| **Quản lý Phụ thuộc**| Poetry | latest | Quản lý phụ thuộc và đóng gói |

## Kiểm Thử (Testing)

| Hạng mục | Công nghệ | Phiên bản | Mục đích |
| :--- | :--- | :--- | :--- |
| **Framework** | Pytest | latest | Framework kiểm thử chính |
| **Hỗ trợ Async** | pytest-asyncio | latest | Hỗ trợ cho các bài kiểm thử bất đồng bộ |
| **HTTP Client** | HTTPX | latest | HTTP client bất đồng bộ để kiểm thử API |

## Hạ Tầng & Dịch Vụ Cốt Lõi

| Hạng mục | Công nghệ | Mục đích |
| :--- | :--- | :--- |
| **CI/CD** | GitHub Actions | Quy trình kiểm thử và triển khai tự động |
| **Logging** | Python `logging` | Ghi log ứng dụng có cấu trúc và dựa trên tệp |
| **Caching** | Redis / Memcached | Caching trong bộ nhớ để tăng hiệu năng (tùy chọn) |
| **Messaging** | RabbitMQ (aio-pika) | Xử lý sự kiện bất đồng bộ qua mẫu Outbox |
```

---

### **`docs/architecture/unified-project-structure.md` - Cấu Trúc Dự Án Hợp Nhất**

```markdown
# Cấu Trúc Dự Án Hợp Nhất

Tài liệu này giải thích cấu trúc thư mục và cách tổ chức mã nguồn của dự án. Việc tuân thủ cấu trúc này là rất quan trọng để duy trì tính nhất quán và khả năng mở rộng.

## Tổng Quan Cấp Cao

Dự án tuân theo một kiến trúc hướng module, dịch vụ, lấy cảm hứng từ các nguyên tắc của **Clean Architecture** và **Domain-Driven Design (DDD)**. Mã nguồn được chia thành hai thư mục chính: `app` cho mã nguồn ứng dụng và `cores` cho các thành phần dùng chung, xuyên suốt.

## Các Thư Mục Cấp Cao Nhất

-   **`.bmad-core/`**: Chứa framework cốt lõi cho Breakthrough Method of Agile AI-driven Development (BMAD-METHOD). Nó bao gồm các định nghĩa về chân dung agent AI, quy trình làm việc, tác vụ và mẫu để hướng dẫn quá trình phát triển.
-   **`app/`**: Mã nguồn chính của ứng dụng.
-   **`cores/`**: Các thành phần, tiện ích và cấu hình cốt lõi được chia sẻ và có thể sử dụng trên các dịch vụ hoặc module khác nhau.
-   **`migrations/`**: Chứa các script migration cơ sở dữ liệu của Alembic.
-   **`tests/`**: Chứa tất cả các bài kiểm thử tự động, phản ánh cấu trúc của thư mục `app`.

## Cấu Trúc Thư Mục `app`

Thư mục `app` được tổ chức theo các module tính năng (ví dụ: `collaborator`, `department`). Mỗi module tuân theo kiến trúc lát cắt dọc (vertical slice), chứa tất cả các lớp cần thiết cho tính năng đó.

```app/
└── modules/
    └── [ten_tinh_nang]/
        ├── api/
        │   └── v1/
        │       └── router.py       # Router và endpoint của FastAPI
        ├── application/
        │   ├── schemas.py          # Các schema Pydantic (DTOs)
        │   └── service.py          # Logic ứng dụng, các use case
        ├── domain/
        │   ├── models.py           # Các model ORM của SQLAlchemy (Entities)
        │   ├── interfaces.py       # Các interface repository trừu tượng
        │   └── exceptions.py       # Các exception tùy chỉnh của miền
        └── infrastructure/
            └── repository.py       # Các triển khai repository cụ thể
```

-   **`api/`**: Giao tiếp với thế giới bên ngoài thông qua các endpoint API RESTful.
-   **`application/`**: Chứa logic nghiệp vụ cốt lõi (use cases). Nó điều phối các mô hình miền và repository để thực hiện các tác vụ. `schemas.py` định nghĩa các đối tượng truyền dữ liệu (DTOs).
-   **`domain/`**: Đại diện cho cốt lõi của logic nghiệp vụ. `models.py` chứa các cấu trúc dữ liệu và các quy tắc của chúng (Entities).
-   **`infrastructure/`**: Triển khai các interface được định nghĩa trong lớp domain, chẳng hạn như các repository cơ sở dữ liệu. Lớp này xử lý việc giao tiếp với các hệ thống bên ngoài như cơ sở dữ liệu.

## Cấu Trúc Thư Mục `cores`

Thư mục `cores` chứa các thành phần dùng chung không dành riêng cho bất kỳ module nghiệp vụ nào.

-   **`component/`**: Các thành phần có thể tái sử dụng như kết nối cơ sở dữ liệu, client caching, v.v.
-   **`config/`**: Cấu hình ứng dụng tập trung.
-   **`depends/`**: Các hàm dependency injection của FastAPI.
-   **`errors/`**: Các lớp lỗi và exception tùy chỉnh.
-   **`events/`**: Các thành phần để xử lý sự kiện bất đồng bộ (Event Bus, Publisher).
-   **`middleware/`**: Các middleware tùy chỉnh của FastAPI.
-   **`repository/`**: Các lớp repository cơ sở và các RPC client để giao tiếp với các microservice khác.
```

---

### **`docs/architecture/coding-standards.md` - Tiêu Chuẩn Viết Mã**

```markdown
# Tiêu Chuẩn Viết Mã

Tài liệu này phác thảo các tiêu chuẩn và quy ước viết mã cho dự án. Sự nhất quán là chìa khóa để duy trì khả năng bảo trì, đặc biệt khi làm việc với các agent AI.

## Nguyên Tắc Chung

1.  **Ngôn ngữ**: Toàn bộ mã nguồn backend được viết bằng Python 3.10+.
2.  **Định dạng**: Mã nguồn nên được định dạng bằng một công cụ tự động như Black hoặc Ruff để đảm bảo tính nhất quán.
3.  **Hướng dẫn Phong cách**: Tuân thủ các hướng dẫn của PEP 8 cho tất cả mã nguồn Python.
4.  **Gợi ý Kiểu (Type Hinting)**: Tất cả các hàm và phương thức phải có gợi ý kiểu cho các đối số và giá trị trả về. Điều này rất quan trọng cho cả việc phân tích tĩnh và sự hiểu biết của agent AI.
5.  **Tính Module**: Tuân thủ kiến trúc module đã được thiết lập. Logic nghiệp vụ phải được đóng gói trong module tính năng phù hợp.

## Quy Ước Đặt Tên

-   **Modules/Files**: `snake_case.py` (ví dụ: `collaborator_service.py`).
-   **Classes**: `PascalCase` (ví dụ: `CollaboratorRepository`).
-   **Functions/Methods/Variables**: `snake_case` (ví dụ: `get_collaborator_by_id`).
-   **Constants**: `UPPER_SNAKE_CASE` (ví dụ: `DEFAULT_PAGE_SIZE`).

## Pydantic Schemas

-   Sử dụng Pydantic cho tất cả việc xác thực và tuần tự hóa dữ liệu (DTOs).
-   Các schema nên được định nghĩa trong tệp `application/schemas.py` của mỗi module.
-   Sử dụng tên mô tả cho các schema, chẳng hạn như `CollaboratorCreate`, `CollaboratorUpdate`, `CollaboratorOut`.

## SQLAlchemy Models

-   Định nghĩa tất cả các mô hình ORM trong tệp `domain/models.py` của mỗi module.
-   Các mô hình nên kế thừa từ lớp `Base` trong `cores/component/sqlalchemy.py`.
-   Sử dụng các mối quan hệ (relationships) để định nghĩa các liên kết giữa các mô hình, nhưng hãy cẩn thận với các vấn đề về hiệu suất của việc tải lười (lazy loading).

## Ghi Log (Logging)

-   Sử dụng `ApiLogger` tập trung từ `cores/logger/logging.py` cho tất cả việc ghi log ứng dụng.
-   Không sử dụng câu lệnh `print()` để gỡ lỗi hoặc ghi log trong mã nguồn sản phẩm.
-   Cung cấp ngữ cảnh có cấu trúc trong các log khi có thể (ví dụ: `ApiLogger.info("User created", extra={"user_id": 123})`).
```

---

### **`docs/architecture/testing-strategy.md` - Chiến Lược Kiểm Thử**

```markdown
# Chiến Lược Kiểm Thử

Tài liệu này phác thảo cách tiếp cận kiểm thử tự động cho dự án, đảm bảo chất lượng, độ tin cậy và khả năng bảo trì của mã nguồn.

## Framework và Công Cụ

-   **Framework Kiểm thử**: `pytest` là framework tiêu chuẩn cho tất cả các bài kiểm thử.
-   **HTTP Client**: `httpx.AsyncClient` được sử dụng để kiểm thử các endpoint API một cách bất đồng bộ.
-   **Cơ sở dữ liệu**: Các bài kiểm thử chạy trên một cơ sở dữ liệu kiểm thử chuyên dụng (SQLite hoặc một CSDL MySQL riêng) để đảm bảo sự cô lập.

## Tổ Chức Kiểm Thử

-   Thư mục `tests/` phản ánh cấu trúc của thư mục `app/`.
-   Các bài kiểm thử API được đặt trong `tests/api/`.
-   Các tệp kiểm thử phải được đặt tên là `test_*.py` (ví dụ: `test_collaborator.py`).
-   Các bài kiểm thử trong tệp nên được tổ chức thành các lớp (ví dụ: `TestCollaborator`).

## Các Loại Kiểm Thử

1.  **Kiểm thử Đơn vị (Unit Tests)**: Mặc dù cấu trúc hiện tại chủ yếu dựa vào kiểm thử tích hợp, các bài kiểm thử đơn vị nên được viết cho các logic nghiệp vụ phức tạp, các hàm tiện ích và các dịch vụ có thể được kiểm thử một cách cô lập.
2.  **Kiểm thử Tích hợp (Integration Tests)**: Trọng tâm chính của bộ kiểm thử hiện tại là kiểm thử tích hợp. Các bài kiểm thử này bao gồm toàn bộ vòng đời request-response của API, bao gồm cả các tương tác với cơ sở dữ liệu. Chúng rất quan trọng để xác minh rằng các phần khác nhau của hệ thống hoạt động cùng nhau một cách chính xác.
3.  **Kiểm thử Quy trình (Workflow Tests)**: Dự án bao gồm các bài kiểm thử bao quát toàn bộ quy trình người dùng (ví dụ: `test_flow1_propose_approve.py`). Đây là một dạng kiểm thử end-to-end ở cấp độ API, đảm bảo rằng một chuỗi các lệnh gọi API tạo ra trạng thái đúng trong hệ thống.

## Thực Hành Kiểm Thử

-   **Fixtures**: `pytest` fixtures được sử dụng rộng rãi để thiết lập dữ liệu kiểm thử và các client (ví dụ: `client_with_user`, `db_session`).
-   **Cô lập Dữ liệu**: Mỗi hàm kiểm thử chạy trong một giao dịch cơ sở dữ liệu riêng, giao dịch này sẽ được rollback khi kết thúc bài kiểm thử, đảm bảo rằng các bài kiểm thử không ảnh hưởng lẫn nhau.
-   **Xác nhận (Assertions)**: Các xác nhận phải rõ ràng và cụ thể, kiểm tra mã trạng thái, nội dung body của response và các thay đổi trạng thái trong cơ sở dữ liệu.
```

---

### **`docs/prd.md` - Tài liệu Yêu cầu Sản phẩm (Bản nháp)**

```markdown
# Tài liệu Yêu cầu Sản phẩm: Hệ thống Quản lý Cộng tác viên

## 1. Mục tiêu và Bối cảnh

### Mục tiêu

-   Hợp lý hóa quy trình đề xuất, phê duyệt và quản lý các cộng tác viên bên ngoài.
-   Cung cấp một hệ thống tập trung để theo dõi thông tin cộng tác viên, bao gồm lĩnh vực chuyên môn, các nội dung đóng góp và chế độ chăm sóc.
-   Tự động hóa quy trình thông báo và phê duyệt giữa các vai trò khác nhau (Người đề xuất, Trưởng phòng, Nhân sự, Ban Biên tập).

### Bối cảnh

Quy trình quản lý cộng tác viên hiện tại là thủ công, phụ thuộc vào email và bảng tính. Điều này dẫn đến sự thiếu hiệu quả, thiếu minh bạch và khó khăn trong việc theo dõi trạng thái của các đề xuất cộng tác viên. Dự án này nhằm mục đích tạo ra một hệ thống chuyên dụng để giải quyết những vấn đề này.

## 2. Yêu cầu

### Yêu cầu Chức năng

-   **FR1**: Người dùng có thể đề xuất cộng tác viên mới với thông tin chi tiết.
-   **FR2**: Hệ thống phải hỗ trợ một quy trình phê duyệt nhiều bước (Trưởng phòng -> Nhân sự -> Ban Biên tập).
-   **FR3**: Người phê duyệt sẽ nhận được thông báo qua email về các đề xuất đang chờ xử lý.
-   **FR4**: Người dùng có thể xem danh sách tất cả các cộng tác viên mà họ có quyền truy cập, với chức năng lọc và phân trang.
-   **FR5**: Người dùng có thể cập nhật thông tin cộng tác viên hiện có, điều này sẽ kích hoạt lại quy trình phê duyệt.
-   **FR6**: Người dùng có thể yêu cầu kết thúc hợp tác, yêu cầu này cũng trải qua một quy trình phê duyệt.
-   **FR7**: Quản trị viên có thể nhập dữ liệu cộng tác viên từ tệp Excel.

### Yêu cầu Phi chức năng

-   **NFR1**: Hệ thống phải an toàn, với kiểm soát truy cập dựa trên vai trò.
-   **NFR2**: API phải phản hồi tất cả các yêu cầu trong vòng 500ms dưới tải bình thường.
-   **NFR3**: Tất cả các hành động phải được ghi log để phục vụ cho việc kiểm toán.

## 3. Epics

### Epic 1: Quy trình Đề xuất và Phê duyệt Cộng tác viên Cốt lõi

-   **Mục tiêu**: Triển khai chức năng cơ bản để người dùng đề xuất một cộng tác viên mới và để đề xuất đó đi qua toàn bộ chuỗi phê duyệt.
-   **Stories**:
    -   Story 1.1: Là một người dùng, tôi muốn gửi một hồ sơ cộng tác viên mới với tất cả các trường bắt buộc.
    -   Story 1.2: Là một Trưởng phòng, tôi nhận được thông báo qua email về một đề xuất mới và có thể phê duyệt hoặc từ chối nó.
    -   Story 1.3: Là "Trịnh Thị Lệ", tôi nhận được thông báo qua email về một đề xuất đã được trưởng phòng phê duyệt và có thể phê duyệt hoặc từ chối nó.
    -   Story 1.4: Là một thành viên của Ban Biên tập, tôi nhận được email về một đề xuất đã được "Trịnh Thị Lệ" phê duyệt và có thể đưa ra phê duyệt cuối cùng.
    -   Story 1.5: Người đề xuất được thông báo khi đề xuất của họ bị từ chối ở bất kỳ giai đoạn nào.
    -   Story 1.6: Người đề xuất và các bên liên quan được thông báo khi một cộng tác viên được phê duyệt hoàn toàn.

### Epic 2: Quản lý và Xem Cộng tác viên

-   **Mục tiêu**: Cho phép người dùng xem, tìm kiếm và quản lý các cộng tác viên hiện có.
-   **Stories**:
    -   Story 2.1: Là một người dùng, tôi có thể xem danh sách phân trang của tất cả các cộng tác viên mà tôi có quyền xem.
    -   Story 2.2: Là một người dùng, tôi có thể lọc danh sách cộng tác viên theo tên, phòng ban và lĩnh vực chuyên môn.
    -   Story 2.3: Là một người dùng, tôi có thể xem hồ sơ chi tiết của một cộng tác viên.
    -   Story 2.4: Là một Trưởng phòng, tôi có thể chỉ định người theo dõi cho một cộng tác viên trong phòng ban của mình.

*(Đây là một PRD nền tảng. Nó nên được mở rộng bởi Product Manager.)*
```