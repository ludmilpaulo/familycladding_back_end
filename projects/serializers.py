from rest_framework import serializers

from .models import Project, ProjectImage


class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectImage
        fields = ["id", "image"]


def _normalize_media_path(path: str) -> str:
    value = (path or "").strip()
    if "/media/" in value:
        value = value.split("/media/", 1)[1]
    return value.lstrip("/")


class ProjectSerializer(serializers.ModelSerializer):
    pictures = ImageSerializer(many=True, read_only=True)
    picture_paths = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False,
    )
    seo_completeness = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "description",
            "start_date",
            "end_date",
            "pictures",
            "picture_paths",
            "slug",
            "seo_title",
            "meta_description",
            "focus_keyword",
            "related_keywords",
            "og_image",
            "canonical_url",
            "robots_index",
            "robots_follow",
            "locale_status",
            "locale_seo",
            "updated_at",
            "seo_completeness",
        ]

    def get_seo_completeness(self, obj):
        return obj.seo_completeness()

    def _sync_pictures(self, project: Project, paths: list[str]) -> None:
        images = []
        for path in paths:
            clean = _normalize_media_path(path)
            if not clean:
                continue
            image, _ = ProjectImage.objects.get_or_create(image=clean)
            images.append(image)
        project.pictures.set(images)

    def create(self, validated_data):
        paths = validated_data.pop("picture_paths", [])
        project = Project.objects.create(**validated_data)
        if paths:
            self._sync_pictures(project, paths)
        return project

    def update(self, instance, validated_data):
        paths = validated_data.pop("picture_paths", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if paths is not None:
            self._sync_pictures(instance, paths)
        return instance
