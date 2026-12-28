from django.shortcuts import render , redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login , logout
from django.contrib.auth.models import User
from .models import UserProfile, Team , Project, Task
from .forms import TeamForm , ProjectForm , TaskForm , AddExistingMemberForm, CreateTeamMemberForm
from django.shortcuts import get_object_or_404
from django.db.models import Count, Q
from django.core.exceptions import PermissionDenied
from django.db import transaction

def get_user_role(user):
    profile = UserProfile.objects.filter(user=user).first()
    return profile.role if profile else 'TEAM_MEMBER'

def register_view(request):
    error=""
    success=""
    if request.method == "POST":
        username = request.POST.get("username","").strip()
        email = request.POST.get("email","").strip()
        password = request.POST.get("password","")
        confirm_password = request.POST.get("confirm_password","")
        if not username or not email or not password or not confirm_password:
            error="Please fill in all fields"
        elif password != confirm_password:
            error="Passwords do not match"
        elif User.objects.filter(username=username).exists():
            error = "this username is already taken"
        elif User.objects.filter(email=email).exists():
            error="this email is already registered"
        else:
            user = User.objects.create_user(username=username,email=email,password=password)
            UserProfile.objects.create(user=user)
            success="Registration successfull"
    return render(request,"register.html",{"error":error,"success":success})

def login_view(request):
    error=""
    if request.method == "POST":
        username = request.POST.get("username","").strip()
        password = request.POST.get("password", "")
        user = authenticate(request,username=username,password=password)
        if user is not None:
            login(request,user)
            return redirect("dashboard")
        else:
            error = "Invalid username or password"
    return render(request,"login.html",{"error":error})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return redirect('dashboard')


@login_required(login_url='login')
def dashboard_view(request):
    user = request.user
    profile = UserProfile.objects.filter(user=user).first()
    role = profile.role if profile else 'TEAM_MEMBER'
    if role == 'ADMIN':
        tasks = Task.objects.select_related('project', 'assigned_to').all()
        projects = Project.objects.all()
        teams = Team.objects.all()
    elif role == 'MANAGER':
        teams = Team.objects.filter(manager=user).distinct()
        projects = Project.objects.filter(team__in=teams).distinct()
        tasks = Task.objects.select_related(
            'project', 'assigned_to').filter(project__in=projects)
    else:
        tasks = Task.objects.select_related('project', 'assigned_to').filter(assigned_to=user)
        projects = Project.objects.filter(tasks__assigned_to=user).distinct()
        teams = Team.objects.filter(projects__in=projects).distinct()
    total_tasks = tasks.count()
    pending_tasks = tasks.filter(status='PENDING').count()
    in_progress_tasks = tasks.filter(status='IN_PROGRESS').count()
    completed_tasks = tasks.filter(status='COMPLETED').count()
    completion_percentage = (
        round((completed_tasks / total_tasks) * 100)
        if total_tasks > 0 else 0
    )
    recent_tasks = tasks.order_by('-created_at')[:5]
    context = {
        'role': role,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completed_tasks': completed_tasks,
        'completion_percentage': completion_percentage,
        'recent_tasks': recent_tasks,
        'total_projects': projects.count(),
        'total_teams': teams.count(),
    }
    return render(request, 'dashboard.html', context)


@login_required(login_url='login')
def teams_view(request):
    role = get_user_role(request.user)

    add_existing_form = AddExistingMemberForm()
    create_member_form = CreateTeamMemberForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        # CREATE TEAM
        if action == 'create':
            if role not in ['ADMIN', 'MANAGER']:
                raise PermissionDenied

            form = TeamForm(request.POST)

            if form.is_valid():
                team = form.save(commit=False)
                team.manager = request.user
                team.save()
                return redirect('teams')

        # EDIT TEAM
        elif action == 'edit':
            if role not in ['ADMIN', 'MANAGER']:
                raise PermissionDenied

            team_id = request.POST.get('team_id')

            if role == 'ADMIN':
                team = get_object_or_404(Team, id=team_id)
            else:
                team = get_object_or_404(
                    Team, id=team_id, manager=request.user
                )

            form = TeamForm(request.POST, instance=team)

            if form.is_valid():
                form.save()
                return redirect('teams')

        # DELETE TEAM
        elif action == 'delete':
            if role != 'ADMIN':
                raise PermissionDenied

            team = get_object_or_404(
                Team, id=request.POST.get('team_id')
            )
            team.delete()
            return redirect('teams')

        # ADD EXISTING MEMBER
        elif action == 'add_existing':
            if role not in ['ADMIN', 'MANAGER']:
                raise PermissionDenied

            team = get_manageable_team(
                request.POST.get('team_id'),
                request.user,
                role
            )

            add_existing_form = AddExistingMemberForm(request.POST)

            if add_existing_form.is_valid():
                member = add_existing_form.cleaned_data['username']
                member_role = get_user_role(member)

                if member_role != 'TEAM_MEMBER':
                    add_existing_form.add_error(
                        'username',
                        'Only Team Member accounts can be added.'
                    )
                elif team.members.filter(id=member.id).exists():
                    add_existing_form.add_error(
                        'username',
                        'This user is already a member of this team.'
                    )
                else:
                    team.members.add(member)
                    return redirect('teams')

        # CREATE NEW MEMBER
        elif action == 'create_member':
            if role not in ['ADMIN', 'MANAGER']:
                raise PermissionDenied

            team = get_manageable_team(
                request.POST.get('team_id'),
                request.user,
                role
            )

            create_member_form = CreateTeamMemberForm(request.POST)

            if create_member_form.is_valid():
                with transaction.atomic():
                    member = User.objects.create_user(
                        username=create_member_form.cleaned_data['username'],
                        email=create_member_form.cleaned_data['email'],
                        password=create_member_form.cleaned_data['password']
                    )

                    UserProfile.objects.create(
                        user=member,
                        role='TEAM_MEMBER'
                    )

                    team.members.add(member)

                return redirect('teams')

    # TEAM VISIBILITY
    if role == 'ADMIN':
        teams = Team.objects.all()

    elif role == 'MANAGER':
        teams = Team.objects.filter(manager=request.user)

    else:
        teams = Team.objects.filter(
            members=request.user
        ).distinct()

    teams = teams.prefetch_related('members').order_by('-created_at')

    # TEAM EDITING
    edit_id = request.GET.get('edit')
    editing_team = None
    form = TeamForm()

    if edit_id and role in ['ADMIN', 'MANAGER']:
        if role == 'ADMIN':
            editing_team = get_object_or_404(Team, id=edit_id)
        else:
            editing_team = get_object_or_404(
                Team, id=edit_id, manager=request.user
            )

        form = TeamForm(instance=editing_team)

    context = {
        'form': form,
        'teams': teams,
        'role': role,
        'editing_team': editing_team,
        'add_existing_form': add_existing_form,
        'create_member_form': create_member_form,
    }

    return render(request, 'teams.html', context)


def get_manageable_team(team_id, user, role):
    if role == 'ADMIN':
        return get_object_or_404(Team, id=team_id)

    if role == 'MANAGER':
        return get_object_or_404(
            Team,
            id=team_id,
            manager=user
        )

    raise PermissionDenied

@login_required(login_url='login')
def projects_view(request):
    role = get_user_role(request.user)

    if role == 'ADMIN':
        allowed_teams = Team.objects.all()
    elif role == 'MANAGER':
        allowed_teams = Team.objects.filter(manager=request.user)
    else:
        allowed_teams = Team.objects.none()

    edit_id = request.GET.get('edit')
    editing_project = None

    if edit_id and role in ['ADMIN', 'MANAGER']:
        editing_project = get_object_or_404(
            Project,
            id=edit_id,
            **({} if role == 'ADMIN' else {'team__manager': request.user})
        )

    form = ProjectForm(instance=editing_project)
    form.fields['team'].queryset = allowed_teams

    if request.method == 'POST':
        if role not in ['ADMIN', 'MANAGER']:
            raise PermissionDenied

        project_id = request.POST.get('project_id')

        if project_id:
            if role == 'ADMIN':
                editing_project = get_object_or_404(
                    Project, id=project_id
                )
            else:
                editing_project = get_object_or_404(
                    Project,
                    id=project_id,
                    team__manager=request.user
                )

        form = ProjectForm(
            request.POST,
            instance=editing_project
        )
        form.fields['team'].queryset = allowed_teams

        if form.is_valid():
            project = form.save(commit=False)

            if not editing_project:
                project.created_by = request.user

            project.save()
            return redirect('projects')

    if role == 'ADMIN':
        projects = Project.objects.all()
    elif role == 'MANAGER':
        projects = Project.objects.filter(team__manager=request.user)
    else:
        projects = Project.objects.filter(
            tasks__assigned_to=request.user
        ).distinct()

    context = {
        'form': form,
        'projects': projects.select_related(
            'team', 'created_by'
        ).order_by('-created_at'),
        'role': role,
        'editing_project': editing_project,
    }

    return render(request, 'projects.html', context)


@login_required(login_url='login')
def delete_project_view(request, project_id):
    if request.method != 'POST':
        raise PermissionDenied

    role = get_user_role(request.user)

    if role == 'ADMIN':
        project = get_object_or_404(Project, id=project_id)

    elif role == 'MANAGER':
        project = get_object_or_404(
            Project,
            id=project_id,
            team__manager=request.user
        )

    else:
        raise PermissionDenied

    project.delete()
    return redirect('projects')


@login_required(login_url='login')
def tasks_view(request):
    role = get_user_role(request.user)

    if role not in ['ADMIN', 'MANAGER']:
        if request.method == 'POST':
            raise PermissionDenied

    form = TaskForm()

    if role == 'MANAGER':
        form.fields['project'].queryset = Project.objects.filter(
            team__manager=request.user
        )
    elif role == 'TEAM_MEMBER':
        form.fields['project'].queryset = Project.objects.none()

    form.fields['assigned_to'].queryset = User.objects.filter(is_active=True)

    if request.method == 'POST':
        form = TaskForm(request.POST)

        if role == 'MANAGER':
            form.fields['project'].queryset = Project.objects.filter(
                team__manager=request.user
            )

        form.fields['assigned_to'].queryset = User.objects.filter(
            is_active=True
        )

        if form.is_valid():
            form.save()
            return redirect('tasks')

    if role == 'ADMIN':
        tasks = Task.objects.all()
        projects = Project.objects.all()

    elif role == 'MANAGER':
        tasks = Task.objects.filter(
            project__team__manager=request.user
        )
        projects = Project.objects.filter(
            team__manager=request.user
        )

    else:
        tasks = Task.objects.filter(assigned_to=request.user)
        projects = Project.objects.filter(
            tasks__assigned_to=request.user
        ).distinct()

    tasks = tasks.select_related(
        'project', 'assigned_to'
    ).order_by('-created_at')

    project_id = request.GET.get('project')
    status = request.GET.get('status')
    priority = request.GET.get('priority')

    if project_id:
        tasks = tasks.filter(project_id=project_id)

    if status:
        tasks = tasks.filter(status=status)

    if priority:
        tasks = tasks.filter(priority=priority)

    context = {
        'form': form,
        'tasks': tasks,
        'projects': projects,
        'role': role,
        'selected_project': project_id,
        'selected_status': status,
        'selected_priority': priority,
    }

    return render(request, 'tasks.html', context)


@login_required(login_url='login')
def edit_task_view(request, task_id):
    role = get_user_role(request.user)

    if role == 'ADMIN':
        task = get_object_or_404(Task, id=task_id)

    elif role == 'MANAGER':
        task = get_object_or_404(
            Task,
            id=task_id,
            project__team__manager=request.user
        )

    else:
        raise PermissionDenied

    form = TaskForm(instance=task)

    if role == 'MANAGER':
        form.fields['project'].queryset = Project.objects.filter(
            team__manager=request.user
        )

    form.fields['assigned_to'].queryset = User.objects.filter(
        is_active=True
    )

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)

        if role == 'MANAGER':
            form.fields['project'].queryset = Project.objects.filter(
                team__manager=request.user
            )

        form.fields['assigned_to'].queryset = User.objects.filter(
            is_active=True
        )

        if form.is_valid():
            form.save()
            return redirect('tasks')

    return render(request, 'edit_task.html', {
        'form': form,
        'task': task,
    })


@login_required(login_url='login')
def delete_task_view(request, task_id):
    role = get_user_role(request.user)

    if role == 'ADMIN':
        task = get_object_or_404(Task, id=task_id)

    elif role == 'MANAGER':
        task = get_object_or_404(
            Task,
            id=task_id,
            project__team__manager=request.user
        )

    else:
        raise PermissionDenied

    if request.method == 'POST':
        task.delete()
        return redirect('tasks')

    return render(request, 'delete_task.html', {
        'task': task,
    })

@login_required(login_url='login')
def update_task_progress_view(request, task_id):
    if request.method != 'POST':
        raise PermissionDenied

    role = get_user_role(request.user)

    if role != 'TEAM_MEMBER':
        raise PermissionDenied

    task = get_object_or_404(
        Task,
        id=task_id,
        assigned_to=request.user
    )

    new_status = request.POST.get('status')

    if new_status not in dict(Task.STATUS_CHOICES):
        raise PermissionDenied

    task.status = new_status
    task.save(update_fields=['status'])

    return redirect('tasks')
