from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    """Admin site: lets the superuser add the first two posts and manage all."""

    list_display = ('title', 'owner', 'date_added')
    list_filter = ('owner', 'date_added')
    search_fields = ('title', 'text')
    readonly_fields = ('date_added',)
    fields = ('title', 'text', 'owner', 'date_added')
