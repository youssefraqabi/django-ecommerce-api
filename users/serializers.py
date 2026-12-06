from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        allow_blank=False,
        help_text="A valid and unique email address.",
    )
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )
    
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )
    
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "password2",
        ]
        read_only_fields = ["id"]
        
    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({
                "password": "Passwords do not match."
            })

        email = attrs["email"].strip().lower()

        user = User(
            username=attrs["username"],
            email=email,
        )

        try:
            validate_password(
                attrs["password"],
                user=user,
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError({
                "password": exc.messages
            })

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError({
                "email": "This email is already registered."
            })

        attrs["email"] = email

        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    **validated_data
                )

        except IntegrityError as exc:
            cause = exc.__cause__

            constraint_name = getattr(
                getattr(cause, "diag", None),
                "constraint_name",
                None,
            )

            if constraint_name == "auth_user_email_ci_unique":
                raise serializers.ValidationError({
                    "email": [
                        "This email is already registered."
                    ]
                }) from exc

            if constraint_name == "auth_user_username_key":
                raise serializers.ValidationError({
                    "username": [
                        "This username is already registered."
                    ]
                }) from exc

            raise

        return user
    
class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "date_joined",
        ]
        read_only_fields = fields