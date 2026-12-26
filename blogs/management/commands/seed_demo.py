"""Create demo accounts and the first two posts.

Usage:  python manage.py seed_demo

Idempotent: running it again does not duplicate users or posts.
"""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from blogs.models import BlogPost

User = get_user_model()

DEMO_USERS = [
    # username, password, first_name, is_superuser
    ('admin', 'admin123456', '管理员', True),
    ('zhouhouyu', 'blog123456', '周厚宇', False),
    ('kai', 'kai123456', 'Kai', False),
]

DEMO_POSTS = [
    (
        '我的第一篇博客：为什么开始写作',
        '你好，欢迎来到我的博客！\n\n'
        '我是周厚宇，深圳大学人工智能学院的一名学生。开通这个博客，是想把学习 '
        'Python 和 Web 开发的过程记录下来：做过哪些练习、踩过哪些坑、最后是怎么解决的。\n\n'
        '写下来比只留在脑子里更有效。如果这些记录恰好也能帮到路过的你，那就更好了。',
    ),
    (
        'Django 入门笔记：从模型到视图',
        '最近开始学习 Django。它把 Web 开发拆成了几个清晰的部分：模型（Model）负责数据，'
        '视图（View）负责逻辑，模板（Template）负责页面。\n\n'
        '一个博客最核心的数据就是文章：有标题、有正文、有发布时间，还要记住作者是谁。'
        '在 Django 里，这些都可以用一个模型类描述，再由迁移命令同步到数据库。\n\n'
        '接下来我会继续练习表单、登录和权限控制，把学到的东西都记在这里。',
    ),
]


class Command(BaseCommand):
    help = '创建演示账号（admin / zhouhouyu / kai）和两篇初始文章。'

    def handle(self, *args, **options):
        users = {}
        for username, password, first_name, is_superuser in DEMO_USERS:
            user = User.objects.filter(username=username).first()
            if user is None:
                if is_superuser:
                    user = User.objects.create_superuser(
                        username, f'{username}@example.com', password)
                else:
                    user = User.objects.create_user(username, password=password)
                user.first_name = first_name
                user.save()
                self.stdout.write(f'创建用户 {username}（密码：{password}）')
            else:
                self.stdout.write(f'用户 {username} 已存在，跳过')
            users[username] = user

        author = users['zhouhouyu']
        now = timezone.now()
        for index, (title, text) in enumerate(DEMO_POSTS):
            post, created = BlogPost.objects.get_or_create(
                title=title, defaults={'text': text, 'owner': author})
            if created:
                # Give the two starter posts different dates so the ordering
                # on the homepage is visible (second post is the newer one).
                BlogPost.objects.filter(pk=post.pk).update(
                    date_added=now - timedelta(days=2 - index))
                self.stdout.write(f'创建文章《{title}》')
            else:
                self.stdout.write(f'文章《{title}》已存在，跳过')

        self.stdout.write(self.style.SUCCESS('演示数据准备完成。'))
