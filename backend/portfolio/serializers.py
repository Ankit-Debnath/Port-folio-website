from rest_framework import serializers
from .models import Achievement, Education, Experience, Profile, Project, Skill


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
        if value and value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError('Profile picture must be smaller than 5 MB.')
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


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = '__all__'


class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = '__all__'


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = '__all__'
