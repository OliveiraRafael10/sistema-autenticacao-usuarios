

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Q
from .models import Usuario, LogAcesso
from .forms import UsuarioCreationForm, UsuarioUpdateForm, LoginForm


def home(request):
    """
    Página inicial do sistema.
    """
    context = {
        'title': 'Sistema de Autenticação de Usuários',
        'total_usuarios': Usuario.objects.count(),
        'usuarios_ativos': Usuario.objects.filter(is_active=True).count(),
    }
    return render(request, 'usuarios/home.html', context)


def login_view(request):
    """
    View para login de usuários.
    """
    if request.user.is_authenticated:
        return redirect('usuarios:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data.get('remember_me', False)
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    
                    if not remember_me:
                        request.session.set_expiry(0)
                    
                    messages.success(request, f'Bem-vindo, {user.get_full_name()}!')
                    return redirect('usuarios:dashboard')
                else:
                    messages.error(request, 'Sua conta está desativada.')
            else:
                messages.error(request, 'Nome de usuário ou senha incorretos.')
    else:
        form = LoginForm()
    
    context = {
        'title': 'Login',
        'form': form,
    }
    return render(request, 'usuarios/login.html', context)


def register_view(request):
    """
    View para cadastro de novos usuários.
    """
    if request.user.is_authenticated:
        return redirect('usuarios:dashboard')
    
    if request.method == 'POST':
        form = UsuarioCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Usuário criado com sucesso! Faça login para continuar.')
            return redirect('usuarios:login')
    else:
        form = UsuarioCreationForm()
    
    context = {
        'title': 'Cadastro',
        'form': form,
    }
    return render(request, 'usuarios/register.html', context)


@login_required
def logout_view(request):
    """
    View para logout de usuários.
    """
    user_name = request.user.get_full_name()
    logout(request)
    messages.success(request, f'Até logo, {user_name}!')
    return redirect('usuarios:home')


@login_required
def dashboard(request):
    """
    Dashboard principal do usuário logado.
    """
    user = request.user
    context = {
        'title': 'Dashboard',
        'user': user,
    }
    return render(request, 'usuarios/dashboard.html', context)


@login_required
def profile_view(request):
    """
    View para visualizar e editar o perfil do usuário logado.
    """
    user = request.user
    
    if request.method == 'POST':
        form = UsuarioUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil atualizado com sucesso!')
            return redirect('usuarios:profile')
    else:
        form = UsuarioUpdateForm(instance=user)
    
    context = {
        'title': 'Meu Perfil',
        'form': form,
        'user': user,
    }
    return render(request, 'usuarios/profile.html', context)


# ==================== VIEWS ADMINISTRATIVAS ====================

def is_superuser_required(view_func):
    """
    Decorator para verificar se o usuário é super usuário.
    """
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            messages.error(request, 'Acesso negado. Apenas super usuários podem acessar esta área.')
            return redirect('usuarios:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@is_superuser_required
def admin_dashboard(request):
    """
    Dashboard administrativo para super usuários.
    """
    # Estatísticas gerais
    total_usuarios = Usuario.objects.count()
    usuarios_ativos = Usuario.objects.filter(is_active=True).count()
    usuarios_inativos = total_usuarios - usuarios_ativos
    super_usuarios = Usuario.objects.filter(is_superuser=True).count()
    
    # Logs recentes
    logs_recentes = LogAcesso.objects.select_related('usuario').order_by('-timestamp')[:10]
    
    # Usuários com permissões especiais
    usuarios_com_permissões = Usuario.objects.filter(
        Q(can_view_reports=True) |
        Q(can_manage_users=True) |
        Q(can_access_admin=True) |
        Q(can_view_logs=True)
    ).count()
    
    context = {
        'title': 'Painel Administrativo',
        'total_usuarios': total_usuarios,
        'usuarios_ativos': usuarios_ativos,
        'usuarios_inativos': usuarios_inativos,
        'super_usuarios': super_usuarios,
        'usuarios_com_permissões': usuarios_com_permissões,
        'logs_recentes': logs_recentes,
    }
    return render(request, 'usuarios/admin/dashboard.html', context)


@login_required
@is_superuser_required
def admin_user_list(request):
    """
    Lista todos os usuários do sistema para administradores.
    """
    search = request.GET.get('search', '')
    status = request.GET.get('status', '')
    
    users = Usuario.objects.all()
    
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )
    
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'inactive':
        users = users.filter(is_active=False)
    elif status == 'superuser':
        users = users.filter(is_superuser=True)
    
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'Gerenciar Usuários',
        'page_obj': page_obj,
        'search': search,
        'status': status,
        'total_users': users.count(),
    }
    return render(request, 'usuarios/admin/user_list.html', context)


@login_required
@is_superuser_required
def admin_user_detail(request, user_id):
    """
    Visualiza detalhes de um usuário específico.
    """
    user = get_object_or_404(Usuario, id=user_id)
    logs_usuario = LogAcesso.objects.filter(usuario=user).order_by('-timestamp')[:20]
    
    context = {
        'title': f'Detalhes - {user.get_full_name()}',
        'user_detail': user,
        'logs_usuario': logs_usuario,
    }
    return render(request, 'usuarios/admin/user_detail.html', context)


@login_required
@is_superuser_required
def admin_user_permissions(request, user_id):
    """
    Gerencia permissões de um usuário específico.
    """
    user = get_object_or_404(Usuario, id=user_id)
    
    if request.method == 'POST':
        # Atualiza permissões
        user.can_view_reports = 'can_view_reports' in request.POST
        user.can_manage_users = 'can_manage_users' in request.POST
        user.can_access_admin = 'can_access_admin' in request.POST
        user.can_view_logs = 'can_view_logs' in request.POST
        user.save()
        
        # Registra log
        LogAcesso.objects.create(
            usuario=request.user,
            acao='permission_change',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            detalhes=f'Permissões alteradas para {user.username}'
        )
        
        messages.success(request, f'Permissões de {user.get_full_name()} atualizadas com sucesso!')
        return redirect('usuarios:admin_user_detail', user_id=user.id)
    
    context = {
        'title': f'Permissões - {user.get_full_name()}',
        'user_permissions': user,
    }
    return render(request, 'usuarios/admin/user_permissions.html', context)


@login_required
@is_superuser_required
@require_http_methods(["POST"])
def admin_user_delete(request, user_id):
    """
    Exclui um usuário (apenas para super usuários).
    """
    if request.user.id == user_id:
        return JsonResponse({'error': 'Você não pode excluir sua própria conta'}, status=400)
    
    try:
        user = get_object_or_404(Usuario, id=user_id)
        user_name = user.get_full_name()
        
        # Registra log antes de excluir
        LogAcesso.objects.create(
            usuario=request.user,
            acao='user_delete',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            detalhes=f'Usuário {user_name} excluído'
        )
        
        user.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Usuário {user_name} excluído com sucesso!'
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@is_superuser_required
def admin_logs(request):
    """
    Visualiza logs de acesso do sistema.
    """
    search = request.GET.get('search', '')
    acao = request.GET.get('acao', '')
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')
    
    logs = LogAcesso.objects.select_related('usuario').all()
    
    if search:
        logs = logs.filter(
            Q(usuario__username__icontains=search) |
            Q(usuario__first_name__icontains=search) |
            Q(usuario__last_name__icontains=search) |
            Q(ip_address__icontains=search)
        )
    
    if acao:
        logs = logs.filter(acao=acao)
    
    if data_inicio:
        logs = logs.filter(timestamp__date__gte=data_inicio)
    
    if data_fim:
        logs = logs.filter(timestamp__date__lte=data_fim)
    
    paginator = Paginator(logs, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'title': 'Logs de Acesso',
        'page_obj': page_obj,
        'search': search,
        'acao': acao,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'tipos_acao': LogAcesso.TIPOS_ACAO,
    }
    return render(request, 'usuarios/admin/logs.html', context)