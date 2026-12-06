from django.contrib.auth import get_user_model
from rest_framework import generics, permissions
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from drf_spectacular.utils import (
    extend_schema,
    OpenApiResponse,
    OpenApiExample,
)

from config.schema_serializers import (
    ErrorResponseSerializer,
    JWTErrorResponseSerializer,
    LoginRequestSerializer,
    LoginResponseSerializer,
    RefreshRequestSerializer,
    RefreshResponseSerializer,
    AuthenticationErrorSerializer,
    VALIDATION_ERROR_SCHEMA,
)

from .serializers import RegisterSerializer, UserProfileSerializer


User = get_user_model()


@extend_schema(
    tags=["Authentication"],
    summary="Register a new customer",
    description=(
        "Create a new customer account. "
        "The username and email must be unique. "
        "Email addresses are normalized to lowercase. "
        "Passwords must match and satisfy Django's "
        "configured password validators. "
        "Password fields are never returned in the response."
    ),
    request=RegisterSerializer,
    examples=[
        OpenApiExample(
            "Customer registration",
            summary="Valid registration request",
            value={
                "username": "newcustomer",
                "email": "customer@example.com",
                "password": "ExamplePassword456!",
                "password2": "ExamplePassword456!",
            },
            request_only=True,
        ),
        OpenApiExample(
            "Successful registration",
            value={
                "id": 1,
                "username": "newcustomer",
                "email": "customer@example.com",
            },
            response_only=True,
            status_codes=["201"],
        ),
        OpenApiExample(
            "Duplicate email",
            value={
                "email": [
                    "This email is already registered."
                ],
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Password mismatch",
            value={
                "password": [
                    "Passwords do not match."
                ],
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Missing email",
            value={
                "email": [
                    "This field is required."
                ],
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Malformed JSON",
            value={
                "detail": "JSON parse error - invalid JSON."
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Invalid JWT token",
            value={
                "detail": "Given token not valid for any token type",
                "code": "token_not_valid",
                "messages": [
                    {
                        "token_class": "AccessToken",
                        "token_type": "access",
                        "message": "Token is invalid",
                    }
                ],
            },
            response_only=True,
            status_codes=["401"],
        ),
    ],
    responses={
        201: OpenApiResponse(
            response=RegisterSerializer,
            description="Customer account created successfully.",
        ),
        400: OpenApiResponse(
            response={
                "oneOf": [
                    VALIDATION_ERROR_SCHEMA,
                    {
                        "type": "object",
                        "properties": {
                            "detail": {"type": "string"},
                        },
                        "required": ["detail"],
                    },
                ],
            },
            description="Invalid registration data or malformed request.",
        ),
        401: OpenApiResponse(
            response=JWTErrorResponseSerializer,
            description="Invalid or expired JWT credentials.",
        ),
        403: OpenApiResponse(
            response=ErrorResponseSerializer,
            description="CSRF validation failed during session authentication.",
        ),
    },
)
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

@extend_schema(
    tags=["Authentication"],
    summary="Log in and obtain JWT tokens",
    description=(
        "Authenticate a user using their username and password. "
        "Returns an access token and a refresh token "
        "when the credentials are valid. "
        "The access token expires after 5 minutes. "
        "The refresh token expires after 24 hours."
    ),
    auth=[],
    request=LoginRequestSerializer,
    examples=[
        OpenApiExample(
            "Login credentials",
            value={
                "username": "newcustomer",
                "password": "ExamplePassword456!",
            },
            request_only=True,
        ),
        OpenApiExample(
            "Successful authentication",
            value={
                "access": "<access_token>",
                "refresh": "<refresh_token>",
            },
            response_only=True,
            status_codes=["200"],
        ),
        OpenApiExample(
            "Missing password",
            value={
                "password": ["This field is required."],
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Missing username",
            value={
                "username": ["This field is required."],
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Malformed JSON",
            value={
                "detail": "JSON parse error - invalid JSON.",
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Invalid credentials",
            value={
                "detail": (
                    "No active account found "
                    "with the given credentials"
                ),
            },
            response_only=True,
            status_codes=["401"],
        ),
    ],
    responses={
        200: OpenApiResponse(
            response=LoginResponseSerializer,
            description="Authentication successful.",
        ),
        400: OpenApiResponse(
            response={
                "oneOf": [
                    VALIDATION_ERROR_SCHEMA,
                    {
                        "type": "object",
                        "properties": {
                            "detail": {"type": "string"},
                        },
                        "required": ["detail"],
                    },
                ],
            },
            description="Invalid login data or malformed request.",
        ),
        401: OpenApiResponse(
            response=ErrorResponseSerializer,
            description="Invalid credentials or inactive account.",
        ),
    },
)
class LoginView(TokenObtainPairView):
    pass

@extend_schema(
    tags=["Authentication"],
    summary="Refresh an access token",
    description=(
        "Exchange a valid refresh token for a new access token "
        "without requiring the user to log in again. "
        "The refresh token must be valid and unexpired. "
        "The new access token expires after 5 minutes. "
        "Refresh token rotation is disabled."
    ),
    auth=[],
    request=RefreshRequestSerializer,
    examples=[
        OpenApiExample(
            "Refresh token request",
            value={
                "refresh": "<refresh_token>",
            },
            request_only=True,
        ),
        OpenApiExample(
            "Successful token refresh",
            value={
                "access": "<new_access_token>",
            },
            response_only=True,
            status_codes=["200"],
        ),
        OpenApiExample(
            "Missing refresh token",
            value={
                "refresh": ["This field is required."],
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Malformed JSON",
            value={
                "detail": "JSON parse error - invalid JSON.",
            },
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Invalid refresh token",
            value={
                "detail": "Token is invalid",
                "code": "token_not_valid",
            },
            response_only=True,
            status_codes=["401"],
        ),
        OpenApiExample(
            "Incorrect token type",
            value={
                "detail": "Token has wrong type",
                "code": "token_not_valid",
            },
            response_only=True,
            status_codes=["401"],
        ),
    ],
    responses={
        200: OpenApiResponse(
            response=RefreshResponseSerializer,
            description="Access token refreshed successfully.",
        ),
        400: OpenApiResponse(
            response={
                "oneOf": [
                    VALIDATION_ERROR_SCHEMA,
                    {
                        "type": "object",
                        "properties": {
                            "detail": {"type": "string"},
                        },
                        "required": ["detail"],
                    },
                ],
            },
            description="Invalid request data or malformed JSON.",
        ),
        401: OpenApiResponse(
            response=JWTErrorResponseSerializer,
            description="Invalid, expired, or incorrect token type.",
        ),
    },
)
class RefreshTokenView(TokenRefreshView):
    pass

@extend_schema(
    tags=["Authentication"],
    summary="Retrieve the authenticated user's profile",
    description=(
        "Returns the profile of the currently authenticated user. "
        "Requires a valid JWT access token."
    ),
    responses={
        200: UserProfileSerializer,
        401: OpenApiResponse(
            response=AuthenticationErrorSerializer,
            description="Missing, invalid, or expired access token.",
        ),
    },
    examples=[
        OpenApiExample(
            "Missing authentication",
            value={
                "detail": (
                    "Authentication credentials were not provided."
                ),
            },
            response_only=True,
            status_codes=["401"],
        ),
    ],
)
class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user