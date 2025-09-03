from django.contrib.auth import get_user_model

from rest_framework import serializers

from .models import Task, Tag

User = get_user_model()
import logging

logger = logging.getLogger("myapp")

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


# With multi-table inheritance, you don’t need Profile.objects.create(user=user) — because Profile already includes User fields.
# class RegisterSerializerForInheritance(serializers.ModelSerializer):
#     password = serializers.CharField(write_only=True)
#     phone = serializers.CharField(write_only=True)

#     class Meta:
#         model = Profile  # use Profile, not User
#         fields = ("username", "password", "email", "phone")

#     def create(self, validated_data):
#         # phone = validated_data.pop("phone")

#         return Profile.objects.create_user(**validated_data)


# This logic is for the OneToOneField approach (composition).
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("username", "password", "email", "phone")

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)

        logger.info(
            f"New user created: {user.username}, Email: {user.email}, Phone: {user.phone}"
        )

        return user
        # user = User.objects.create_user(
        #     username=validated_data["username"],
        #     password=validated_data["password"],
        #     email=validated_data.get("email", ""),
        # )
        # return user


class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "phone")


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


"""
many=True : Accept multiple tag IDs ([1, 2, 3]) because tags is ManyToMany.
queryset=Tag.objects.all() : DRF validates that each ID exists in the Tag table. If you pass an invalid ID, it will throw an error.
source="tags" : Tells DRF - “Even though this field is called tag_ids in the serializer, assign it to the tags field in the model.”
write_only=True : You only use this for creating/updating a Task. It won’t appear in GET responses because you already have tags = TagSerializer(...) for that.

PrimaryKeyRelatedField expects a list of IDs (like [1, 2, 3]).
It automatically fetches those Tag objects from the DB (using the queryset).
The source argument tells DRF which model field or property this serializer field should map to.
"""


class TaskSerializer(serializers.ModelSerializer):
    can_edit = serializers.SerializerMethodField()
    message = serializers.SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)  # show tags
    tag_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Tag.objects.all(), source="tags", write_only=True
    )  # accept IDs while creating/updating

    # You can also directly send extra variable to serializer. It is using default context variable "request" so can_edit is directly set here.
    def get_can_edit(self, obj):
        # self.context is a dictionary passed by the view using get_serializer_context(). Sent by ObtainAuthToken class.
        print("------------------self.context---------------------", self.context)
        user = self.context["request"].user
        return obj.author == user

    class Meta:
        model = Task
        fields = "__all__"
        read_only_fields = [
            "author"
        ]  # author is not supposed to be provided by the user — you're handling it internally.

    def get_message(self, obj):
        if self.context.get("show_author_details") == "true":
            author = obj.author
            return "Author is " + author.username

    def validate(self, data):
        title = data.get("title")
        description = data.get("description")

        if title and description and title.strip() == description.strip():
            raise serializers.ValidationError(
                {"description": "Description cannot be the same as title."}
            )
        return data


# class ProfileSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Profile
#         fields = ["bio", "birth_date", "username"]  # show only what you need

#     def validate_username(self, value):
#         if " " in value:
#             raise serializers.ValidationError("Username cannot contain spaces.")
#         return value

#     def validate_birth_date(self, value):
#         from datetime import date

#         if value and value > date.today():
#             raise serializers.ValidationError("Birth date cannot be in the future.")
#         return value


class TaskReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["id", "task", "completed", "author"]


# Used for POST/PUT (includes validations or extra fields)
class TaskWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["task", "completed"]


# the class (cls) → to know which serializer defines the behavior
class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["username"] = user.username

        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        data["user_id"] = self.user.id
        data["email"] = self.user.email

        return data
