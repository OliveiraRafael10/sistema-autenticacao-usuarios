

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from .models import Usuario


class UsuarioCreationForm(UserCreationForm):
    """
    Formulário simplificado para criação de usuários.
    """
    
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    telefone = forms.CharField(max_length=15, required=False)
    cpf = forms.CharField(max_length=14, required=False)
    data_nascimento = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    endereco = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))
    cidade = forms.CharField(max_length=50, required=False)
    estado = forms.CharField(max_length=2, required=False)
    cep = forms.CharField(max_length=9, required=False)
    
    class Meta:
        model = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2',
                  'telefone', 'cpf', 'data_nascimento', 'endereco', 'cidade', 'estado', 'cep')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.telefone = self.cleaned_data.get('telefone', '')
        user.cpf = self.cleaned_data.get('cpf', '')
        user.data_nascimento = self.cleaned_data.get('data_nascimento')
        user.endereco = self.cleaned_data.get('endereco', '')
        user.cidade = self.cleaned_data.get('cidade', '')
        user.estado = self.cleaned_data.get('estado', '')
        user.cep = self.cleaned_data.get('cep', '')
        
        if commit:
            user.save()
        return user


class UsuarioUpdateForm(forms.ModelForm):
    """
    Formulário para atualização de dados do usuário.
    """
    
    class Meta:
        model = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'telefone', 
                  'cpf', 'data_nascimento', 'endereco', 'cidade', 'estado', 'cep',
                  'can_view_reports', 'can_manage_users', 'can_access_admin', 'can_view_logs')
        widgets = {
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}),
            'endereco': forms.Textarea(attrs={'rows': 3}),
        }


class LoginForm(forms.Form):
    """
    Formulário de login simplificado.
    """
    
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    remember_me = forms.BooleanField(required=False)
    
    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if user is None:
                try:
                    user_obj = Usuario.objects.get(email=username)
                    user = authenticate(username=user_obj.username, password=password)
                except Usuario.DoesNotExist:
                    pass
            
            if user is None:
                raise forms.ValidationError('Nome de usuário/email ou senha incorretos.')
            
            if not user.is_active:
                raise forms.ValidationError('Sua conta está desativada.')
        
        return cleaned_data