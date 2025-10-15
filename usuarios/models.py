

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Usuario(AbstractUser):
    
    # Campos adicionais do script SQL
    telefone = models.CharField(max_length=15, blank=True, null=True)
    cpf = models.CharField(max_length=14, blank=True, null=True, unique=True)
    endereco = models.TextField(blank=True, null=True)
    cidade = models.CharField(max_length=50, blank=True, null=True)
    estado = models.CharField(max_length=2, blank=True, null=True)
    cep = models.CharField(max_length=9, blank=True, null=True)
    data_nascimento = models.DateField(blank=True, null=True)
    
    # Campos para permissões fictícias
    can_view_reports = models.BooleanField(default=False, verbose_name="Pode ver relatórios")
    can_manage_users = models.BooleanField(default=False, verbose_name="Pode gerenciar usuários")
    can_access_admin = models.BooleanField(default=False, verbose_name="Pode acessar admin")
    can_view_logs = models.BooleanField(default=False, verbose_name="Pode ver logs")
    
    class Meta:
        db_table = 'usuarios'
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name or self.username


class LogAcesso(models.Model):
    """
    Modelo para registrar logs de acesso dos usuários.
    """
    
    TIPOS_ACAO = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('register', 'Registro'),
        ('profile_update', 'Atualização de Perfil'),
        ('admin_access', 'Acesso Admin'),
        ('user_delete', 'Exclusão de Usuário'),
        ('permission_change', 'Mudança de Permissão'),
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='logs_acesso')
    acao = models.CharField(max_length=20, choices=TIPOS_ACAO)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(default=timezone.now)
    detalhes = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'logs_acesso'
        verbose_name = 'Log de Acesso'
        verbose_name_plural = 'Logs de Acesso'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.usuario.username} - {self.get_acao_display()} - {self.timestamp.strftime('%d/%m/%Y %H:%M')}"
