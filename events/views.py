from django.shortcuts import render, redirect, get_object_or_404
from .models import Event, Comment, Profile
from .forms import EventForm, CommentForm, SignUpForm, ProfileForm, ContactForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from functools import wraps


# Custom decorator to ensure only admins/superusers can access admin views
def admin_only(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_staff and request.user.is_superuser):
            return render(request, 'events/access_denied.html', status=403)
        return view_func(request, *args, **kwargs)
    return wrapper


#index
def index(request):
    return render(request, 'events/index.html')
#about
def about(request):
    return render(request, 'events/about.html')    



@login_required
def home(request):
    query = request.GET.get('q')
    if query:
        events = Event.objects.filter(title__icontains=query).order_by('-date')
    else:
        events = Event.objects.all().order_by('-date')

    return render(request, 'events/home.html', {'events': events})


@login_required
def add_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            return redirect('home')
    else:
        form = EventForm()

    return render(request, 'events/add_event.html', {'form': form})


@login_required
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if request.user == event.created_by:
        event.delete()
    return redirect('home')


@login_required
def add_comment(request, event_id):
    if request.method == "POST":
        event = get_object_or_404(Event, id=event_id)
        body = request.POST.get('body')
        comment = Comment.objects.create(
            event=event,
            user=request.user,
            body=body
        )
        return JsonResponse({
            'username': comment.user.username,
            'body': comment.body
        })


@login_required
def like_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if request.user in event.likes.all():
        event.likes.remove(request.user)
        liked = False
    else:
        event.likes.add(request.user)
        liked = True
    return JsonResponse({
        'liked': liked,
        'total_likes': event.total_likes()
    })


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'events/signup.html', {'form': form})


@login_required
def profile(request):
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'events/profile.html', {
        'form': form,
        'profile': profile
    })

def contact(request):
    success = False  # ✅ indented 4 spaces inside the function
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # send email (optional)
            send_mail(
                form.cleaned_data['subject'],
                f"Message from {form.cleaned_data['name']} ({form.cleaned_data['email']}):\n\n{form.cleaned_data['message']}",
                settings.DEFAULT_FROM_EMAIL,
                [settings.DEFAULT_FROM_EMAIL],
            )
            success = True
            form = ContactForm()  # reset form
    else:
        form = ContactForm()

    return render(request, 'events/contact.html', {'form': form, 'success': success})


 #admin approval view (optional, can also be done via admin interface)   
from django.shortcuts import render, redirect, get_object_or_404
from .models import Event, Comment, Profile
from .forms import EventForm, CommentForm, SignUpForm, ProfileForm, ContactForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import JsonResponse, HttpResponseForbidden
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from functools import wraps

# Home: only show approved events
@login_required
def home(request):
    query = request.GET.get('q')
    if query:
        events = Event.objects.filter(title__icontains=query, approved=True).order_by('-date')
    else:
        events = Event.objects.filter(approved=True).order_by('-date')
    return render(request, 'events/home.html', {'events': events})


@login_required
def add_event(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            # event.approved defaults to False
            event.save()
            return redirect('home')
    else:
        form = EventForm()
    return render(request, 'events/add_event.html', {'form': form})


# Admin Dashboard: View all unapproved events
@admin_only
def admin_dashboard(request):
    unapproved_events = Event.objects.filter(approved=False).order_by('-date')
    approved_events = Event.objects.filter(approved=True).order_by('-date')
    
    context = {
        'unapproved_events': unapproved_events,
        'approved_events': approved_events,
        'pending_count': unapproved_events.count(),
        'approved_count': approved_events.count(),
    }
    return render(request, 'events/admin_dashboard.html', context)


# Admin Approve Event
@admin_only
def approve_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.approved = True
    event.save()
    return redirect('admin_dashboard')


# Admin Reject Event
@admin_only
def reject_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.delete()
    return redirect('admin_dashboard')   