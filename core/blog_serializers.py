import math

from core.models import BlogPost
from core.utils import absolute_media_url


def reading_time_minutes(content: str) -> int:
    words = len((content or "").split())
    return max(1, math.ceil(words / 200))


def _related_service_summary(post: BlogPost) -> dict | None:
    service = post.related_service
    if service is None:
        return None
    return {
        "slug": service.slug,
        "title": service.title,
        "tagline": service.tagline,
    }


def serialize_blog_post_summary(post: BlogPost, request) -> dict:
    return {
        "id": post.id,
        "slug": post.slug,
        "title": post.title,
        "excerpt": post.excerpt,
        "cover_image": (
            absolute_media_url(request, post.cover_image)
            if post.cover_image
            else (post.cover_external_url or None)
        ),
        "cover_alt": post.cover_alt,
        "category": post.category,
        "tags": post.tags or [],
        "related_service": _related_service_summary(post),
        "published_at": post.published_at.isoformat() if post.published_at else None,
        "reading_time_minutes": reading_time_minutes(post.content),
    }


def serialize_blog_post_detail(post: BlogPost, request, related_posts=()) -> dict:
    data = serialize_blog_post_summary(post, request)
    data.update(
        {
            "content": post.content,
            "meta_title": post.meta_title,
            "meta_description": post.meta_description,
            "faqs": [
                {
                    "id": item.id,
                    "order": item.order,
                    "question": item.question,
                    "answer": item.answer,
                }
                for item in post.faqs.all()
            ],
            "related_posts": [
                serialize_blog_post_summary(related, request)
                for related in related_posts
            ],
        }
    )
    return data
