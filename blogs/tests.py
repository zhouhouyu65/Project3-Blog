"""Automated checks for the Project 3 requirements.

Run with:  python manage.py test blogs -v 2
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost

User = get_user_model()


class BlogTestCase(TestCase):
    """Shared fixtures: two authors, one other reader, two dated posts."""

    def setUp(self):
        self.author = User.objects.create_user('zhouhouyu', password='blog123456')
        self.other = User.objects.create_user('kai', password='kai123456')
        self.superuser = User.objects.create_superuser(
            'admin', 'admin@example.com', 'admin123456')

        self.post_old = BlogPost.objects.create(
            title='我的第一篇博客', text='第一篇的正文内容。', owner=self.author)
        self.post_new = BlogPost.objects.create(
            title='Django 入门笔记', text='第二篇的正文内容。', owner=self.author)

    # ---------- public reading ----------

    def test_homepage_is_public_and_lists_posts_newest_first(self):
        response = self.client.get(reverse('blogs:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '周厚宇')          # author introduction
        self.assertContains(response, '我的第一篇博客')
        self.assertContains(response, 'Django 入门笔记')
        posts = list(response.context['posts'])
        self.assertEqual(posts[0].pk, self.post_new.pk)  # newest first
        self.assertEqual(posts[1].pk, self.post_old.pk)

    def test_homepage_shows_dates(self):
        response = self.client.get(reverse('blogs:index'))
        self.assertContains(response, self.post_old.date_added.strftime('%Y年'))
        self.assertContains(response, self.post_old.date_added.strftime('%d'))

    def test_post_detail_is_public(self):
        response = self.client.get(
            reverse('blogs:post_detail', args=[self.post_old.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '我的第一篇博客')
        self.assertContains(response, '第一篇的正文内容。')

    # ---------- guests must sign in to write ----------

    def test_guest_is_redirected_to_login_for_new_post(self):
        url = reverse('blogs:new_post')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response['Location'])
        self.assertIn('next=' + url, response['Location'])

    def test_guest_cannot_create_post_by_post_request(self):
        before = BlogPost.objects.count()
        response = self.client.post(reverse('blogs:new_post'),
                                    {'title': '访客文章', 'text': '不应创建'})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response['Location'])
        self.assertEqual(BlogPost.objects.count(), before)

    def test_guest_is_redirected_to_login_for_edit(self):
        url = reverse('blogs:edit_post', args=[self.post_old.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response['Location'])

    def test_guest_cannot_edit_post_by_post_request(self):
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.post_old.pk]),
            {'title': '访客篡改', 'text': '不应保存'})
        self.assertEqual(response.status_code, 302)
        self.post_old.refresh_from_db()
        self.assertEqual(self.post_old.title, '我的第一篇博客')

    # ---------- author publishes and edits ----------

    def test_new_post_form_is_empty_for_signed_in_user(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('blogs:new_post'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '写新文章')
        self.assertNotContains(response, 'value="我的第一篇博客"')

    def test_author_creates_new_post_and_owner_is_signed_in_user(self):
        self.client.force_login(self.author)
        before = BlogPost.objects.count()
        response = self.client.post(reverse('blogs:new_post'), {
            'title': '在深大图书馆写代码的一个下午',
            'text': '今天在图书馆写 Django，收获很多。',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), before + 1)
        post = BlogPost.objects.get(title='在深大图书馆写代码的一个下午')
        self.assertEqual(post.owner, self.author)        # owner set automatically
        self.assertRedirects(response,
                             reverse('blogs:post_detail', args=[post.pk]))

    def test_new_post_with_empty_title_is_rejected(self):
        self.client.force_login(self.author)
        before = BlogPost.objects.count()
        response = self.client.post(reverse('blogs:new_post'),
                                    {'title': '   ', 'text': '只有正文'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), before)

    def test_edit_form_loads_existing_title_and_text(self):
        self.client.force_login(self.author)
        response = self.client.get(
            reverse('blogs:edit_post', args=[self.post_old.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '我的第一篇博客')
        self.assertContains(response, '第一篇的正文内容。')

    def test_author_edits_title_of_own_post_in_place(self):
        self.client.force_login(self.author)
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.post_old.pk]), {
                'title': '我的第一篇博客（修订版）',
                'text': '第一篇的正文内容。',
            })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), before)   # same row, not a copy
        self.post_old.refresh_from_db()
        self.assertEqual(self.post_old.title, '我的第一篇博客（修订版）')
        self.assertEqual(self.post_old.owner, self.author)
        # reloading the page shows the new title
        detail = self.client.get(
            reverse('blogs:post_detail', args=[self.post_old.pk]))
        self.assertContains(detail, '我的第一篇博客（修订版）')

    def test_author_sees_edit_button_but_other_user_does_not(self):
        url = reverse('blogs:post_detail', args=[self.post_old.pk])
        self.client.force_login(self.author)
        self.assertContains(self.client.get(url), '编辑这篇文章')
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(url), '编辑这篇文章')

    # ---------- another account is refused ----------

    def test_other_signed_in_user_cannot_open_edit_form(self):
        self.client.force_login(self.other)
        response = self.client.get(
            reverse('blogs:edit_post', args=[self.post_old.pk]))
        self.assertEqual(response.status_code, 403)

    def test_other_signed_in_user_cannot_save_edit(self):
        self.client.force_login(self.other)
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.post_old.pk]), {
                'title': 'Kai 篡改的标题',
                'text': 'Kai 篡改的正文',
            })
        self.assertEqual(response.status_code, 403)
        self.post_old.refresh_from_db()
        self.assertEqual(self.post_old.title, '我的第一篇博客')
        self.assertEqual(self.post_old.text, '第一篇的正文内容。')

    def test_ownership_is_checked_before_form_validation(self):
        """A non-owner gets 403 even when sending an invalid (empty) form."""
        self.client.force_login(self.other)
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.post_old.pk]),
            {'title': '', 'text': ''})
        self.assertEqual(response.status_code, 403)

    # ---------- records are independent and persistent ----------

    def test_two_posts_with_same_title_are_separate_records(self):
        twin = BlogPost.objects.create(
            title='我的第一篇博客', text='同名但不同的文章。', owner=self.author)
        self.assertNotEqual(twin.pk, self.post_old.pk)
        self.client.force_login(self.author)
        self.client.post(
            reverse('blogs:edit_post', args=[twin.pk]),
            {'title': '只改同名的那一篇', 'text': '同名但不同的文章。'})
        self.post_old.refresh_from_db()
        twin.refresh_from_db()
        self.assertEqual(self.post_old.title, '我的第一篇博客')
        self.assertEqual(twin.title, '只改同名的那一篇')

    def test_saved_post_is_persisted_and_visible_after_reload(self):
        self.client.force_login(self.author)
        self.client.post(reverse('blogs:new_post'),
                         {'title': '持久化测试', 'text': '刷新后仍在。'})
        # a fresh client session simulates a browser reload / new visitor
        self.client.logout()
        response = self.client.get(reverse('blogs:index'))
        self.assertContains(response, '持久化测试')
        post = BlogPost.objects.get(title='持久化测试')
        detail = self.client.get(reverse('blogs:post_detail', args=[post.pk]))
        self.assertContains(detail, '刷新后仍在。')

    # ---------- admin ----------

    def test_admin_lists_posts_for_superuser(self):
        self.client.force_login(self.superuser)
        response = self.client.get('/admin/blogs/blogpost/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '我的第一篇博客')
        self.assertContains(response, 'Django 入门笔记')
