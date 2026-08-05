from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Ro'yxatda ko'rinadigan ustunlar
    list_display = (
        'id',
        'user',
        'service',
        'quantity',
        'total_price',
        'status',
        'provider_order_id',
        'created_at'
    )

    # O'ng tomondagi filtr paneli uchun
    list_filter = (
        'status',
        'created_at',
        'service__provider'  # Xizmat provayderiga (fragment, bulkmedya) qarab filtrlash
    )

    # Qidiruv tizimi (foydalanuvchi ma'lumotlari, link va order id bo'yicha)
    search_fields = (
        'id',
        'link',
        'provider_order_id',
        'user__username',
        'user__telegram_id',
        'service__name'
    )

    # Faqat o'qish uchun mo'ljallangan maydonlar (admin xato qilib o'zgartirib qo'ymasligi uchun)
    readonly_fields = ('created_at', 'updated_at')

    # Sukut bo'yicha eng yangi buyurtmalarni birinchi ko'rsatish
    ordering = ('-created_at',)

    # Ma'lumotlarni guruhlarga bo'lib ko'rsatish (detal sahifasida)
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('user', 'service', 'link', 'quantity', 'status')
        }),
        ('Narx va chegirmalar', {
            'fields': ('total_price', 'original_price', 'discount_percent', 'discount_amount', 'refunded_amount')
        }),
        ('Provayder ma\'lumotlari', {
            'fields': ('provider_order_id',)
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at')
        }),
    )