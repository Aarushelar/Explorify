from django.urls import path
from .views import create_trip, trip_detail, smart_recommendation, trip_budget, city_search, activity_search, shared_itinerary, deals_view, claim_deal, api_search_destinations, join_trip, add_item_to_trip, add_member_by_email

urlpatterns = [
    path('create/', create_trip, name='create_trip'),
    path('trip/<int:trip_id>/', trip_detail, name='trip_detail'),
    path('trip/<int:trip_id>/budget/', trip_budget, name='trip_budget'),
    path('recommendation/', smart_recommendation, name='smart_recommendation'),
    path('cities/', city_search, name='city_search'),
    path('activities/', activity_search, name='activity_search'),
    path('shared/<uuid:token>/', shared_itinerary, name='shared_itinerary'),
    path('deals/', deals_view, name='deals'),
    path('deals/claim/', claim_deal, name='claim_deal'),
    path('api/search_destinations/', api_search_destinations, name='api_search_destinations'),
    path('trip/join/<uuid:token>/', join_trip, name='join_trip'),
    path('trip/add_item/', add_item_to_trip, name='add_item_to_trip'),
    path('trip/<int:trip_id>/add_member/', add_member_by_email, name='add_member_by_email'),
]
