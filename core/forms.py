from django.contrib.auth.models import User
from .models import UserProfile , Team , Project , Task
from django import forms

class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ['name','description']
        widgets = {'name':forms.TextInput(attrs={'class':'form-control','placeholder':'Enter team name'}),
                   'description': forms.Textarea(attrs={'class':'form-control','placeholder':'Enter team description','rows':3}),
                   }

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'team']

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'project','assigned_to','status','priority','due_date',]
        widgets = {'due_date': forms.DateInput(attrs={'type': 'date'}),}
class AddExistingMemberForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter registered username'
        })
    )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()

        try:
            user = User.objects.get(
                username__iexact=username,
                is_active=True
            )
        except User.DoesNotExist:
            raise forms.ValidationError(
                "No active registered user found."
            )

        return user


class CreateTeamMemberForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput
    )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "This username is already registered."
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email