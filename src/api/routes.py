from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# LƯU Ý: KHÔNG import `agent` (LangGraph) ở top-level. Việc build graph kéo theo
# langgraph + toàn bộ node/LLM khi NẠP MODULE → làm chậm khởi động (cold start) và
# khiến đăng nhập lâu sau khi instance ngủ dậy. Agent được nạp lười ở handler /chat.
from src.api.controllers import (
    add_student_to_classroom_controller,
    agent_status_controller,
    change_my_password_controller,
    chat_controller,
    chat_stream_controller,
    create_classroom_controller,
    create_custom_quiz_controller,
    create_exam_controller,
    create_flashcard_controller,
    create_student_controller,
    create_user_controller,
    delete_classroom_controller,
    delete_conversation_controller,
    delete_document_controller,
    delete_exam_controller,
    delete_feedback_controller,
    delete_flashcard_controller,
    delete_quiz_controller,
    delete_review_controller,
    delete_student_controller,
    delete_user_controller,
    diagnostics_controller,
    download_sample_quiz_template_controller,
    eval_report_controller,
    feedback_summary_controller,
    forgot_password_controller,
    generate_attempt_evaluation_controller,
    generate_flashcards_controller,
    generate_quiz_controller,
    get_admin_reviews_controller,
    get_attempt_evaluation_controller,
    get_attempt_review_controller,
    get_classroom_controller,
    get_document_download_controller,
    get_exam_resources_controller,
    get_finance_report_controller,
    get_messages_controller,
    get_public_reviews_controller,
    get_quiz_controller,
    get_traffic_stats_controller,
    get_user_by_id_controller,
    gmail_login_controller,
    grant_user_pro_controller,
    import_docx_quiz_controller,
    ingest_sample_dataset_controller,
    join_classroom_controller,
    leave_classroom_controller,
    list_available_documents_controller,
    list_classroom_documents_controller,
    list_classroom_students_controller,
    list_classrooms_controller,
    list_conversations_controller,
    list_document_flashcards_controller,
    list_document_quizzes_controller,
    list_enrolled_classrooms_controller,
    list_exams_controller,
    list_my_attempts_controller,
    list_my_documents_controller,
    list_my_evaluations_controller,
    list_quiz_attempts_controller,
    list_recent_submissions_controller,
    list_roles_controller,
    list_students_controller,
    list_users_controller,
    login_controller,
    mark_document_viewed_controller,
    parse_docx_quiz_controller,
    record_visit_controller,
    register_link_document_controller,
    remove_student_from_classroom_controller,
    rename_conversation_controller,
    reset_password_controller,
    revoke_user_pro_controller,
    signals_summary_controller,
    stats_analytics_controller,
    stats_overview_controller,
    submit_feedback_controller,
    submit_quiz_controller,
    submit_review_controller,
    submit_signal_controller,
    suggest_metadata_controller,
    toggle_feature_controller,
    toggle_publish_controller,
    update_classroom_controller,
    update_document_controller,
    update_exam_controller,
    update_student_controller,
    update_user_controller,
    upload_document_controller,
    verify_otp_controller,
    view_document_controller,
    view_document_text_controller,
)
from src.api.dependencies import get_current_user, get_current_user_any_status, get_optional_user, require_roles
from src.api.controllers.notification_controller import (
    delete_notification_controller,
    delete_read_notifications_controller,
    list_notifications_controller,
    mark_all_notifications_read_controller,
    mark_notification_read_controller,
    unread_count_controller,
)
from src.db.models import PaymentTransaction
from src.db.session import get_db
from src.models import (
    AdminReviewsResponse,
    ChangePasswordRequest,
    ChatRequest,
    ChatResponse,
    ConversationSummary,
    CreateReviewRequest,
    CreateUserRequest,
    CustomQuizCreate,
    DeleteConversationResponse,
    DeleteDocumentResponse,
    DocumentDownloadResponse,
    DocumentResponse,
    ExamCreate,
    ExamResponse,
    ExamUpdate,
    FeedbackRequest,
    FeedbackResponse,
    FeedbackSummary,
    FinanceReportResponse,
    FlashcardCreate,
    FlashcardItem,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    GenerateFlashcardsRequest,
    GenerateQuizRequest,
    GmailLoginRequest,
    GmailLoginResponse,
    IngestResponse,
    LearningEvaluationResponse,
    LinkDocumentRequest,
    LoginRequest,
    LoginResponse,
    MessageItem,
    NotificationListResponse,
    NotificationUnreadCountResponse,
    NotificationItem,
    PublicReviewsResponse,
    QuizItem,
    QuizSubmitRequest,
    QuizSubmitResponse,
    QuizSummary,
    RecentSubmissionItem,
    RecordVisitRequest,
    RecordVisitResponse,
    RenameConversationRequest,
    ResetPasswordRequest,
    ResetPasswordResponse,
    ReviewItem,
    RoleResponse,
    SignalRequest,
    SignalsSummary,
    StatsAnalytics,
    StatsOverview,
    StudentCreate,
    StudentResponse,
    StudentUpdate,
    UpdateDocumentRequest,
    UpdateUserRequest,
    UploadDocumentResponse,
    UserQuizAttemptItem,
    UserResponse,
    VerifyOtpRequest,
    VerifyOtpResponse,
    WebTrafficStatsResponse,
)
from src.models.billing import (
    PaymentReceiptResponse,
    VnPayPaymentCreateRequest,
    VnPayPaymentCreateResponse,
    VnPayReconcileResponse,
)
from src.models.classroom import (
    AddStudentToClassroomRequest,
    ClassroomCreate,
    ClassroomResponse,
    ClassroomUpdate,
    JoinClassroomRequest,
)
from src.services.billing import (
    create_payos_checkout,
    create_vnpay_checkout,
    get_billing_status,
    get_payment_receipt,
    process_payos_webhook,
    process_vnpay_ipn,
    query_payos_and_reconcile,
    query_vnpay_and_reconcile,
    reserve_chat_use,
    verify_vnpay_signature,
    vnpay_params_from_request,
)
from src.services.ingestion import ingest_rag_sample

router = APIRouter()

# RBAC: vận hành (admin) quản lý user; GV tải tài liệu; SV hỏi đáp.
# Tên role theo catalog `src/db/roles.py` (GV=lecturer, SV=student, OPS=admin).
require_admin = require_roles("admin")
require_admin_or_lecturer = require_roles("admin", "lecturer")


@router.post("/auth/login", response_model=LoginResponse, tags=["auth"])
async def login(request: LoginRequest, session: AsyncSession = Depends(get_db)) -> LoginResponse:
    return await login_controller(request, session)


@router.post("/auth/gmail-login", response_model=GmailLoginResponse, tags=["auth"])
async def gmail_login(
    request: GmailLoginRequest,
    session: AsyncSession = Depends(get_db),
) -> GmailLoginResponse:
    return await gmail_login_controller(request, session)


@router.post("/auth/forgot-password", response_model=ForgotPasswordResponse, tags=["auth"])
async def forgot_password(
    request: ForgotPasswordRequest,
    session: AsyncSession = Depends(get_db),
) -> ForgotPasswordResponse:
    return await forgot_password_controller(request, session)


@router.post("/auth/verify-otp", response_model=VerifyOtpResponse, tags=["auth"])
async def verify_otp(
    request: VerifyOtpRequest,
    session: AsyncSession = Depends(get_db),
) -> VerifyOtpResponse:
    return await verify_otp_controller(request, session)


@router.post("/auth/reset-password", response_model=ResetPasswordResponse, tags=["auth"])
async def reset_password(
    request: ResetPasswordRequest,
    session: AsyncSession = Depends(get_db),
) -> ResetPasswordResponse:
    return await reset_password_controller(request, session)


@router.get("/notifications", response_model=NotificationListResponse, tags=["notifications"])
async def list_notifications(
    limit: int = Query(default=30, ge=1, le=50),
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> NotificationListResponse:
    return await list_notifications_controller(session, user, limit)


@router.get("/notifications/unread-count", response_model=NotificationUnreadCountResponse, tags=["notifications"])
async def unread_notification_count(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> NotificationUnreadCountResponse:
    return await unread_count_controller(session, user)


@router.patch("/notifications/read-all", tags=["notifications"])
async def mark_all_notifications_read(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict[str, int]:
    return await mark_all_notifications_read_controller(session, user)


@router.patch("/notifications/{notification_id}/read", response_model=NotificationItem, tags=["notifications"])
async def mark_notification_read(
    notification_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> NotificationItem:
    return await mark_notification_read_controller(session, user, notification_id)


@router.delete("/notifications/read", tags=["notifications"])
async def delete_read_notifications(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict[str, int]:
    return await delete_read_notifications_controller(session, user)


@router.delete("/notifications/{notification_id}", tags=["notifications"])
async def delete_notification(
    notification_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict[str, bool]:
    return await delete_notification_controller(session, user, notification_id)


@router.get("/users", response_model=list[UserResponse], tags=["users"])
async def list_users(
    session: AsyncSession = Depends(get_db),
    admin=Depends(require_admin),
) -> list[UserResponse]:
    return await list_users_controller(session, current_user=admin)


@router.get("/roles", response_model=list[RoleResponse], tags=["users"])
async def list_roles(
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> list[RoleResponse]:
    return await list_roles_controller(session)


@router.get("/users/me", response_model=UserResponse, tags=["users"])
async def get_current_user_profile(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> UserResponse:
    """Lấy thông tin hồ sơ của chính người dùng đang đăng nhập."""
    return await get_user_by_id_controller(user.id, session)


@router.put("/users/me", response_model=UserResponse, tags=["users"])
async def update_current_user(

    request: UpdateUserRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> UserResponse:
    """CHẶN tự sửa hồ sơ: tên/email/lớp/khoa... chỉ QUẢN TRỊ VIÊN được cập nhật
    (qua PUT /users/{id}). Người dùng thường chỉ được đổi mật khẩu — dùng
    PUT /users/me/password."""
    raise HTTPException(
        status_code=403,
        detail=(
            "Bạn không thể tự chỉnh sửa thông tin cá nhân. Vui lòng liên hệ quản trị "
            "viên để cập nhật. Bạn chỉ có thể tự đổi mật khẩu."
        ),
    )


@router.put("/users/me/password", tags=["users"])
async def change_my_password(
    request: ChangePasswordRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict:
    """Đổi mật khẩu của CHÍNH MÌNH — yêu cầu mật khẩu hiện tại để xác nhận."""
    return await change_my_password_controller(request, session, user)


@router.get("/users/{user_id}", response_model=UserResponse, tags=["users"])
async def get_user_by_id(
    user_id: str,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> UserResponse:
    return await get_user_by_id_controller(user_id, session)


@router.post("/create-user", response_model=UserResponse, status_code=201, tags=["users"])
async def create_user(
    request: CreateUserRequest,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> UserResponse:
    return await create_user_controller(request, session)


@router.put("/users/{user_id}", response_model=UserResponse, tags=["users"])
async def update_user(
    user_id: str,
    request: UpdateUserRequest,
    session: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user_any_status),
) -> UserResponse:
    current_role = current_user.role.name if current_user.role else None
    updated_fields = request.model_fields_set
    can_admin_update = current_user.status == "active" and current_role == "admin"
    can_pending_update_own_password = (
        current_user.status == "pending"
        and current_user.id == user_id
        and updated_fields == {"password"}
    )
    if not can_admin_update and not can_pending_update_own_password:
        raise HTTPException(
            status_code=403,
            detail="Insufficient permissions for this action",
        )
    if can_pending_update_own_password:
        request = UpdateUserRequest(password=request.password, status="active")
    return await update_user_controller(user_id, request, session)


@router.delete("/users/{user_id}", tags=["users"])
async def delete_user(
    user_id: str,
    session: AsyncSession = Depends(get_db),
    admin=Depends(require_admin),
) -> dict:
    return await delete_user_controller(user_id, session, admin)


@router.post("/users/{user_id}/revoke-pro", response_model=UserResponse, tags=["users"])
async def revoke_user_pro(
    user_id: str,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> UserResponse:
    """Cắt quyền Pro của người dùng (quay về gói Free)."""
    return await revoke_user_pro_controller(session, user_id)


@router.post("/users/{user_id}/grant-pro", response_model=UserResponse, tags=["users"])
async def grant_user_pro(
    user_id: str,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> UserResponse:
    """Cấp quyền Pro cho người dùng (30 ngày)."""
    return await grant_user_pro_controller(session, user_id)


@router.post("/datasets/rag-sample/ingest", response_model=IngestResponse)
async def ingest_sample_dataset(
    force: bool = False,
    session: AsyncSession = Depends(get_db),
    _user=Depends(require_admin_or_lecturer),
) -> IngestResponse:
    """Ingest tài liệu từ datasets/docs vào PostgreSQL + Qdrant.

    Idempotent: tài liệu không thay đổi sẽ được bỏ qua, points mồ côi bị dọn dẹp.
    Dùng `?force=true` để bắt buộc xử lý + embed lại toàn bộ.
    """
    return await ingest_sample_dataset_controller(session, ingest_rag_sample, force=force)


@router.post("/documents/upload", response_model=UploadDocumentResponse, tags=["documents"])
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    subject: str | None = Form(default=None),
    category: str | None = Form(default=None),
    title: str | None = Form(default=None),
    description: str | None = Form(default=None),
    classroom_id: str | None = Form(default=None),
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> UploadDocumentResponse:
    """Tải lên 1 tài liệu rồi ingest vào RAG (xử lý nền, trả về ngay).

    Giảng viên → tài liệu nhà trường hoặc tài liệu riêng theo lớp (scope=classroom).
    Quản trị → tài liệu nhà trường (chọn phân loại: quy định/quy chế hoặc giáo trình).
    """
    return await upload_document_controller(
        session, user, file=file, subject=subject, category=category,
        title=title, description=description, classroom_id=classroom_id,
        background_tasks=background_tasks,
    )


@router.post("/documents/link", response_model=DocumentResponse, tags=["documents"])
async def register_link_document(
    payload: LinkDocumentRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> DocumentResponse:
    """Đăng ký 1 tài liệu dạng liên kết (URL) — hiển thị trong kho, mở được ở tab mới."""
    return await register_link_document_controller(
        session,
        user,
        url=payload.url,
        title=payload.title,
        description=payload.description,
        category=payload.category,
        subject=payload.subject,
    )


@router.post("/documents/suggest-metadata", tags=["documents"])
async def suggest_document_metadata(
    file: UploadFile | None = File(default=None),
    url: str | None = Form(default=None),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    """AI gợi ý tiêu đề + mô tả từ nội dung tệp hoặc liên kết (cho form tải lên)."""
    return await suggest_metadata_controller(user, file=file, url=url)


@router.get("/documents/mine", response_model=list[DocumentResponse], tags=["documents"])
async def list_my_documents(
    classroom_id: str | None = Query(default=None),
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> list[DocumentResponse]:
    """Danh sách tài liệu: giảng viên thấy của mình, quản trị thấy tất cả. Lọc theo classroom_id nếu có."""
    return await list_my_documents_controller(session, user, classroom_id=classroom_id)


@router.get("/documents/available", response_model=list[DocumentResponse], tags=["documents"])
async def list_available_documents(
    classroom_id: str | None = Query(default=None),
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[DocumentResponse]:
    """Tài liệu người dùng được phép xem (thư viện). Tài liệu lớp học được cô lập theo classroom_id."""
    return await list_available_documents_controller(session, user, classroom_id=classroom_id)


@router.get("/documents/{document_id}/download", response_model=DocumentDownloadResponse, tags=["documents"])
async def download_document(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> DocumentDownloadResponse:
    """Lấy URL tải xuống tạm thời cho bản gốc tài liệu (lưu trên Cloudflare R2)."""
    return await get_document_download_controller(session, user, document_id)


@router.post("/documents/{document_id}/viewed", tags=["documents"])
async def mark_document_viewed(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict:
    """Đánh dấu tài liệu đã được người dùng hiện tại xem."""
    return await mark_document_viewed_controller(session, user, document_id)


@router.get("/documents/{document_id}/view", tags=["documents"])
async def view_document(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """Trả nội dung file gốc inline để đọc trong popup (không tải xuống)."""
    return await view_document_controller(session, user, document_id)


@router.get("/documents/{document_id}/text", tags=["documents"])
async def view_document_text(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict:
    """Trả nội dung văn bản đã trích xuất (dùng cho DOCX/PPTX không xem trực tiếp được)."""
    return await view_document_text_controller(session, user, document_id)


@router.put("/documents/{document_id}", response_model=DocumentResponse, tags=["documents"])
async def update_document(
    document_id: str,
    request: UpdateDocumentRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> DocumentResponse:
    """Cập nhật metadata tài liệu. Giảng viên chỉ sửa được tài liệu của mình."""
    return await update_document_controller(session, user, document_id, request)


@router.delete("/documents/{document_id}", response_model=DeleteDocumentResponse, tags=["documents"])
async def delete_document(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> DeleteDocumentResponse:
    """Xóa tài liệu (DB + vector Qdrant). Giảng viên chỉ xóa được của mình."""
    return await delete_document_controller(session, user, document_id)


# ----- Lớp học (Classrooms) & Cô lập tài liệu theo lớp -----


@router.get("/classrooms", response_model=list[ClassroomResponse], tags=["classrooms"])
async def list_classrooms(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[ClassroomResponse]:
    """Danh sách các lớp học (admin và sinh viên thấy tất cả các lớp của mọi giảng viên; giảng viên thấy lớp do mình phụ trách)."""
    return await list_classrooms_controller(session, user)


@router.post("/classrooms", response_model=ClassroomResponse, status_code=201, tags=["classrooms"])
async def create_classroom(
    request: ClassroomCreate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> ClassroomResponse:
    """Tạo một lớp học mới."""
    return await create_classroom_controller(session, user, request)


@router.get("/classrooms/enrolled", response_model=list[ClassroomResponse], tags=["classrooms"])
async def list_enrolled_classrooms(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[ClassroomResponse]:
    """Danh sách các lớp học sinh viên đã tham gia."""
    return await list_enrolled_classrooms_controller(session, user)


@router.post("/classrooms/join", response_model=ClassroomResponse, tags=["classrooms"])
async def join_classroom(
    payload: JoinClassroomRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> ClassroomResponse:
    """Sinh viên tham gia lớp học bằng mã code."""
    return await join_classroom_controller(session, user, payload)


@router.get("/classrooms/{classroom_id}", response_model=ClassroomResponse, tags=["classrooms"])
async def get_classroom(
    classroom_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> ClassroomResponse:
    """Xem thông tin chi tiết lớp học."""
    return await get_classroom_controller(session, user, classroom_id)


@router.put("/classrooms/{classroom_id}", response_model=ClassroomResponse, tags=["classrooms"])
async def update_classroom(
    classroom_id: str,
    request: ClassroomUpdate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> ClassroomResponse:
    """Cập nhật thông tin lớp học."""
    return await update_classroom_controller(session, user, classroom_id, request)


@router.delete("/classrooms/{classroom_id}", tags=["classrooms"])
async def delete_classroom(
    classroom_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    """Xóa lớp học."""
    return await delete_classroom_controller(session, user, classroom_id)


@router.get("/classrooms/{classroom_id}/documents", response_model=list[DocumentResponse], tags=["classrooms"])
async def list_classroom_documents(
    classroom_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[DocumentResponse]:
    """Tài liệu thuộc lớp học này (cô lập 100%, không bị lẫn với lớp khác hay bên ngoài)."""
    return await list_classroom_documents_controller(session, user, classroom_id)


@router.post("/classrooms/{classroom_id}/documents/upload", response_model=UploadDocumentResponse, status_code=201, tags=["classrooms"])
async def upload_classroom_document(
    classroom_id: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    description: str | None = Form(default=None),
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> UploadDocumentResponse:
    """Tải tài liệu trực tiếp vào lớp học (cô lập riêng cho lớp này)."""
    return await upload_document_controller(
        session,
        user,
        file=file,
        classroom_id=classroom_id,
        title=title,
        description=description,
        background_tasks=background_tasks,
    )


@router.get("/classrooms/{classroom_id}/students", response_model=list[StudentResponse], tags=["classrooms"])
async def list_classroom_students(
    classroom_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> list[StudentResponse]:
    """Danh sách sinh viên trong lớp học."""
    return await list_classroom_students_controller(session, user, classroom_id)


@router.post("/classrooms/{classroom_id}/students", response_model=StudentResponse, status_code=201, tags=["classrooms"])
async def add_student_to_classroom(
    classroom_id: str,
    request: AddStudentToClassroomRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> StudentResponse:
    """Thêm sinh viên vào lớp học."""
    return await add_student_to_classroom_controller(session, user, classroom_id, request)


@router.delete("/classrooms/{classroom_id}/students/{student_id}", tags=["classrooms"])
async def remove_student_from_classroom(
    classroom_id: str,
    student_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    """Xóa sinh viên khỏi lớp học."""
    return await remove_student_from_classroom_controller(session, user, classroom_id, student_id)


@router.post("/classrooms/{classroom_id}/leave", tags=["classrooms"])
async def leave_classroom(
    classroom_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict:
    """Sinh viên rời khỏi lớp học."""
    return await leave_classroom_controller(session, user, classroom_id)


# ----- Học vụ: sinh viên + lịch thi (giảng viên/quản trị) -----


@router.get("/students", response_model=list[StudentResponse], tags=["academic"])
async def list_students(
    subject: str | None = None,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> list[StudentResponse]:
    return await list_students_controller(session, user, subject=subject)


@router.post("/students", response_model=StudentResponse, status_code=201, tags=["academic"])
async def create_student(
    request: StudentCreate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> StudentResponse:
    return await create_student_controller(session, user, request)


@router.put("/students/{student_id}", response_model=StudentResponse, tags=["academic"])
async def update_student(
    student_id: str,
    request: StudentUpdate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> StudentResponse:
    return await update_student_controller(session, user, student_id, request)


@router.delete("/students/{student_id}", tags=["academic"])
async def delete_student(
    student_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    return await delete_student_controller(session, user, student_id)


@router.get("/exams/resources", tags=["academic"])
async def get_exam_resources(
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    return await get_exam_resources_controller(session, user)


@router.get("/exams", response_model=list[ExamResponse], tags=["academic"])
async def list_exams(
    subject: str | None = None,
    classroom_id: str | None = None,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[ExamResponse]:
    return await list_exams_controller(session, user, subject=subject, classroom_id=classroom_id)


@router.post("/exams", response_model=ExamResponse, status_code=201, tags=["academic"])
async def create_exam(
    request: ExamCreate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> ExamResponse:
    return await create_exam_controller(session, user, request)


@router.put("/exams/{exam_id}", response_model=ExamResponse, tags=["academic"])
async def update_exam(
    exam_id: str,
    request: ExamUpdate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> ExamResponse:
    return await update_exam_controller(session, user, exam_id, request)


@router.delete("/exams/{exam_id}", tags=["academic"])
async def delete_exam(
    exam_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    return await delete_exam_controller(session, user, exam_id)


# ----- Lịch sử hội thoại Chat AI -----


@router.get("/conversations", response_model=list[ConversationSummary], tags=["conversations"])
async def list_conversations(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[ConversationSummary]:
    return await list_conversations_controller(session, user)


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessageItem],
    tags=["conversations"],
)
async def get_conversation_messages(
    conversation_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[MessageItem]:
    return await get_messages_controller(session, user, conversation_id)


@router.put(
    "/conversations/{conversation_id}",
    response_model=ConversationSummary,
    tags=["conversations"],
)
async def rename_conversation(
    conversation_id: str,
    request: RenameConversationRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> ConversationSummary:
    return await rename_conversation_controller(session, user, conversation_id, request.title)


@router.delete(
    "/conversations/{conversation_id}",
    response_model=DeleteConversationResponse,
    tags=["conversations"],
)
async def delete_conversation(
    conversation_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> DeleteConversationResponse:
    return await delete_conversation_controller(session, user, conversation_id)


# ----- Thống kê realtime cho dashboard -----


@router.get("/stats/overview", response_model=StatsOverview, tags=["stats"])
async def stats_overview(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> StatsOverview:
    return await stats_overview_controller(session, user)


@router.get("/stats/analytics", response_model=StatsAnalytics, tags=["stats"])
async def stats_analytics(
    range: str = Query("30d", pattern="^(30d|7d|24h)$"),
    session: AsyncSession = Depends(get_db),
    admin=Depends(require_admin),
) -> StatsAnalytics:
    return await stats_analytics_controller(session, admin, range)


def _role_name(user) -> str | None:
    return user.role.name if getattr(user, "role", None) else None


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> ChatResponse:
    await reserve_chat_use(
        session,
        user_id=user.id,
        user_role=_role_name(user),
        request_id=request.request_id or str(uuid4()),
    )
    # Nạp lười agent: lần gọi /chat đầu tiên mới build graph, không cản startup.
    from src.agents.graph import agent

    return await chat_controller(
        request, agent, user_id=user.id, user_role=_role_name(user), session=session
    )


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Chat RAG trả lời theo token (Server-Sent Events)."""
    await reserve_chat_use(
        session,
        user_id=user.id,
        user_role=_role_name(user),
        request_id=request.request_id or str(uuid4()),
    )
    return chat_stream_controller(request, user_id=user.id, user_role=_role_name(user))


@router.get("/billing/me", tags=["billing"])
async def billing_me(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> dict:
    return await get_billing_status(session, user_id=user.id, user_role=_role_name(user))


def _extract_ipv4(request: Request | None) -> str:
    if not request:
        return "127.0.0.1"
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        ip = forwarded.split(",")[0].strip()
    elif request.client and request.client.host:
        ip = request.client.host.strip()
    else:
        ip = "127.0.0.1"
    if not ip or ":" in ip:
        ip = "127.0.0.1"
    return ip[:45]


@router.post(
    "/payments/vnpay/create",
    response_model=VnPayPaymentCreateResponse,
    tags=["payments"],
    summary="Create VNPay payment",
    description="Create a Pro (39,000 VND for students) or Lecturer Monthly (129,000 VND for lecturers) checkout URL.",
)
@router.post(
    "/billing/vnpay/checkout",
    response_model=VnPayPaymentCreateResponse,
    tags=["billing"],
    include_in_schema=False,
)
async def vnpay_checkout(
    payload: VnPayPaymentCreateRequest,
    request: Request,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> VnPayPaymentCreateResponse:
    from src.services.billing import (
        LECTURER_PRO_PLAN_CODE,
        STUDENT_PRO_PLAN_CODE,
        _is_lecturer_role,
        _is_student_role,
    )

    user_role = _role_name(user)
    is_student = _is_student_role(user_role)
    is_lecturer = _is_lecturer_role(user_role)
    if not (is_student or is_lecturer):
        raise HTTPException(
            status_code=403,
            detail="Chỉ tài khoản Sinh viên hoặc Giảng viên mới có thể mua gói.",
        )

    plan_code = payload.plan_code
    if "plan_code" not in payload.model_fields_set and is_lecturer:
        plan_code = LECTURER_PRO_PLAN_CODE

    if is_lecturer and plan_code != LECTURER_PRO_PLAN_CODE:
        raise HTTPException(
            status_code=403,
            detail="Tài khoản Giảng viên chỉ được đăng ký Gói Giảng viên (129.000đ/tháng).",
        )
    if is_student and plan_code != STUDENT_PRO_PLAN_CODE:
        raise HTTPException(
            status_code=403,
            detail="Tài khoản Sinh viên chỉ được đăng ký Gói Pro Sinh viên (39.000đ/tháng).",
        )

    if is_student and getattr(user, "role_id", None) is None:
        from src.repositories import user_repo

        student_role = await user_repo.get_role_by_name(session, "student")
        if student_role:
            user.role_id = student_role.id
            await session.commit()

    from src.config import get_settings
    settings = get_settings()

    client_origin = payload.origin or request.headers.get("origin") or request.headers.get("referer")
    if client_origin:
        from urllib.parse import urlparse
        p = urlparse(client_origin)
        if p.scheme and p.netloc:
            client_origin = f"{p.scheme}://{p.netloc}"

    # Nếu đã cấu hình PayOS (ưu tiên nhận tiền qua STK cá nhân VietQR)
    if settings.payos_client_id and settings.payos_api_key and settings.payos_checksum_key:
        result = await create_payos_checkout(
            session,
            user=user,
            return_to=payload.return_to,
            client_origin=client_origin,
            plan_code=plan_code,
        )
        return VnPayPaymentCreateResponse(**result)

    ip_address = _extract_ipv4(request)
    result = await create_vnpay_checkout(
        session,
        user=user,
        ip_address=ip_address,
        return_to=payload.return_to,
        plan_code=plan_code,
    )
    return VnPayPaymentCreateResponse(**result)


@router.get(
    "/payments/receipt/{order_code}",
    response_model=PaymentReceiptResponse,
    tags=["payments"],
    summary="Get payment receipt details",
    description="Lấy thông tin chi tiết biên nhận chuyển khoản (số tiền, người nhận, thời gian, trạng thái gói).",
)
async def payment_receipt(
    order_code: int,
    session: AsyncSession = Depends(get_db),
) -> PaymentReceiptResponse:
    data = await get_payment_receipt(session, order_code=order_code)
    return PaymentReceiptResponse(**data)


@router.post(
    "/payments/payos/reconcile/{order_code}",
    response_model=VnPayReconcileResponse,
    tags=["payments"],
    include_in_schema=False,
)
@router.post(
    "/payments/reconcile/{order_code}",
    response_model=VnPayReconcileResponse,
    tags=["payments"],
    include_in_schema=False,
)
@router.post(
    "/payments/vnpay/reconcile/{order_code}",
    response_model=VnPayReconcileResponse,
    tags=["payments"],
    summary="Check VNPay payment status",
    description="Queries VNPay directly; no inbound IPN callback is required.",
)
async def reconcile_vnpay_payment(
    order_code: int,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> VnPayReconcileResponse:
    from src.services.billing import _is_lecturer_role, _is_student_role

    user_role = _role_name(user)
    if not (_is_student_role(user_role) or _is_lecturer_role(user_role)):
        raise HTTPException(
            status_code=403,
            detail="Chỉ tài khoản Sinh viên hoặc Giảng viên mới được kiểm tra thanh toán gói.",
        )
    result = await session.execute(
        select(PaymentTransaction).where(
            PaymentTransaction.order_code == order_code,
            PaymentTransaction.user_id == user.id,
        )
    )
    payment = result.scalar_one_or_none()
    if payment is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy đơn thanh toán.")

    if payment.status == "paid":
        return VnPayReconcileResponse(
            order_code=order_code,
            status="paid",
            message="Đã xác nhận thanh toán và kích hoạt gói.",
        )

    from src.config import get_settings

    if payment.provider == "payos":
        status = await query_payos_and_reconcile(
            session,
            order_code=order_code,
        )
        msg_pending = "Chưa nhận được giao dịch chuyển khoản PayOS. Vui lòng kiểm tra lại sau khi chuyển tiền."
    else:
        server_ip = (get_settings().vnpay_server_ip or "127.0.0.1").strip()
        status = await query_vnpay_and_reconcile(
            session,
            order_code=order_code,
            ip_address=server_ip,
        )
        msg_pending = "VNPay chưa xác nhận giao dịch. Vui lòng kiểm tra lại sau."

    return VnPayReconcileResponse(
        order_code=order_code,
        status="paid" if status == "paid" else "pending",
        message="Đã xác nhận thanh toán và kích hoạt gói." if status == "paid" else msg_pending,
    )


@router.post(
    "/payments/payos/webhook",
    tags=["payments"],
    summary="PayOS Webhook",
    description="Nhận thông báo chuyển khoản thành công từ PayOS.",
)
async def payos_webhook(
    request: Request,
    session: AsyncSession = Depends(get_db),
) -> dict:
    try:
        body = await request.json()
    except Exception:
        return {"code": "00", "desc": "success"}

    return await process_payos_webhook(session, body)


@router.get(
    "/payments/vnpay/ipn",
    tags=["payments"],
    summary="VNPay server notification",
    description="Server-to-server callback; a valid signature and matching order amount are required.",
)
@router.get("/billing/vnpay/ipn", include_in_schema=False)
async def vnpay_ipn(
    request: Request,
    session: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    return await process_vnpay_ipn(session, vnpay_params_from_request(request))


@router.get(
    "/payments/vnpay/return",
    tags=["payments"],
    summary="VNPay browser return",
    description="Verifies the return signature and redirects to the app.",
)
@router.get("/billing/vnpay/return", include_in_schema=False)
async def vnpay_return(request: Request, session: AsyncSession = Depends(get_db)):
    from src.config import get_settings
    from src.services.billing import (
        _complete_payment,
        _preserve_payment_metadata,
        resolve_payment_plan_code,
        resolve_return_path,
    )

    settings = get_settings()
    tmn_code = (settings.vnpay_tmn_code or "").strip()
    hash_secret = (settings.vnpay_hash_secret or "").strip()
    params = vnpay_params_from_request(request)

    status = "invalid"
    payment = None
    order_code = 0

    try:
        order_code = int(params.get("vnp_TxnRef", "0"))
        amount = int(params.get("vnp_Amount", "0"))
    except (ValueError, TypeError):
        order_code = 0
        amount = 0

    if order_code > 0:
        payment = await session.scalar(
            select(PaymentTransaction).where(PaymentTransaction.order_code == order_code)
        )

    is_valid_sig = bool(hash_secret) and verify_vnpay_signature(params, hash_secret)
    is_matching_tmn = bool(tmn_code) and params.get("vnp_TmnCode", "").strip() == tmn_code

    if is_valid_sig and is_matching_tmn and payment is not None:
        if amount == payment.amount * 100:
            if payment.status == "paid":
                status = "success"
            elif (
                params.get("vnp_ResponseCode") == "00"
                and params.get("vnp_TransactionStatus") == "00"
            ):
                await _complete_payment(
                    session,
                    payment,
                    transaction_ref=params.get("vnp_TransactionNo"),
                    verification_data=params,
                )
                status = "success"
            else:
                payment.status = "failed"
                payment.raw_webhook = _preserve_payment_metadata(payment.raw_webhook, params)
                payment.transaction_ref = params.get("vnp_TransactionNo")
                from src.repositories.notification_repo import create_notification

                await create_notification(
                    session,
                    recipient_id=payment.user_id,
                    notification_type="payment_failed",
                    title="Thanh toán thất bại",
                    message="Giao dịch thanh toán không thành công. Vui lòng thử lại.",
                    action_url="/student/settings",
                    metadata={"order_code": payment.order_code, "provider": payment.provider},
                )
                await session.commit()
                status = "failed"
        else:
            status = "failed"
    elif payment is not None and payment.status == "paid":
        status = "success"

    plan_code = resolve_payment_plan_code(payment)
    custom_return = (
        payment.raw_webhook.get("return_to")
        if payment and isinstance(payment.raw_webhook, dict)
        else None
    )
    return_path = resolve_return_path(custom_return, plan_code)

    frontend_base = (settings.frontend_url or "http://localhost:5173").strip().rstrip("/")
    sep = "&" if "?" in return_path else "?"
    target = f"{frontend_base}{return_path}{sep}payment={status}&order_code={order_code}"
    return RedirectResponse(target, status_code=303)


@router.post("/chat/feedback", response_model=FeedbackResponse, tags=["chat"])
async def chat_feedback(
    request: FeedbackRequest,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> FeedbackResponse:
    """Người dùng đánh giá 1 câu trả lời AI (👍/👎 + lý do) — feedback loop."""
    return await submit_feedback_controller(request, session, user)


@router.delete("/chat/feedback/{message_id}", response_model=FeedbackResponse, tags=["chat"])
async def chat_feedback_delete(
    message_id: str,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> FeedbackResponse:
    """HoÃ n tÃ¡c Ä‘Ã¡nh giÃ¡ ðŸ‘/ðŸ‘Ž cá»§a user hiá»‡n táº¡i cho 1 cÃ¢u tráº£ lá»i AI."""
    return await delete_feedback_controller(message_id, session, user)


@router.get("/chat/feedback/summary", response_model=FeedbackSummary, tags=["chat"])
async def chat_feedback_summary(
    _admin=Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> FeedbackSummary:
    """Tổng hợp feedback cho dashboard admin (tỉ lệ hữu ích, góp ý gần đây)."""
    return await feedback_summary_controller(session)


@router.get("/chat/eval/report", tags=["chat"])
async def chat_eval_report(_admin=Depends(require_admin)) -> dict:
    """Báo cáo đánh giá RAG offline gần nhất (faithfulness, relevancy, latency, cost)."""
    return await eval_report_controller()


@router.post("/chat/signal", tags=["chat"])
async def chat_signal(
    request: SignalRequest,
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> dict:
    """Ghi tín hiệu implicit (hành vi) hoặc system (hệ thống) cho 1 câu trả lời."""
    return await submit_signal_controller(request, session, user)


@router.get("/chat/signals/summary", response_model=SignalsSummary, tags=["chat"])
async def chat_signals_summary(
    _admin=Depends(require_admin),
    session: AsyncSession = Depends(get_db),
) -> SignalsSummary:
    """Tổng hợp tín hiệu implicit + system cho dashboard admin."""
    return await signals_summary_controller(session)


@router.get("/status")
async def agent_status():
    return await agent_status_controller()


@router.get("/diagnostics", tags=["system"])
async def diagnostics(
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> dict:
    """Soi cấu hình runtime (admin) để chẩn đoán lỗi deploy — không lộ secret."""
    return await diagnostics_controller(session)


@router.post("/admin/reindex", tags=["system"])
async def admin_reindex(
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> dict:
    """Đồng bộ lại Qdrant từ DB (admin) — sửa khi chatbot 'không đủ dữ liệu' do
    vector Qdrant lệch với chunks ở DB. Re-embed chunks đã có + dọn điểm mồ côi."""
    from src.services.reindex import reindex_all

    return await reindex_all(session)


# ---------------- Study Aid (Flashcards & Quizzes) ----------------


@router.get(
    "/documents/{document_id}/flashcards",
    response_model=list[FlashcardItem],
    tags=["study-aid"],
    summary="List all flashcards for a document",
)
async def list_document_flashcards(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> list[FlashcardItem]:
    return await list_document_flashcards_controller(session, document_id, user=_user)


@router.post(
    "/documents/{document_id}/flashcards",
    response_model=FlashcardItem,
    tags=["study-aid"],
    summary="Create a flashcard manually",
)
async def create_flashcard(
    document_id: str,
    payload: FlashcardCreate,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> FlashcardItem:
    return await create_flashcard_controller(session, document_id, payload, user=_user)


@router.post(
    "/documents/{document_id}/flashcards/generate",
    response_model=list[FlashcardItem],
    tags=["study-aid"],
    summary="Generate flashcards using AI",
)
async def generate_flashcards(
    document_id: str,
    payload: GenerateFlashcardsRequest,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> list[FlashcardItem]:
    return await generate_flashcards_controller(session, document_id, payload, user=_user)


@router.delete(
    "/flashcards/{flashcard_id}",
    tags=["study-aid"],
    summary="Delete a flashcard",
)
async def delete_flashcard(
    flashcard_id: str,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> dict[str, str]:
    return await delete_flashcard_controller(session, flashcard_id, user=_user)


@router.get(
    "/documents/{document_id}/quizzes",
    response_model=list[QuizSummary],
    tags=["study-aid"],
    summary="List quizzes for a document",
)
async def list_document_quizzes(
    document_id: str,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> list[QuizSummary]:
    return await list_document_quizzes_controller(session, document_id, user=_user)


@router.post(
    "/documents/{document_id}/quizzes/generate",
    response_model=QuizItem,
    tags=["study-aid"],
    summary="Generate a multiple-choice quiz using AI",
)
async def generate_quiz(
    document_id: str,
    payload: GenerateQuizRequest,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> QuizItem:
    return await generate_quiz_controller(session, document_id, payload, user=_user)


@router.get(
    "/quizzes/sample-template",
    tags=["study-aid"],
    summary="Download sample .docx quiz template for importing questions",
)
async def download_sample_quiz_template():
    return await download_sample_quiz_template_controller()


@router.post(
    "/quizzes/parse-docx",
    tags=["study-aid"],
    summary="Parse uploaded .docx file and return extracted questions for preview",
)
async def parse_docx_quiz(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> dict:
    return await parse_docx_quiz_controller(session, user, file)


@router.post(
    "/quizzes/import-docx",
    response_model=QuizItem,
    status_code=201,
    tags=["study-aid"],
    summary="Import quiz questions directly from .docx file",
)
async def import_docx_quiz(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> QuizItem:
    return await import_docx_quiz_controller(session, user, file, title=title)


@router.post(
    "/quizzes/custom",
    response_model=QuizItem,
    status_code=201,
    tags=["study-aid"],
    summary="Create a custom quiz from question list",
)
async def create_custom_quiz(
    payload: CustomQuizCreate,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_admin_or_lecturer),
) -> QuizItem:
    return await create_custom_quiz_controller(session, user, payload)


@router.get(
    "/quizzes/{quiz_id}",
    response_model=QuizItem,
    tags=["study-aid"],
    summary="Get quiz details with questions",
)
async def get_quiz(
    quiz_id: str,
    include_answers: bool = Query(
        default=False,
        description="Hiển thị đáp án đúng và giải thích (chỉ dành cho Giảng viên/Admin hoặc sinh viên đã hoàn thành nộp bài)",
    ),
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> QuizItem:
    return await get_quiz_controller(session, user, quiz_id, include_answers=include_answers)


@router.delete(
    "/quizzes/{quiz_id}",
    tags=["study-aid"],
    summary="Delete a quiz",
)
async def delete_quiz(
    quiz_id: str,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> dict[str, str]:
    return await delete_quiz_controller(session, quiz_id, user=_user)


@router.post(
    "/quizzes/{quiz_id}/submit",
    response_model=QuizSubmitResponse,
    tags=["study-aid"],
    summary="Submit quiz answers and evaluate score",
)
async def submit_quiz(
    quiz_id: str,
    payload: QuizSubmitRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> QuizSubmitResponse:
    return await submit_quiz_controller(session, user, quiz_id, payload)


@router.get(
    "/quizzes/{quiz_id}/attempts",
    response_model=list[UserQuizAttemptItem],
    tags=["study-aid"],
    summary="List attempts for a quiz",
)
async def list_quiz_attempts(
    quiz_id: str,
    session: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> list[UserQuizAttemptItem]:
    return await list_quiz_attempts_controller(session, quiz_id)


@router.get(
    "/study-aid/my-attempts",
    response_model=list[UserQuizAttemptItem],
    tags=["study-aid"],
    summary="List all quiz attempts of current user",
)
async def list_my_attempts(
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[UserQuizAttemptItem]:
    return await list_my_attempts_controller(session, user)


@router.get(
    "/study-aid/recent-submissions",
    response_model=list[RecentSubmissionItem],
    tags=["study-aid"],
    summary="List recent quiz submissions for lecturer or student",
)
async def list_recent_submissions(
    limit: int = 10,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[RecentSubmissionItem]:
    return await list_recent_submissions_controller(session, user, limit=limit)

@router.post(
    "/study-aids/quiz-attempts/{attempt_id}/evaluation",
    response_model=LearningEvaluationResponse,
    tags=["study-aid"],
    summary="Generate AI competency evaluation, strengths, weaknesses and personalized roadmap",
)
async def generate_attempt_evaluation(
    attempt_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> LearningEvaluationResponse:
    return await generate_attempt_evaluation_controller(session, user, attempt_id)


@router.get(
    "/study-aids/quiz-attempts/{attempt_id}/evaluation",
    response_model=LearningEvaluationResponse,
    tags=["study-aid"],
    summary="Get AI evaluation for a quiz attempt",
)
async def get_attempt_evaluation(
    attempt_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> LearningEvaluationResponse:
    return await get_attempt_evaluation_controller(session, user, attempt_id)


@router.get(
    "/study-aids/quiz-attempts/{attempt_id}/review",
    response_model=QuizSubmitResponse,
    tags=["study-aid"],
    summary="Get detailed questions, answers and results of a quiz attempt",
)
async def get_attempt_review(
    attempt_id: str,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> QuizSubmitResponse:
    return await get_attempt_review_controller(session, user, attempt_id)


@router.get(
    "/study-aids/my-evaluations",
    response_model=list[LearningEvaluationResponse],
    tags=["study-aid"],
    summary="List recent learning evaluations of current student",
)
async def list_my_evaluations(
    limit: int = 10,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
) -> list[LearningEvaluationResponse]:
    return await list_my_evaluations_controller(session, user, limit=limit)

@router.post(
    "/reviews",
    response_model=ReviewItem,
    tags=["reviews"],
    summary="Submit customer review/feedback for StudyMind",
)
async def submit_review(
    request: CreateReviewRequest,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_optional_user),
) -> ReviewItem:
    """Người dùng (sinh viên, giảng viên) gửi đánh giá, chấm sao và cảm nhận về StudyMind."""
    return await submit_review_controller(request, session, user)


@router.get(
    "/reviews/public",
    response_model=PublicReviewsResponse,
    tags=["reviews"],
    summary="Get public customer reviews and CSAT statistics",
)
async def get_public_reviews(
    session: AsyncSession = Depends(get_db),
) -> PublicReviewsResponse:
    """Lấy danh sách các đánh giá khách hàng công khai kèm điểm trung bình và phân bổ sao."""
    return await get_public_reviews_controller(session)


@router.get(
    "/admin/reviews",
    response_model=AdminReviewsResponse,
    tags=["admin", "reviews"],
    summary="Get all customer reviews and full CSAT analytics for admin",
)
async def get_admin_reviews(
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> AdminReviewsResponse:
    """Admin lấy danh sách toàn bộ đánh giá của người dùng kèm phân tích CSAT."""
    return await get_admin_reviews_controller(session)


@router.patch(
    "/admin/reviews/{review_id}/toggle-publish",
    response_model=ReviewItem,
    tags=["admin", "reviews"],
    summary="Toggle review publish state",
)
async def toggle_publish_review_route(
    review_id: str,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> ReviewItem:
    """Admin bật/tắt hiển thị đánh giá trên trang chủ."""
    return await toggle_publish_controller(review_id, session)


@router.patch(
    "/admin/reviews/{review_id}/toggle-feature",
    response_model=ReviewItem,
    tags=["admin", "reviews"],
    summary="Toggle review featured state",
)
async def toggle_feature_review_route(
    review_id: str,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> ReviewItem:
    """Admin ghim/bỏ ghim đánh giá nổi bật."""
    return await toggle_feature_controller(review_id, session)


@router.delete(
    "/admin/reviews/{review_id}",
    tags=["admin", "reviews"],
    summary="Delete a customer review",
)
async def delete_review_route(
    review_id: str,
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> dict:
    """Admin xóa một đánh giá khách hàng."""
    return await delete_review_controller(review_id, session)


@router.get(
    "/admin/finance/overview",
    response_model=FinanceReportResponse,
    tags=["admin", "finance"],
    summary="Get financial revenue, cost and transaction report for Admin",
)
async def get_admin_finance_report_route(
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> FinanceReportResponse:
    """Admin theo dõi báo cáo doanh thu, chi phí API, máy chủ và lịch sử giao dịch."""
    return await get_finance_report_controller(session)


@router.post(
    "/tracking/visit",
    response_model=RecordVisitResponse,
    tags=["tracking"],
    summary="Record a web page view/visit",
)
async def record_web_visit_route(
    request_body: RecordVisitRequest,
    req: Request,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_optional_user),
) -> RecordVisitResponse:
    """Ghi nhận lượt xem trang web của sinh viên / khách truy cập."""
    client_host = req.client.host if req.client else None
    user_agent = req.headers.get("user-agent")
    return await record_visit_controller(
        request_body,
        session,
        user=user,
        ip_address=client_host,
        user_agent=user_agent,
    )


@router.get(
    "/admin/traffic/stats",
    response_model=WebTrafficStatsResponse,
    tags=["admin", "traffic"],
    summary="Get web traffic and visitor analytics for Admin",
)
async def get_admin_traffic_stats_route(
    range: str = "14d",
    session: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> WebTrafficStatsResponse:
    """Admin theo dõi thống kê lượt truy cập website, khách duy nhất và top trang phổ biến."""
    return await get_traffic_stats_controller(session, range_key=range)



