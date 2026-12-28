from rest_framework import serializers

from .models import Course, Enrollment


class CourseSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.name", read_only=True)

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "description",
            "is_paid",
            "price",
            "teacher_name",
            "created_at",
        )
        read_only_fields = ("id", "teacher_name", "created_at")

    def validate(self, attrs):
        is_paid = attrs.get("is_paid", getattr(self.instance, "is_paid", False))
        price = attrs.get("price", getattr(self.instance, "price", 0))
        if is_paid and (price is None or price <= 0):
            raise serializers.ValidationError({"price": "Paid course needs price > 0."})
        if not is_paid:
            attrs["price"] = 0
        return attrs


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ("id", "course", "amount_paid", "created_at")
        read_only_fields = fields
