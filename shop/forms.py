from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password
from .models import Profile


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField()
    username = forms.CharField(max_length=30, help_text='Не более 30 символов')
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput,
        validators=[validate_password]
    )

    class Meta:
        model = Profile
        fields = ['username', 'email', 'password1', 'password2']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['address']