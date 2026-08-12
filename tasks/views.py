from rest_framework import generics, permissions

from .models import Task
from .permissions import IsOwner
from .serializers import RegisterSerializer, TaskSerializer


class RegisterView(generics.CreateAPIView):
    """Registro público de usuarios."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class TaskListCreateView(generics.ListCreateAPIView):
    """Lista y crea tareas — cada usuario solo ve las suyas."""

    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Detalle/edición/borrado de una tarea — solo el dueño puede acceder."""

    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)
