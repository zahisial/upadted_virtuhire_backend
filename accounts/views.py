from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from .models import ClientProfile
from .serializers import (
    RegisterSerializer, LoginSerializer,
    OTPRequestSerializer, OTPVerifySerializer,
    UserSerializer, ClientProfileSerializer, ClientProfileUpdateSerializer,
)
from .email import generate_otp, send_otp_email, send_welcome_email

User = get_user_model()


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """Register a new user (client or candidate)."""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()

        # Generate and send OTP
        otp = generate_otp()
        user.otp_code = otp
        user.otp_created_at = timezone.now()
        user.save()
        send_otp_email(user.email, otp)

        tokens = get_tokens_for_user(user)
        return Response({
            'message': 'Account created. Please verify your email.',
            'user': UserSerializer(user).data,
            'tokens': tokens,
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """Login with email + password."""
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(password):
            return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_active:
            return Response({'detail': 'Account deactivated'}, status=status.HTTP_403_FORBIDDEN)

        tokens = get_tokens_for_user(user)

        response_data = {
            'user': UserSerializer(user).data,
            'tokens': tokens,
        }

        # Include client profile if exists
        if hasattr(user, 'client_profile'):
            response_data['client_profile'] = ClientProfileSerializer(user.client_profile).data

        return Response(response_data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_otp(request):
    """Send OTP to email for verification."""
    serializer = OTPRequestSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'No account with this email'}, status=status.HTTP_404_NOT_FOUND)

        otp = generate_otp()
        user.otp_code = otp
        user.otp_created_at = timezone.now()
        user.save()
        send_otp_email(email, otp)
        return Response({'detail': 'OTP sent to your email'})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_otp(request):
    """Verify OTP code."""
    serializer = OTPVerifySerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        otp = serializer.validated_data['otp']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

        # Check OTP expiry (10 minutes)
        if user.otp_created_at and timezone.now() - user.otp_created_at > timedelta(minutes=10):
            return Response({'detail': 'OTP expired. Please request a new one.'}, status=status.HTTP_400_BAD_REQUEST)

        if user.otp_code != otp:
            return Response({'detail': 'Invalid OTP code'}, status=status.HTTP_400_BAD_REQUEST)

        user.is_email_verified = True
        user.otp_code = ''
        user.save()

        # Send welcome email
        name = ''
        if hasattr(user, 'client_profile'):
            name = user.client_profile.full_name or user.client_profile.company_name
        send_welcome_email(user.email, name)

        tokens = get_tokens_for_user(user)
        return Response({
            'detail': 'Email verified successfully',
            'tokens': tokens,
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def me(request):
    """Get current user info."""
    user = request.user
    data = UserSerializer(user).data

    if hasattr(user, 'client_profile'):
        data['client_profile'] = ClientProfileSerializer(user.client_profile).data

    return Response(data)


@api_view(['PUT', 'PATCH'])
@parser_classes([MultiPartParser, FormParser])
def update_profile(request):
    """Update client profile (including file uploads)."""
    try:
        profile = request.user.client_profile
    except ClientProfile.DoesNotExist:
        return Response({'detail': 'No client profile found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ClientProfileUpdateSerializer(profile, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(ClientProfileSerializer(profile).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def sign_contract(request):
    """Client signs the service agreement."""
    try:
        profile = request.user.client_profile
    except ClientProfile.DoesNotExist:
        return Response({'detail': 'No client profile found'}, status=status.HTTP_404_NOT_FOUND)

    signature = request.data.get('signature')
    if not signature:
        return Response({'detail': 'Signature is required'}, status=status.HTTP_400_BAD_REQUEST)

    profile.contract_signed = True
    profile.contract_signed_at = timezone.now()
    profile.signature_image = signature
    profile.save()

    return Response({
        'detail': 'Contract signed successfully',
        'signed_at': profile.contract_signed_at,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_list_clients(request):
    """Admin: list all clients."""
    profiles = ClientProfile.objects.select_related('user').all().order_by('-created_at')
    return Response(ClientProfileSerializer(profiles, many=True).data)


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_client_detail(request, pk):
    """Admin: get single client detail."""
    try:
        profile = ClientProfile.objects.select_related('user').get(pk=pk)
    except ClientProfile.DoesNotExist:
        return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(ClientProfileSerializer(profile).data)
