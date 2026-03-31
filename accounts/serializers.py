from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import ClientProfile

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    phone = serializers.CharField(required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=['client', 'candidate'], default='client')
    account_type = serializers.ChoiceField(choices=['individual', 'corporate'], default='individual')
    # Individual
    full_name = serializers.CharField(required=False, allow_blank=True)
    # Corporate
    company_name = serializers.CharField(required=False, allow_blank=True)
    vat_number = serializers.CharField(required=False, allow_blank=True)
    contact_person = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value

    def create(self, validated_data):
        account_type = validated_data.pop('account_type', 'individual')
        full_name = validated_data.pop('full_name', '')
        company_name = validated_data.pop('company_name', '')
        vat_number = validated_data.pop('vat_number', '')
        contact_person = validated_data.pop('contact_person', '')

        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            phone=validated_data.get('phone', ''),
            role=validated_data.get('role', 'client'),
        )

        # Create client profile if role is client
        if user.role == 'client':
            ClientProfile.objects.create(
                user=user,
                account_type=account_type,
                full_name=full_name,
                phone=validated_data.get('phone', ''),
                company_name=company_name,
                vat_number=vat_number,
                contact_person=contact_person,
            )

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class OTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'phone', 'role', 'is_email_verified', 'created_at']
        read_only_fields = ['id', 'created_at']


class ClientProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = ClientProfile
        fields = [
            'id', 'email', 'account_type', 'full_name', 'phone',
            'emirates_id_number', 'emirates_id_expiry',
            'company_name', 'trade_license_number', 'trade_license_expiry',
            'vat_number', 'contact_person',
            'auto_billing', 'billing_address',
            'contract_signed', 'contract_signed_at',
            'is_onboarded', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class ClientProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientProfile
        fields = [
            'full_name', 'phone', 'account_type',
            'emirates_id', 'emirates_id_number', 'emirates_id_expiry',
            'company_name', 'trade_license', 'trade_license_number',
            'trade_license_expiry', 'vat_number', 'contact_person',
            'billing_address', 'auto_billing', 'signature_image',
        ]
