from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Complaint
from .serializers import ComplaintSerializer


class AppealFormView(LoginRequiredMixin, View):
    """Render the appeal form page"""
    template_name = 'accounts/appeal_form.html'
    login_url = 'login'
    
    def get(self, request):
        return render(request, self.template_name)


class ComplaintCreateView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ComplaintSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            {'success': True, 'message': 'Appeal submitted successfully', 'id': serializer.data.get('id')},
            status=status.HTTP_201_CREATED
        )
