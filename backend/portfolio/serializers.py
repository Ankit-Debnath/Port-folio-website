from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import Achievement, Education, Experience, Profile, Project, Skill
from .validators import validate_uploaded_image, validate_uploaded_pdf


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        for field_name in ('profile_image', 'resume'):
            value = getattr(instance, field_name)
            if value and request:
                data[field_name] = request.build_absolute_uri(value.url)
        return data

    def validate_profile_image(self, value):
        if value:
            try:
                validate_uploaded_image(value, label='Profile picture')
            except DjangoValidationError as error:
                raise serializers.ValidationError(error.messages)
        return value

    def validate_resume(self, value):
        if value:
            try:
                validate_uploaded_pdf(value, label='Resume PDF')
            except DjangoValidationError as error:
                raise serializers.ValidationError(error.messages)
        return value

    def update(self, instance, validated_data):
        incoming_image = validated_data.pop('profile_image', None)
        instance = super().update(instance, validated_data)
        if incoming_image:
            instance.profile_image = incoming_image
            instance.save(update_fields=['profile_image'])
        return instance


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ['slug', 'created_at', 'updated_at']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if instance.image and request:
            data['image'] = request.build_absolute_uri(instance.image.url)
        return data

    def validate_image(self, value):
        if value:
            try:
                validate_uploaded_image(value, label='Project image')
            except DjangoValidationError as error:
                raise serializers.ValidationError(error.messages)
        return value


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = '__all__'


class PublicExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = [
            'id',
            'job_title',
            'company',
            'employment_type',
            'location',
            'start_date',
            'end_date',
            'is_current',
            'description',
            'display_order',
        ]


class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = [
            'id',
            'job_title',
            'company',
            'employment_type',
            'location',
            'start_date',
            'end_date',
            'is_current',
            'description',
            'display_order',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_job_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Job title is required.')
        return value

    def validate_company(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Company is required.')
        return value

    def validate_description(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Description is required.')
        return value

    def validate(self, attrs):
        is_current = attrs.get('is_current', getattr(self.instance, 'is_current', False))
        start_date = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end_date = attrs.get('end_date', getattr(self.instance, 'end_date', None))

        if is_current and end_date is not None:
            raise serializers.ValidationError({
                'end_date': 'End date must be empty when currently working in this role.',
            })
        if end_date is not None and start_date is not None and end_date < start_date:
            raise serializers.ValidationError({
                'end_date': 'End date cannot be earlier than start date.',
            })
        return attrs


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = '__all__'
