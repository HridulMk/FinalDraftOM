from django.urls import path
from django.http import HttpResponse

from . import views



from myapp.views.auth import CustomAuthToken, logout_view, check_status, UserProfileView
# --- AUCTIONEER ---
from myapp.views.auctioneer import (
    reject_bid, approve_bid, finalize_auction,
    ApprovedAuctioneersListView,
    pending_items_for_approval, approve_item, reject_item, schedule_auction
)
from myapp.views.reports import end_auction  # ✅ import here
from myapp.views.reports import AuctionReportListView, AuctionReportDetailView
from myapp.views_backup import  BuyerRegistrationView, SellerRegistrationView, AuctioneerRegistrationView
from myapp.views.auctions import (featured_auctions,
    AuctionListView, AuctionDetailView,  AuctionReviewDetailView,
    auctions_by_category, auction_bids, AuctionReviewUpdateView, AuctionView,
       # ✅ import here
)

from django.http import HttpResponse


urlpatterns = [
  
    # path('featured-auctions/', views.featured_auctions.as_view(), name='featured-auctions'),
    # --------- AUTH ----------
    path('auth/register/buyer/', views.BuyerRegistrationView.as_view(), name='buyer-register'),
    path('auth/register/seller/', views.SellerRegistrationView.as_view(), name='seller-register'),
    path('auth/register/auctioneer/', views.AuctioneerRegistrationView.as_view(), name='auctioneer-register'),
    path('auth/login/', CustomAuthToken.as_view(), name='login'),
    path('auth/logout/', logout_view, name='logout'),
    path('auth/profile/', UserProfileView.as_view(), name='profile'),
    path('auth/status/', check_status, name='check-status'),
    # --------- ADMIN ----------
    path('admin/users/pending/', views.PendingUsersView.as_view(), name='pending-users'),
    path('admin/users/all/', views.AllUsersView.as_view(), name='all-users'),
    path('admin/users/<int:user_id>/approve/', views.approve_user, name='approve-user'),
    path('admin/users/<int:user_id>/reject/', views.reject_user, name='reject-user'),
    path('admin/dashboard/', views.admin_dashboard, name='admin-dashboard'),

    # --------- BUYER ----------
    path('buyer/watchlist/', views.BuyerWatchlistView.as_view(), name='buyer-watchlist'),
    path('buyer/watchlist/add/', views.AddToWatchlistView.as_view(), name='watchlist-add'),
    path('buyer/watchlist/remove/', views.remove_from_watchlist, name='watchlist-remove'),
    path('buyer/bids/place/<int:item_id>/', views.PlaceBidView.as_view(), name='place-bid'),
    # urls.py
    path('buyer/bids/history/<int:auction_id>/', views.BidHistoryView.as_view(), name='bid-history'),

    path('buyer/bids/won/', views.BuyerWonItemsView.as_view(), name='won-items'),

    # --------- SELLER ----------
    path('seller/items/', views.SellerAuctionItemListView.as_view(), name='seller-items'),
    path('seller/items/add/', views.SellerAuctionItemCreateView.as_view(), name='seller-item-add'),
    path('seller/items/<int:pk>/', views.SellerAuctionItemDetailView.as_view(), name='seller-item-detail'),

    # --------- AUCTIONEER ----------
    path('auctioneers/approved/', ApprovedAuctioneersListView.as_view(), name='approved-auctioneers'),
    path("auctioneer/items/", views.auctioneer_items, name="auctioneer-items"),
    path('auctioneer/items/pending/', views.pending_items_for_approval, name='pending-auction-items'),
    path('auctioneer/items/<int:item_id>/approve/', views.approve_item, name='approve-auction-item'),
    path('auctioneer/items/<int:item_id>/reject/', views.reject_item, name='reject-auction-item'),
    path('auctioneer/items/<int:item_id>/schedule/', views.schedule_auction, name='schedule-auction'),

    path('auctioneer/bid/<int:bid_id>/approve/', approve_bid),
    path('auctioneer/bid/<int:bid_id>/reject/', reject_bid),
    path('auctioneer/finalize/<int:item_id>/', finalize_auction),


     # --------- AUCTIONS ----------
    path('auctions/', AuctionView.as_view(), name='auction-list'),
    path('auctions/review/<int:pk>/', AuctionReviewDetailView.as_view(), name='auction-review-detail'),
    path('auctions/review/up/<int:pk>/', AuctionReviewUpdateView.as_view(), name='auction-review-update'),
    path("auctions/<int:auction_id>/end/", end_auction, name="end-auction"),
    path('auctions/<int:pk>/', AuctionDetailView.as_view(), name='auction-detail'),
    path('auctions/featured/', featured_auctions, name='featured-auctions'),
    path('auctions/category/<str:category>/', auctions_by_category, name='auctions-by-category'),
    path('auctions/<int:auction_id>/bids/', auction_bids, name='auction-bids'),

     #reports
    
    path("reports/", AuctionReportListView.as_view(), name="auction-report-list"),

    path('auction-report/<int:auction_id>/', AuctionReportDetailView.as_view(), name='auction-report-detail'),


    # --------- HEALTH ----------
    path('health/', lambda request: HttpResponse("OK"), name='health-check'),
]
