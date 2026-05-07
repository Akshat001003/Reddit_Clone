from django import forms
from .models import Subreddit

class SubredditForm(forms.ModelForm):
    # Defining custom radio buttons for the Public/Private choices
    community_type = forms.ChoiceField(
        choices=[
            ('public', 'Public - Anyone can view, post, and comment to this community'),
            ('private', 'Private - Only approved users can view and contribute'),
        ],
        widget=forms.RadioSelect(attrs={'style': 'margin-right: 10px; accent-color: var(--text-main);'}),
        initial='public'
    )

    class Meta:
        model = Subreddit
        fields = ['name', 'display_name', 'description', 'community_type', 'category']
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'e.g., gaming (no spaces)'}),
            'display_name': forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'e.g., Video Games & News'}),
            'description': forms.Textarea(attrs={'class': 'modal-input', 'rows': 4, 'placeholder': 'Tell us about your community...'}),
            'category': forms.Select(attrs={'class': 'modal-input'}),
        }




class SubredditEditForm(forms.ModelForm):
    class Meta:
        model = Subreddit
        fields = ['description', 'icon', 'banner']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'style': 'width: 100%; background: var(--bg-main); border: 1px solid var(--border-color); color: var(--text-main); padding: 10px; border-radius: 8px;'}),
            'icon': forms.FileInput(attrs={'style': 'color: var(--text-main);'}),
            'banner': forms.FileInput(attrs={'style': 'color: var(--text-main);'})
        }