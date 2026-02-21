from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import CustomUser, StudentProfile, LeaveRequest, Attendance


class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
        ]
        read_only_fields = ['id', 'username']  # username is auto-generated from email


class CustomUserRegistrationSerializer(serializers.Serializer):
    """Serializer for creating users during registration (different from CustomUserSerializer)"""
    email = serializers.EmailField(required=True)
    first_name = serializers.CharField(max_length=150, required=True)
    last_name = serializers.CharField(max_length=150, required=True)


class StudentRegistrationSerializer(serializers.ModelSerializer):
    user = CustomUserRegistrationSerializer()
    
    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'user',
            'register_number',
            'phone_number',
            'department',
            'semester',
            'parent_name',
            'parent_email',
            'parent_phone',
        ]
        read_only_fields = ['id']
    
    def create(self, validated_data):
        user_data = validated_data.pop('user')
        
        # Create user
        user = CustomUser.objects.create_user(
            username=user_data['email'],
            email=user_data['email'],
            first_name=user_data.get('first_name', ''),
            last_name=user_data.get('last_name', ''),
            role='student',
            password=self.context.get('password', 'default123')
        )
        
        # Create student profile
        student = StudentProfile.objects.create(
            user=user,
            **validated_data
        )
        
        return student


class StudentListSerializer(serializers.ModelSerializer):
    user = CustomUserSerializer()
    
    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'user',
            'register_number',
            'phone_number',
            'department',
            'semester',
            'parent_name',
            'parent_email',
        ]


class StudentDetailSerializer(serializers.ModelSerializer):
    user = CustomUserSerializer()
    
    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'user',
            'register_number',
            'phone_number',
            'department',
            'semester',
            'parent_name',
            'parent_email',
            'parent_phone',
            'created_at',
            'updated_at',
        ]


class LeaveRequestSerializer(serializers.ModelSerializer):
    student_detail = StudentListSerializer(source='student', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    number_of_days = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = LeaveRequest
        fields = [
            'id',
            'student',
            'student_detail',
            'leave_type',
            'from_date',
            'to_date',
            'number_of_days',
            'reason',
            'status',
            'remarks',
            'document',
            'approved_at',
            'approved_by_name',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'student',
            'remarks',
            'approved_at',
            'approved_by_name',
            'status',
            'created_at',
            'updated_at',
        ]
    
    def validate_document(self, value):
        if value:
            # Check file size (5MB limit)
            if value.size > 5 * 1024 * 1024:
                raise serializers.ValidationError("File size must be under 5MB.")
            
            # Check file extension
            import os
            ext = os.path.splitext(value.name)[1].lower()
            valid_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
            if ext not in valid_extensions:
                raise serializers.ValidationError(
                    "Unsupported file format. Please upload PDF, JPG, or PNG."
                )
        return value
    
    def validate(self, data):
        if data['to_date'] < data['from_date']:
            raise serializers.ValidationError(
                "End date must be after or equal to start date."
            )
        return data


class StudentAdminUpdateSerializer(serializers.ModelSerializer):
    """Serializer for admins to update student profiles"""
    first_name = serializers.CharField(required=False)
    last_name = serializers.CharField(required=False)
    email = serializers.EmailField(required=False)
    
    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'first_name',
            'last_name',
            'email',
            'register_number',
            'phone_number',
            'department',
            'semester',
            'parent_name',
            'parent_email',
            'parent_phone',
        ]
        read_only_fields = ['id']

    def to_representation(self, instance):
        """Map user fields to top-level for the frontend"""
        ret = super().to_representation(instance)
        if instance.user:
            ret['first_name'] = instance.user.first_name
            ret['last_name'] = instance.user.last_name
            ret['email'] = instance.user.email
        return ret

    def validate_register_number(self, value):
        """Handle uniqueness check manually to avoid issues during PATCH"""
        student_id = self.instance.id if self.instance else None
        if StudentProfile.objects.filter(register_number=value).exclude(id=student_id).exists():
            raise serializers.ValidationError("Student with this register number already exists.")
        return value
    
    def update(self, instance, validated_data):
        # Extract user related fields that are not on the Student model
        first_name = validated_data.pop('first_name', None)
        last_name = validated_data.pop('last_name', None)
        email = validated_data.pop('email', None)
        
        user = instance.user
        user_changed = False
        
        # Update User model
        if email is not None and email != user.email:
            if CustomUser.objects.filter(email=email).exclude(id=user.id).exists():
                raise serializers.ValidationError({"email": ["This email is already in use by another user."]})
            user.email = email
            user.username = email
            user_changed = True
        
        if first_name is not None:
            user.first_name = first_name
            user_changed = True
            
        if last_name is not None:
            user.last_name = last_name
            user_changed = True
            
        if user_changed:
            user.save()
        
        # Update Student model fields
        return super().update(instance, validated_data)


class StudentSelfUpdateSerializer(serializers.ModelSerializer):
    """Serializer for students to update their own contact details"""
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    
    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'first_name',
            'last_name',
            'email',
            'register_number',
            'phone_number',
            'department',
            'semester',
            'parent_name',
            'parent_email',
            'parent_phone',
        ]
        read_only_fields = [
            'id',
            'first_name',
            'last_name',
            'email',
            'register_number',
            'department',
            'semester',
        ]


class AdminCreateStudentSerializer(serializers.ModelSerializer):
    """Serializer for admins to create student accounts"""
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    parent_email = serializers.EmailField()
    
    class Meta:
        model = StudentProfile
        fields = [
            'first_name',
            'last_name',
            'email',
            'parent_email',
            'password',
            'register_number',
            'department',
            'semester',
            'phone_number',
            'parent_name',
            'parent_phone',
        ]

    def create(self, validated_data):
        first_name = validated_data.pop('first_name')
        last_name = validated_data.pop('last_name')
        email = validated_data.pop('email')
        password = validated_data.pop('password')
        
        # Create User
        user = CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role='student'
        )
        
        # Create StudentProfile
        student_profile = StudentProfile.objects.create(
            user=user,
            **validated_data
        )
        
        return student_profile


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password transformation"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    confirm_password = serializers.CharField(required=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match.")
        return data

class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['id', 'student', 'date', 'status', 'remarks']
