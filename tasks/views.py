from django.shortcuts import render, redirect
from django.http import HttpResponse
import datetime
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate,login ,logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import TaskForm, RegisterForm
from .models import Task

# Create your views here.
def register_view(request):
    if request.user.is_authenticated:
        messages.warning(request,'❗Already signed in❗')
        return redirect('home')
    form = RegisterForm()
    errors = None
    if request.method =='POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_date.get('password1')
            
            
            user = authenticate(request,username=username,password=password)
            
            if user is not None:
                login(request,user)
                messages.success(request,'✅Account created and login successful !!✅')
                return redirect('home')
            
            else:
                messages.error(request,'‼️Account creation unsuccessful !!‼️')
                return redirect('login')
        else: 
            errors =form.errors.as_data()
            return redirect('register')
        
    context = {
        'form':form,
        'error':errors
    }    
    return render(request,'register.html',context)


@login_required(login_url='login')
def home(request):
    date = datetime.datetime.now()
    hour = int(date.strftime('%H'))
    
    msg = 'Good '
    
    if hour < 12:
        msg += 'Morning'
    elif hour < 16:
        msg += 'Afternoon'
    elif hour < 18:
        msg += 'Evening'
    else:
        msg += 'Night'

    greeting = f'{msg} martins'
    
    tasks = Task.objects.all().order_by('-created_at')
    
    context ={
        'greeting': greeting,
        'tasks': tasks
        
    }
    return render(request, 'home.html', context)

def login_views(request):
    if request.user.is_authenticated:
        messages.success(request,'✅Login successfully✅')
        return redirect('home')
    if request.method =='POST':
        username =request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request,username=username,password=password)
        
        if user is not None:
            login(request,user)
            messages.error(request,' ‼️Login not succesful ‼️')
            return redirect('home')
        else :
            return redirect('login')
        
        
    return render(request, 'login.html')

def add_task(request):
    forms = TaskForm()
    if request.method == "POST":
        forms = TaskForm(request.POST)
        if forms.is_valid():
            forms.save()
            messages.success(request,'✅succesfully added to task ✅!!')
            return redirect('home')
        else:
            messages.error(request,'‼️Error no task added‼️!!')
            return redirect('add_task')
    context = {
        'forms': forms
    }
    return render(request, 'add_task.html', context)

def filter_tasks(request,foo):
    if foo == 'True':
        tasks = Task.objects.filter(done=True).order_by('-created_at')
    elif foo == 'False':
        tasks = Task.objects.filter(done=False).order_by('-created_at')
    else:
        tasks = Task.objects.all().order_by('-created_at')
    
    context = {
        'tasks': tasks
    }
    return render(request, 'home.html', context)

@login_required(login_url='login')
def update_task(request, pk):
    task = get_object_or_404(Task,id=pk)
    form = TaskForm(instance=task)
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            instance = form.save()
            return redirect('home')
        else:
            return redirect('task', pk=pk)
    context = {
        'task': task,
        'form': form
    }
    return render(request, 'update_task.html', context)


@login_required(login_url='login')
def delete_task(request, pk):
    task = get_object_or_404(Task, id=pk)
    task.delete()
    return redirect('home')

def logout_views(request):
    user = request.user
    logout(request)
    return redirect('login')