import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "traveloop_core.settings")
django.setup()

from travel_app.models import Destination

destinations = [
    {"name": "India", "country": "South Asia", "cost": "Low", "pop": 95, "desc": "Rich culture, diverse landscapes."},
    {"name": "Italy", "country": "Europe", "cost": "High", "pop": 98, "desc": "Historic cities, amazing cuisine."},
    {"name": "Japan", "country": "East Asia", "cost": "High", "pop": 97, "desc": "Technology, tradition, beautiful springs."},
    {"name": "Indonesia", "country": "Southeast Asia", "cost": "Low", "pop": 90, "desc": "Tropical beaches, volcanoes."},
    {"name": "Iceland", "country": "Europe", "cost": "High", "pop": 85, "desc": "Northern lights, glaciers."},
    {"name": "France", "country": "Europe", "cost": "High", "pop": 99, "desc": "Art, fashion, romance."},
    {"name": "Thailand", "country": "Southeast Asia", "cost": "Low", "pop": 92, "desc": "Temples, beaches, street food."},
    {"name": "Mexico", "country": "North America", "cost": "Medium", "pop": 88, "desc": "Ancient ruins, vibrant culture."}
]

for d in destinations:
    Destination.objects.get_or_create(
        name=d['name'], 
        defaults={'country': d['country'], 'cost_index': d['cost'], 'popularity_score': d['pop']}
    )

print(f"Total Destinations: {Destination.objects.count()}")
