from django.core.paginator import Paginator
from django.db.models import Count
from django.utils import timezone

from .models import Post


POSTS_BY_PAGE = 10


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


def annotate_comment_count(posts):
    return posts.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')


def paginate_posts(request, posts):
    return Paginator(posts, POSTS_BY_PAGE).get_page(
        request.GET.get('page')
    )
