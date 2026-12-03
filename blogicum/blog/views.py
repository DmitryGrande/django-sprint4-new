from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from users.forms import ProfileForm

from .forms import CommentForm, PostForm
from .models import Category, Comment, Post
from .utils import get_published_posts


User = get_user_model()
POSTS_BY_PAGE = 10


def annotate_comment_count(posts):
    return posts.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')


def paginate_posts(request, posts):
    return Paginator(posts, POSTS_BY_PAGE).get_page(
        request.GET.get('page')
    )


def index(request):
    posts = annotate_comment_count(get_published_posts())
    page_obj = paginate_posts(request, posts)
    return render(
        request,
        'blog/index.html',
        {'page_obj': page_obj},
    )


def post_detail(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    is_author = (
        request.user.is_authenticated
        and request.user == post.author
    )
    is_published = (
        post.is_published
        and post.category.is_published
        and post.pub_date <= timezone.now()
    )

    if not is_author and not is_published:
        raise Http404

    context = {
        'post': post,
        'comments': post.comments.select_related('author').all(),
        'form': CommentForm(),
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )

    posts = annotate_comment_count(
        get_published_posts(category=category)
    )
    page_obj = paginate_posts(request, posts)

    return render(
        request,
        'blog/category.html',
        {
            'category': category,
            'page_obj': page_obj,
        },
    )


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(
        get_published_posts(),
        pk=post_id,
    )

    form = CommentForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post.pk)

    context = {
        'post': post,
        'comments': post.comments.select_related('author').all(),
        'form': form,
    }
    return render(request, 'blog/detail.html', context)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id,
        author=request.user,
    )

    form = CommentForm(
        request.POST or None,
        instance=comment,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)

    context = {
        'comment': comment,
        'form': form,
    }
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id,
        author=request.user,
    )

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(
        request,
        'blog/comment.html',
        {'comment': comment},
    )


@login_required
def create_post(request):
    form = PostForm(
        request.POST or None,
        request.FILES or None,
    )
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.pk)

    form = PostForm(
        request.POST or None,
        request.FILES or None,
        instance=post,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post.pk)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.pk)

    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)

    return render(
        request,
        'blog/create.html',
        {'form': PostForm(instance=post)},
    )


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)

    posts = get_published_posts(author=profile_user)
    if request.user == profile_user:
        posts = Post.objects.filter(author=profile_user)

    posts = posts.select_related(
        'author', 'category', 'location'
    )
    posts = annotate_comment_count(posts)
    page_obj = paginate_posts(request, posts)

    return render(
        request,
        'blog/profile.html',
        {
            'profile': profile_user,
            'page_obj': page_obj,
        },
    )


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST or None,
        instance=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)

    return render(request, 'blog/user.html', {'form': form})
