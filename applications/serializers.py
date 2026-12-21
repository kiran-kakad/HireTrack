from rest_framework import serializers
from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source='student.username',
        read_only=True
    )

    job_title = serializers.CharField(
        source='job.title',
        read_only=True
    )

    company = serializers.CharField(
        source='job.company',
        read_only=True
    )

    class Meta:
        model = Application

        fields = [
            'id',
            'student',
            'student_name',
            'job',
            'job_title',
            'company',
            'status',
            'applied_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'student',
            'status',
            'applied_at',
            'updated_at'
        ]

    def validate_job(self, value):

        if not value.is_active:
            raise serializers.ValidationError(
                "This job is no longer accepting applications."
            )

        return value

    def validate(self, data):

        student = self.context['request'].user
        job = data['job']

        if Application.objects.filter(
            student=student,
            job=job
        ).exists():
            raise serializers.ValidationError(
                "You have already applied for this job."
            )

        return data

class ApplicationStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = Application
        fields = ['status']

    def validate_status(self, value):

        current_status = self.instance.status

        allowed_transitions = {
            'pending': ['shortlisted', 'rejected'],
            'shortlisted': ['selected', 'rejected'],
            'selected': [],
            'rejected': []
        }

        if value == current_status:
            return value

        if value not in allowed_transitions[current_status]:
            raise serializers.ValidationError(
                f"Cannot change status from "
                f"{current_status} to {value}."
            )

        return value