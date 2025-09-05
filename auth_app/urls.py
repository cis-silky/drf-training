from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView,
    TaskViewSet,
    TaskAPIView,
    TaskGenericAPIView,
    TaskListAPIView,
    TaskCreateAPIView,
    TaskDetailAPIView,
    # ProfileListView,
    # ProfileUpdateView,
    # RegisterViewForInheritance,
    CompletedTaskListView,
    PendingTaskListView,
    CompleteMultipleTasksView,
    UserWithPhoneListView,
    TagListView,
    LoginWithOTP,
    ValidateOTP,
)
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

# Creates a DRF router object which is responsible for automatically generating URLs for ViewSets.
router = DefaultRouter()

router.register(r"tasks", TaskViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("register/", RegisterView.as_view(), name="register"),
    # path(
    #     "register-inheritance/",
    #     RegisterViewForInheritance.as_view(),
    #     name="register-inheritance",
    # ),
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("tasks-apiview/", TaskAPIView.as_view(), name="task_apiview"),
    path("tasks-genericview/", TaskGenericAPIView.as_view(), name="task_genericview"),
    # ------------- generic with mixins -----------
    path("tasks-g/", TaskListAPIView.as_view(), name="task-list"),
    path("tasks-g/create/", TaskCreateAPIView.as_view(), name="task-create"),
    path("tasks-g/<int:pk>/", TaskDetailAPIView.as_view(), name="task-detail"),
    # ---------------------------------------------
    # path("profile/", ProfileListView.as_view(), name="profile"),
    # path("profile-update/", ProfileUpdateView.as_view(), name="profile-update"),
    path("tasks-completed/", CompletedTaskListView.as_view(), name="completed_tasks"),
    path("tasks/pending/", PendingTaskListView.as_view(), name="pending_tasks"),
    path("users/phone-no/", UserWithPhoneListView.as_view(), name="users_with_phone"),
    path(
        "tasks/complete-multiple/",
        CompleteMultipleTasksView.as_view(),
        name="complete-multiple-tasks",
    ),
    path("tags/", TagListView.as_view(), name="tag_list"),
    path("login-with-otp/", LoginWithOTP.as_view(), name="login-with-otp"),
    path("validate-otp/", ValidateOTP.as_view(), name="validate-otp"),
]
