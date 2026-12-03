from django.urls import path

from .options import FlightCityOptionsView
from .recommendations import FlightRecommendationsView
from .views import (
    CatalogueCitiesView,
    CitiesView,
    FlightCancelView,
    FlightCatalogueView,
    FlightDetailView,
    FlightSearchView,
    FlightsView,
    RouteDetailView,
    RoutesView,
)

urlpatterns = [
    path("city-options/", FlightCityOptionsView.as_view(), name="flight-city-options"),
    path("", FlightsView.as_view(), name="flights-list-create"),
    path("search/", FlightSearchView.as_view(), name="flights-search"),
    path("catalogue/", FlightCatalogueView.as_view(), name="flights-catalogue"),
    path("catalogue/cities/", CatalogueCitiesView.as_view(), name="flights-catalogue-cities"),
    path("recommendations/", FlightRecommendationsView.as_view(), name="flights-recommendations"),
    path("<int:pk>/", FlightDetailView.as_view(), name="flights-detail"),
    path("<int:pk>/cancel/", FlightCancelView.as_view(), name="flights-cancel"),
    path("cities/", CitiesView.as_view(), name="flights-cities"),
    path("routes/", RoutesView.as_view(), name="flights-routes"),
    path("routes/<int:pk>/", RouteDetailView.as_view(), name="flights-routes-detail"),
]
