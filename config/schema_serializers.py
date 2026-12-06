from rest_framework import serializers


class ErrorResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()


VALIDATION_ERROR_SCHEMA = {
    "type": "object",
    "additionalProperties": {
        "type": "array",
        "items": {
            "type": "string",
        },
    },
}
class JWTErrorMessageSerializer(serializers.Serializer):
    token_class = serializers.CharField()
    token_type = serializers.CharField()
    message = serializers.CharField()


class JWTErrorResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField()
    messages = JWTErrorMessageSerializer(
        many=True,
        required=False,
    )
    
class LoginRequestSerializer(serializers.Serializer):
    username = serializers.CharField(
        help_text="Registered username.",
    )
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
        help_text="Account password.",
    )


class LoginResponseSerializer(serializers.Serializer):
    access = serializers.CharField(
        help_text="Short-lived JWT access token.",
    )
    refresh = serializers.CharField(
        help_text="JWT refresh token used to obtain new access tokens.",
    )
    
class RefreshRequestSerializer(serializers.Serializer):
    refresh = serializers.CharField(
        write_only=True,
        help_text="A valid and unexpired JWT refresh token.",
    )


class RefreshResponseSerializer(serializers.Serializer):
    access = serializers.CharField(
        help_text="New JWT access token.",
    )
    
class AuthenticationErrorSerializer(JWTErrorResponseSerializer):
    code = serializers.CharField(required=False)


BAD_REQUEST_SCHEMA = {
    "anyOf": [
        VALIDATION_ERROR_SCHEMA,
        {
            "type": "object",
            "properties": {
                "detail": {"type": "string"},
            },
            "required": ["detail"],
        },
    ],
}