"""Views for the personal blog.

Page flow
---------
* ``index`` / ``post_detail`` are public: a guest can read everything.
* ``new_post`` requires login; on save it sets ``owner = request.user``.
* ``edit_post`` requires login *and* checks ownership before touching the form;
  another signed-in user gets 403 Forbidden.
"""
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EditPostForm, NewPostForm
from .models import BlogPost


def index(request):
    """Public homepage: author introduction + every post, newest first."""
    posts = BlogPost.objects.select_related('owner').all()
    return render(request, 'blogs/index.html', {'posts': posts})


def post_detail(request, post_id):
    """Public detail page showing one post's full text."""
    post = get_object_or_404(BlogPost.objects.select_related('owner'), pk=post_id)
    return render(request, 'blogs/post_detail.html', {'post': post})


@login_required
def new_post(request):
    """Publish a new post. Guests are redirected to the login page."""
    if request.method == 'POST':
        form = NewPostForm(request.POST)
        if form.is_valid():
            # commit=False lets us attach the signed-in user as the owner.
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect('blogs:post_detail', post_id=post.pk)
    else:
        form = NewPostForm()
    return render(request, 'blogs/post_form.html', {'form': form, 'mode': 'new'})


@login_required
def edit_post(request, post_id):
    """Edit an existing post, but only its owner may do so.

    The ownership check happens *before* the form is processed, so another
    account can neither see the form nor submit a change.
    """
    post = get_object_or_404(BlogPost, pk=post_id)
    if post.owner != request.user:
        raise PermissionDenied('只有文章作者可以编辑这篇文章。')

    if request.method == 'POST':
        form = EditPostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save()  # updates the same record in place
            return redirect('blogs:post_detail', post_id=post.pk)
    else:
        form = EditPostForm(instance=post)
    return render(request, 'blogs/post_form.html',
                  {'form': form, 'mode': 'edit', 'post': post})
