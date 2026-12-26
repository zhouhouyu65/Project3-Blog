"""Data model for the personal blog.

A blog post is one ``BlogPost`` record.  Besides the three fields used by the
textbook Blog project (title, text, date_added), every record stores its
``owner`` so that the site can tell who wrote it and who may edit it.
"""
from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """One article published by one registered user."""

    title = models.CharField('标题', max_length=200)
    text = models.TextField('正文')
    date_added = models.DateTimeField('发布时间', auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts',
        verbose_name='作者',
    )

    class Meta:
        # Newest first: the homepage lists every post by date.
        ordering = ['-date_added', '-id']
        verbose_name = '博文'
        verbose_name_plural = '博文'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blogs:post_detail', args=[self.pk])

    @property
    def summary(self):
        """A short plain-text preview used on the homepage."""
        text = ' '.join(self.text.split())
        return text if len(text) <= 120 else text[:120] + '…'
