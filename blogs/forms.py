"""The two separate forms required by the assignment.

``NewPostForm`` starts empty and creates a new record.
``EditPostForm`` is bound to an existing record and updates that same row.
Neither form exposes ``owner``: the view always takes the author from the
signed-in user.
"""
from django import forms

from .models import BlogPost

TITLE_WIDGET = forms.TextInput(attrs={
    'placeholder': '给文章起个标题',
    'maxlength': 200,
    'autofocus': True,
})
TEXT_WIDGET = forms.Textarea(attrs={
    'rows': 12,
    'placeholder': '写下你想分享的内容…',
})


class NewPostForm(forms.ModelForm):
    """Empty form for publishing a brand-new post."""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {'title': '标题', 'text': '正文'}
        widgets = {'title': TITLE_WIDGET, 'text': TEXT_WIDGET}

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('标题不能为空。')
        return title


class EditPostForm(forms.ModelForm):
    """Form loaded with an existing post's title and text."""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {'title': '标题', 'text': '正文'}
        widgets = {'title': TITLE_WIDGET, 'text': TEXT_WIDGET}

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('标题不能为空。')
        return title
