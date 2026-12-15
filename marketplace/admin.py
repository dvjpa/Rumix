from django.contrib import admin
from .models import Item, Announcement, Bid, TradeProposal, Order

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'owner', 'created_at')
    search_fields = ('title', 'owner__username')

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'seller', 'listing_type', 'status', 'price', 'created_at')
    list_filter = ('listing_type', 'status')
    search_fields = ('item__title', 'seller__username')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Exibe apenas metadados não confidenciais do pedido (oculta chaves/QR Code PIX e gateway_id)
    list_display = ('id', 'announcement', 'buyer', 'seller', 'status', 'created_at')
    list_filter = ('status',)
    exclude = ('pix_copy_paste', 'pix_qr_code_base64', 'gateway_id', 'amount')
    readonly_fields = ('announcement', 'buyer', 'seller', 'status', 'created_at')

admin.site.register(Bid)
admin.site.register(TradeProposal)
