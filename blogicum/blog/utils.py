from django.utils import timezone

from .models import Post


def get_published_posts(**filters):
    return Post.objects.filter(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
        **filters,
    ).select_related(
        'category',
        'location',
        'author',
    )
