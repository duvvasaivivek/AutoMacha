import logging
from django.db import transaction
from rest_framework import status, views
from rest_framework.generics import CreateAPIView, RetrieveAPIView, RetrieveUpdateAPIView
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import CurrentUserSerializer, UserRegistrationSerializer, UserProfileSerializer


auth_logger = logging.getLogger('auth')


class UserRegistrationView(CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        auth_logger.info(
            "User Registration Success | User ID: %d | Username: %s | Roll Number: %s | Email: %s",
            user.id,
            user.username,
            user.roll_number,
            user.institute_email,
        )

        response_data = {
            "message": "User registered successfully.",
            "user": {
                "id": user.id,
                "username": user.username,
                "roll_number": user.roll_number,
                "institute_email": user.institute_email,
            }
        }
        return Response(response_data, status=status.HTTP_201_CREATED)


class CurrentUserView(RetrieveAPIView):
    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserProfileView(RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)
        instance = self.get_object()
        
        # Check if profile_picture removal is explicitly requested (e.g. clear_picture=true or profile_picture='')
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        old_picture = instance.profile_picture
        old_name = old_picture.name if old_picture else None
        clear_picture = data.get('clear_picture') == 'true' or (
            'profile_picture' in data and data.get('profile_picture') in ['', 'null', None]
        )
        if clear_picture:
            data['profile_picture'] = None

        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            self.perform_update(serializer)
            if old_name and old_name != instance.profile_picture.name:
                storage = old_picture.storage
                transaction.on_commit(lambda: storage.delete(old_name))

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)

    def perform_update(self, serializer):
        user = serializer.save()
        auth_logger.info("User Profile Updated | User ID: %d | Username: %s", user.id, user.username)


class UserLogoutView(views.APIView):
    """
    Authenticated logout endpoint that blacklists the user's refresh token.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh_token') or request.data.get('refresh')
        if not refresh_token:
            return Response({"detail": "Refresh token is required for logout."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = RefreshToken(refresh_token)
            if str(token.get('user_id')) != str(request.user.pk):
                return Response({"detail": "Refresh token does not belong to this user."}, status=status.HTTP_400_BAD_REQUEST)
            token.blacklist()
            auth_logger.info("User Logout Success | User ID: %d | Username: %s", request.user.id, request.user.username)
            return Response({"message": "Successfully logged out."}, status=status.HTTP_200_OK)
        except Exception as e:
            auth_logger.warning("User Logout Failed | User ID: %d | Error: %s", request.user.id, str(e))
            return Response({"detail": "Invalid or expired refresh token."}, status=status.HTTP_400_BAD_REQUEST)

