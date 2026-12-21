from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profile


# User registration serializer

class RegisterSerializer(serializers.Serializer):

    username = serializers.CharField(
        max_length=150,
        validators=[User._meta.get_field('username').validators[0]]
    )

    email = serializers.EmailField(max_length=254)

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    role = serializers.ChoiceField(
        choices=['student', 'recruiter']
    )


    # Validate username

    def validate_username(self, value):

        if User.objects.filter(username__iexact=value).exists():

            raise serializers.ValidationError(
                "Username already registered."
            )

        return value


    # Validate email

    def validate_email(self, value):

        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():

            raise serializers.ValidationError(
                "Email already registered."
            )

        return value


    # Validate password using Django validators

    def validate(self, data):

        temporary_user = User(
            username=data['username'],
            email=data['email']
        )

        try:

            validate_password(
                data['password'],
                user=temporary_user
            )

        except ValidationError as error:

            raise serializers.ValidationError({
                'password': error.messages
            })

        return data


    # Create user and profile

    def create(self, validated_data):

        try:

            with transaction.atomic():

                user = User.objects.create_user(
                    username=validated_data['username'],
                    email=validated_data['email'],
                    password=validated_data['password']
                )

                Profile.objects.create(
                    user=user,
                    role=validated_data['role']
                )

                return user

        except IntegrityError:

            if User.objects.filter(
                username__iexact=validated_data['username']
            ).exists():

                raise serializers.ValidationError({
                    'username': 'Username already registered.'
                })

            raise


# User login serializer

class LoginSerializer(serializers.Serializer):

    username = serializers.CharField()

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate(self, data):

        user = authenticate(
            username=data['username'],
            password=data['password']
        )

        if user is None:

            raise serializers.ValidationError(
                "Invalid username or password."
            )

        data['user'] = user

        return data


# Resume upload serializer

class ResumeUploadSerializer(serializers.ModelSerializer):

    resume = serializers.FileField(required=True)

    class Meta:

        model = Profile

        fields = ['resume']

    def validate_resume(self, value):

        if not value.name.lower().endswith('.pdf'):

            raise serializers.ValidationError(
                "Only PDF files are allowed."
            )

        if value.size > 5 * 1024 * 1024:

            raise serializers.ValidationError(
                "Resume size must not exceed 5 MB."
            )

        if value.read(5) != b'%PDF-':

            raise serializers.ValidationError(
                "Invalid PDF file."
            )

        value.seek(0)

        return value