from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.blog_serializers import (
    serialize_blog_post_detail,
    serialize_blog_post_summary,
)
from core.models import BlogPost


def _published_queryset():
    return (
        BlogPost.objects.filter(
            is_published=True,
            published_at__isnull=False,
            published_at__lte=timezone.now(),
        )
        .select_related("related_service")
        .prefetch_related("faqs")
    )


def _related_posts(post, limit=3):
    published = _published_queryset().exclude(pk=post.pk)
    related = []
    if post.related_service_id or post.category:
        match = Q()
        if post.related_service_id:
            match |= Q(related_service_id=post.related_service_id)
        if post.category:
            match |= Q(category=post.category)
        related = list(published.filter(match)[:limit])
    if len(related) < limit:
        seen_ids = [item.pk for item in related]
        related += list(
            published.exclude(pk__in=seen_ids)[: limit - len(related)]
        )
    return related


@api_view(["GET"])
@permission_classes([AllowAny])
def public_blog_list(request):
    posts = _published_queryset()
    return Response(
        [serialize_blog_post_summary(post, request) for post in posts]
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def public_blog_detail(request, slug):
    try:
        post = _published_queryset().get(slug=slug)
    except BlogPost.DoesNotExist:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response(
        serialize_blog_post_detail(post, request, related_posts=_related_posts(post))
    )
