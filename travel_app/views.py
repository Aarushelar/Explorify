from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Trip, Destination, Stop, Activity, Expense, ChecklistItem, Note, Coupon
import datetime
import random
import uuid

def home_view(request):
    return render(request, 'index.html')

from django.db.models import Q

@login_required
def dashboard_view(request):
    trips = Trip.objects.filter(Q(user=request.user) | Q(collaborators=request.user)).distinct().order_by('start_date')
    return render(request, 'dashboard.html', {'trips': trips})

@login_required
def create_trip(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        budget = request.POST.get('budget', 0)
        start = request.POST.get('start_date')
        end = request.POST.get('end_date')
        cover = f"https://picsum.photos/seed/{name.replace(' ', '')}/1200/600"
        trip = Trip.objects.create(
            user=request.user, name=name, start_date=start, end_date=end, 
            budget_limit=budget, cover_photo=cover
        )
        return redirect('trip_detail', trip.id)
    return render(request, 'travel_app/create_trip.html')

@login_required
def trip_detail(request, trip_id):
    trip = get_object_or_404(Trip.objects.filter(Q(user=request.user) | Q(collaborators=request.user)).distinct(), id=trip_id)
    stops = trip.stops.all()
    checklists = trip.checklist_items.all()
    notes = trip.notes.all()
    return render(request, 'travel_app/trip_detail.html', {'trip': trip, 'stops': stops, 'checklists': checklists, 'notes': notes})

@login_required
def trip_budget(request, trip_id):
    trip = get_object_or_404(Trip.objects.filter(Q(user=request.user) | Q(collaborators=request.user)).distinct(), id=trip_id)
    expenses = trip.expenses.all()
    total_spent = sum(e.amount for e in expenses)
    return render(request, 'travel_app/trip_budget.html', {'trip': trip, 'expenses': expenses, 'total_spent': total_spent})

@login_required
def city_search(request):
    destinations = Destination.objects.all()
    query = request.GET.get('q', '')
    if query:
        destinations = destinations.filter(name__icontains=query)
    return render(request, 'travel_app/city_search.html', {'destinations': destinations, 'query': query})

@login_required
def activity_search(request):
    return render(request, 'travel_app/activity_search.html')

def shared_itinerary(request, token):
    trip = get_object_or_404(Trip, share_token=token)
    if not trip.is_public:
        return render(request, 'travel_app/private_error.html')
    return render(request, 'travel_app/shared_itinerary.html', {'trip': trip})

@login_required
def deals_view(request):
    return render(request, 'travel_app/deals.html')

@login_required
def smart_recommendation(request):
    suggestion = None
    if request.method == 'POST':
        budget = float(request.POST.get('budget', 0))
        days = int(request.POST.get('days', 1))
        style = request.POST.get('style', '')
        month = request.POST.get('month', '')
        
        if budget <= 20000 and style == 'Adventure':
            suggestion = {
                'destination': 'Rishikesh',
                'activities': 'River Rafting + Trekking',
                'packing': 'Winter Clothes, GoPro, Trekking Shoes',
                'coupon': 'ADVENTURE10',
                'estimated_cost': budget * 0.9
            }
        elif style == 'Food':
            suggestion = {
                'destination': 'Jaipur',
                'activities': 'Local Food Tour + Heritage Walks',
                'packing': 'Light Cotton Clothes, Sunglasses',
                'coupon': 'FOODIE15',
                'estimated_cost': budget * 0.8
            }
        else:
            suggestion = {
                'destination': 'Goa',
                'activities': 'Beach Hopping + Scuba Diving',
                'packing': 'Sunscreen, Swimwear',
                'coupon': 'SUMMERTRIP',
                'estimated_cost': budget * 0.95
            }
    return render(request, 'travel_app/smart_recommendation.html', {'suggestion': suggestion})

from django.http import JsonResponse

@login_required
def claim_deal(request):
    if request.method == 'POST':
        Coupon.objects.get_or_create(code="HERTZ25", discount_amount=25.00)
        return render(request, 'travel_app/deals.html', {'message': 'Deal Successfully Unlocked and added to your account!'})
    return redirect('deals')

@login_required
def api_search_destinations(request):
    query = request.GET.get('q', '')
    if query:
        dests = Destination.objects.filter(name__icontains=query)[:10]
        results = [{'title': d.name, 'subtitle': d.country, 'type': 'City'} for d in dests]
    else:
        results = []
    return JsonResponse({'results': results})

@login_required
def join_trip(request, token):
    trip = get_object_or_404(Trip, share_token=token)
    if request.user != trip.user and request.user not in trip.collaborators.all():
        trip.collaborators.add(request.user)
    return redirect('trip_detail', trip_id=trip.id)

@login_required
def add_item_to_trip(request):
    if request.method == 'POST':
        trip_id = request.POST.get('trip_id')
        item_name = request.POST.get('name')
        item_cost = request.POST.get('cost', 0)
        
        trip = get_object_or_404(Trip, id=trip_id)
        # Ensure user has access to trip
        if request.user != trip.user and request.user not in trip.collaborators.all():
            return redirect('dashboard')
            
        Expense.objects.create(trip=trip, category="Activity", amount=item_cost)
        ChecklistItem.objects.create(trip=trip, name=f"Booked: {item_name}", is_packed=True)
        
    return redirect('dashboard')

from django.contrib import messages
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def add_member_by_email(request, trip_id):
    if request.method == 'POST':
        trip = get_object_or_404(Trip, id=trip_id)
        
        # Only owner or existing collaborators can add members
        if request.user != trip.user and request.user not in trip.collaborators.all():
            messages.error(request, "You don't have permission to add members to this trip.")
            return redirect('trip_detail', trip_id=trip.id)
            
        email = request.POST.get('email')
        try:
            new_member = User.objects.get(email=email)
            if new_member == trip.user or new_member in trip.collaborators.all():
                messages.info(request, f"{new_member.first_name or email} is already in the group.")
            else:
                trip.collaborators.add(new_member)
                messages.success(request, f"{new_member.first_name or email} was successfully added to the trip!")
        except User.DoesNotExist:
            messages.error(request, f"No user found with the email '{email}'. They must register first.")
            
    return redirect('trip_detail', trip_id=trip.id)
