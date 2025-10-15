

from django.utils.deprecation import MiddlewareMixin
from .models import LogAcesso


class LogAcessoMiddleware(MiddlewareMixin):
    """
    Middleware para registrar logs de acesso dos usuários.
    """
    
    def process_request(self, request):
        # Adiciona informações do request para uso posterior
        request._log_info = {
            'ip_address': self.get_client_ip(request),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
        }
    
    def process_response(self, request, response):
        # Registra log apenas para usuários autenticados
        if hasattr(request, 'user') and request.user.is_authenticated:
            # Determina o tipo de ação baseado na URL
            acao = self.get_acao_from_path(request.path)
            
            if acao:
                LogAcesso.objects.create(
                    usuario=request.user,
                    acao=acao,
                    ip_address=request._log_info['ip_address'],
                    user_agent=request._log_info['user_agent'],
                    detalhes=f"Acesso a {request.path}"
                )
        
        return response
    
    def get_client_ip(self, request):
        """Obtém o IP real do cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_acao_from_path(self, path):
        """Determina o tipo de ação baseado no caminho da URL"""
        if '/admin/' in path:
            return 'admin_access'
        elif '/profile/' in path:
            return 'profile_update'
        return None
