from django.shortcuts import render
from .serializers import (
    RegisterSerializer,
    TaskSerializer,
    UserListSerializer,
    # ProfileSerializer,
    TaskWriteSerializer,
    TaskReadSerializer,
    # RegisterSerializerForInheritance,
)
from .models import Task, PendingTask, CompletedTask, CustomUserWithPhone
from .permission import IsTaskAuthorOrReadOnly
from rest_framework import viewsets
from rest_framework import generics
from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework import status
from django.db import transaction
import logging
from rest_framework.pagination import PageNumberPagination
<<<<<<< Updated upstream
=======
from rest_framework.permissions import DjangoModelPermissions
from rest_framework.decorators import action
>>>>>>> Stashed changes

logger = logging.getLogger("myapp")


# Create your views here.
User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()  # Tells what data to fetch
    serializer_class = RegisterSerializer  # Tells how to convert model to JSON


# class RegisterViewForInheritance(generics.CreateAPIView):
#     queryset = Profile.objects.all()  # Tells what data to fetch
#     serializer_class = (
#         RegisterSerializerForInheritance  # Tells how to convert model to JSON
#     )


# class ProfileListView(generics.RetrieveAPIView):
#     serializer_class = ProfileSerializer
#     permission_classes = [IsAuthenticated]

#     def get_object(self):
#         return self.request.user.profile


# class ProfileUpdateView(generics.UpdateAPIView):
#     serializer_class = ProfileSerializer
#     permission_classes = [IsAuthenticated]

#     def get_object(self):
#         return self.request.user.profile


class UserWithPhoneListView(generics.ListAPIView):
    queryset = CustomUserWithPhone.objects.all()
    serializer_class = UserListSerializer


class CompletedTaskListView(generics.ListAPIView):
    queryset = CompletedTask.objects.all()
    serializer_class = TaskSerializer


class PendingTaskListView(generics.ListAPIView):
    queryset = PendingTask.objects.all()
    serializer_class = TaskSerializer


class CompleteMultipleTasksView(APIView):
    """
    New functionality:
    Mark multiple tasks as completed atomically.
    """

    @transaction.atomic
    def post(self, request):
        task_ids = request.data.get("task_ids", [])

        if not task_ids:
            return Response(
                {"error": "No task IDs provided."}, status=status.HTTP_400_BAD_REQUEST
            )

        tasks = Task.objects.filter(id__in=task_ids)

        if tasks.count() != len(task_ids):
            return Response(
                {"error": "Some tasks do not exist."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # All updates happen in one transaction
        for task in tasks:
            task.completed = True
            task.save()

        return Response(
            {"message": f"{len(tasks)} tasks marked as completed."},
            status=status.HTTP_200_OK,
        )


class TaskPagination(PageNumberPagination):
    page_size = 1
    page_size_query_param = "page_size"  # allow client to override page size
    max_page_size = 50


# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ USING VIEWSET ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskAuthorOrReadOnly]
    pagination_class = TaskPagination

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
        logger.info(f"New task created.")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["show_author_details"] = "true"
        return context
    
    @action(detail=False, methods=['get'])
    def completed_tasks(self, request):
        completed_tasks = self.get_queryset().filter(completed=True)
        page = self.paginate_queryset(completed_tasks)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(completed_tasks, many=True)
        return Response(serializer.data)
        

    # def get_serializer_class(self):
    #     if self.request.method in ["POST", "PUT", "PATCH"]:
    #         return TaskWriteSerializer
    #     return TaskReadSerializer


# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ USING APIVIEW ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class TaskAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTaskAuthorOrReadOnly]

    def get(self, request):
        tasks = Task.objects.filter(author=self.request.user)
        # serializer = TaskSerializer(tasks, many=True, context={"request": request})
        serializer = TaskSerializer(
            tasks, many=True, context=self.get_serializer_context()
        )
        return Response(serializer.data)

    def post(self, request):
        serializer = TaskSerializer(
            data=request.data, context=self.get_serializer_context()
        )
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

    def get_serializer_context(self):
        return {"request": self.request, "show_author_details": "true"}


class TaskGenericAPIView(GenericAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskAuthorOrReadOnly]

    def get_queryset(self):
        # Only return tasks created by the logged-in user
        return Task.objects.filter(author=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["show_author_details"] = "true"
        return context

    def get(self, request, *args, **kwargs):
        tasks = self.get_queryset()
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk=None, *args, **kwargs):
        task = self.get_queryset().filter(pk=pk).first()
        if not task:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(task, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk=None, *args, **kwargs):
        task = self.get_queryset().filter(pk=pk).first()
        if not task:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskListAPIView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)


class TaskCreateAPIView(generics.CreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


# 🔹 Retrieve a single task (only if user is the author)
class TaskDetailAPIView(generics.RetrieveAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskAuthorOrReadOnly]

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)


# 🔹 Update a task (only by the author)
class TaskUpdateAPIView(generics.UpdateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskAuthorOrReadOnly]

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)


# 🔹 Delete a task (only by the author)
class TaskDeleteAPIView(generics.DestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskAuthorOrReadOnly]

    def get_queryset(self):
        return Task.objects.filter(author=self.request.user)
