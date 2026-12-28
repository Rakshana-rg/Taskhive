from django.db import models
from django.contrib.auth.models import User 

class UserProfile(models.Model):
    ROLE_CHOICES = [('ADMIN','Admin'),('MANAGER', 'Manager'),('TEAM_MEMBER',"Team Member"),]

    user = models.OneToOneField(User,on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='TEAM_MEMBER')

    def __str__(self):
        return self.user.username

class Team(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)

    manager = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="managed_teams"
    )

    members = models.ManyToManyField(
        User,
        related_name="teams",
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Project(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    team = models.ForeignKey(Team,on_delete=models.CASCADE,related_name='projects')
    created_by = models.ForeignKey(User,on_delete=models.PROTECT,related_name='created_projects')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class Task(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'),('IN_PROGRESS', 'In Progress'),('COMPLETED', 'Completed'),]
    PRIORITY_CHOICES = [('LOW', 'Low'),('MEDIUM', 'Medium'),('HIGH', 'High'),]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    assigned_to = models.ForeignKey(User, on_delete=models.PROTECT, related_name='assigned_tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title