from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.conf import settings

class User(AbstractUser):
    USER_TYPE_CHOICES = [
        ('admin', 'Admin'),
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('auctioneer', 'Auctioneer'),
    ]
    
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    BUSINESS_TYPE_CHOICES = [
        ('retail', 'Retail'),
        ('wholesale', 'Wholesale'),
        ('manufacturing', 'Manufacturing'),
        ('services', 'Services'),
        ('other', 'Other'),
    ]
    
    ITEM_CATEGORY_CHOICES = [
        ('art', 'Art & Paintings'),
    ('antiques', 'Antiques & Collectibles'),
    ('jewelry', 'Jewelry & Watches'),
    ('furniture', 'Furniture & Home Décor'),
    ('electronics', 'Electronics & Gadgets'),
    ('vehicles', 'Vehicles (Cars, Bikes, etc.)'),
    ('real_estate', 'Real Estate'),
    ('fashion', 'Fashion & Accessories'),
    ('books', 'Books & Manuscripts'),
    ('sports', 'Sports & Memorabilia'),
    ('coins', 'Coins & Stamps'),
    ('industrial', 'Industrial & Machinery'),
    ('other', 'Other'),
    ]
    
    # Basic info
   
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    profile_pic = models.ImageField(upload_to='profile_pic/', blank=True, null=True) 
    phone_number = models.CharField(max_length=15, blank=True, default = "0000000000")
    bank_account_number = models.CharField(max_length=30, blank=True)
    residence_address = models.CharField(max_length=255, blank=True)  
    street_address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state_province = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    business_category = models.CharField(max_length=250,choices=ITEM_CATEGORY_CHOICES, blank=True)

    
    # Approval system
    approval_status = models.CharField(
        max_length=20, 
        choices=APPROVAL_STATUS_CHOICES, 
        default='pending'
    )
    approved_by = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='approved_users'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    
    # Buyer specific fields
    date_of_birth = models.DateField(null=True, blank=True)
    # budget_range = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    preferred_categories = models.CharField(max_length=255, blank=True)  
    
    
    
    # Seller specific fields
    company_name = models.CharField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    
    business_type = models.CharField(max_length=50,choices=BUSINESS_TYPE_CHOICES, blank=True)  # e.g., 'Retail', 'Wholesale'
    
    # Auctioneer specific fields

    business_name = models.CharField(max_length=255, blank=True)  # Full Name/Business Name
    business_address = models.CharField(max_length=255, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    license_issue_date = models.DateField(null=True, blank=True)
    license_document = models.FileField(upload_to='license_docs/', null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    def _str_(self):
        return f"{self.username} ({self.get_user_type_display()}) - {self.get_approval_status_display()}"
    
    def approve(self, admin_user):
        """Approve the user"""
        self.approval_status = 'approved'
        self.approved_by = admin_user
        self.approved_at = timezone.now()
        self.is_active = True
        self.save()
    
    def reject(self, admin_user, reason=""):
        """Reject the user"""
        self.approval_status = 'rejected'
        self.approved_by = admin_user
        self.rejection_reason = reason
        self.is_active = False
        self.save()

    def save(self, *args, **kwargs):
    # If this is a superuser, force them to be admin and approved
        if self.is_superuser:
            self.user_type = 'admin'
            self.approval_status = 'approved'
        super().save(*args, **kwargs)









class AuctionItem(models.Model):
    
    
    ITEM_CATEGORY_CHOICES = [
    ('art', 'Art & Paintings'),
    ('antiques', 'Antiques & Collectibles'),
    ('jewelry', 'Jewelry & Watches'),
    ('furniture', 'Furniture & Home Décor'),
    ('electronics', 'Electronics & Gadgets'),
    ('vehicles', 'Vehicles (Cars, Bikes, etc.)'),
    ('real_estate', 'Real Estate'),
    ('fashion', 'Fashion & Accessories'),
    ('books', 'Books & Manuscripts'),
    ('sports', 'Sports & Memorabilia'),
    ('coins', 'Coins & Stamps'),
    ('industrial', 'Industrial & Machinery'),
    ('other', 'Other'),
    ]
    
    seller = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'seller'})
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=250,choices=ITEM_CATEGORY_CHOICES, blank=True)
    start_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    @property
    def auction_status(self):
        now = timezone.now()

        # If either start or end is missing, treat as "unknown"
        if not self.auction_start or not self.auction_end:
            return "unknown"

        if now < self.auction_start:
            return "upcoming"
        elif self.auction_start <= now < self.auction_end:
            return "live"
        else:
            self.finalize_auction() 
            return "ended"
        
    @property
    def winner_name(self):
        return self.auction_winner.get_full_name() if self.auction_winner else '—'    

    @property
    def is_running(self):
        now = timezone.now()
        return self.is_active and self.auction_start <= now <= self.auction_end
    featured = models.BooleanField(default=False)
    image = models.ImageField(upload_to='auction_images/', blank=True, null=True) 
    approval_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )
    assigned_auctioneer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type': 'auctioneer', 'approval_status': 'approved'},
        related_name='assigned_items'
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_items'
    )
    
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    auction_start = models.DateTimeField(null=True, blank=True)
    auction_end = models.DateTimeField(null=True, blank=True)
    
    

    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    auction_winner = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='won_items'
)
    is_auction_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.title  
    
    
    
    def approve(self, admin_user):
        """Approve the user"""
        self.approval_status = 'approved'
        self.approved_by = admin_user
        self.approved_at = timezone.now()
        self.is_active = True
        self.save()
    
    def reject(self, admin_user, reason=""):
        """Reject the user"""
        self.approval_status = 'rejected'
        self.approved_by = admin_user
        self.rejection_reason = reason
        self.is_active = False
        self.save()
        
        
    def finalize_auction(self):
        """Set final price and winner after auction ends."""
        now = timezone.now()

        # Check directly instead of using self.auction_status
        if not self.auction_end or now < self.auction_end or self.is_auction_completed:
            return  # Already finalized or not yet ended

        # Get the highest bid
        highest_bid = self.bids.order_by('-amount').first()

        if highest_bid:
            self.final_price = highest_bid.amount 
            self.auction_winner = highest_bid.bidder# ✅ set final_price
            highest_bid.is_winner = True           # ✅ mark winner
            highest_bid.save()

        self.is_auction_completed = True
        self.save() 

    # def save(self, *args, **kwargs):
    # # If this is a superuser, force them to be admin and approved
    #     if self.is_superuser:
    #         self.user_type = 'admin'
    #         self.approval_status = 'approved'
    #     super().save(*args, **kwargs)







        
# Example of a separate ItemImage model
# class AuctionItemImage(models.Model):
#     item = models.ForeignKey(AuctionItem, on_delete=models.CASCADE, related_name='images')
#     image = models.ImageField(upload_to='auction_item_images/')

#     def __str__(self):
#         return f"Image for {self.item.title}"



class Bid(models.Model):
    auction = models.ForeignKey(AuctionItem, related_name='bids', on_delete=models.CASCADE)
    bidder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_winner = models.BooleanField(default=False)
    bidder_username = models.CharField(max_length=150, blank=True)


    class Meta:
        ordering = ['-amount']  # highest bid first





class AuctionReport(models.Model):
    
    auction_item = models.OneToOneField(
        AuctionItem,
        on_delete=models.CASCADE,
        related_name='report'
    )
    

    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'seller'},
        related_name='+',
        null=True
    )

    auctioneer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type': 'auctioneer'},
        related_name='+'
    )

    winner = models.ForeignKey(
    User,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    limit_choices_to={'user_type': 'buyer'},
    related_name='won_reports'
    )


    total_bids = models.PositiveIntegerField(default=0)
    total_participants = models.PositiveIntegerField(default=0)

    highest_bid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    generated_at = models.DateTimeField(default=timezone.now)
    duration = models.DurationField(null=True, blank=True)
    start_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def _str_(self):
        return f"Report for {self.auction_item.title}"

    def generate_from_auction(self):
    # Auto-finalize auction if not already completed
        if not self.auction_item.is_auction_completed:
               self.auction_item.finalize_auction()

        self.seller = self.auction_item.seller
        self.auctioneer = self.auction_item.assigned_auctioneer
        self.winner = self.auction_item.auction_winner
        self.final_price = self.auction_item.final_price
        bids = self.auction_item.bids.all()
        self.total_participants = bids.values_list('bidder', flat=True).distinct().count()
        self.start_price = self.auction_item.start_price
       
        if self.auction_item.auction_start and self.auction_item.auction_end:
           self.duration = self.auction_item.auction_end - self.auction_item.auction_start

       
        self.total_bids = bids.count()
        highest_bid_obj = bids.order_by('-amount').first()
        self.highest_bid = highest_bid_obj.amount if highest_bid_obj else None

        self.generated_at = timezone.now()
        
        self.save()

class Watchlist(models.Model):
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'buyer'})
    item = models.ForeignKey(AuctionItem, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('buyer', 'item')


class Buyer(User):
    class Meta:
        proxy = True
        verbose_name = "Buyer"
        verbose_name_plural = "Buyers"

class Seller(User):
    class Meta:
        proxy = True
        verbose_name = "Seller"
        verbose_name_plural = "Sellers"

class Auctioneer(User):
    class Meta:
        proxy = True
        verbose_name = "Auctioneer"
        verbose_name_plural = "Auctioneers"



class SellerAuctionItem(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'user_type': 'seller'})
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=255, blank=True)
    start_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    image = models.ImageField(upload_to='auction_images/', blank=True, null=True) 
    approval_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )
    assigned_auctioneer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type': 'auctioneer', 'approval_status': 'approved'},
        related_name='seller_assigned_items'
    )
    

  

    def __str__(self):
        return self.title
                
       