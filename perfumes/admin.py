from django.contrib import admin
from .models import Perfume, Subscriber, Order, OrderItem
from django.utils.html import format_html, format_html_join

# Perfume
admin.site.register(Perfume)

# Subscriber
@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)

# OrderItem
admin.site.register(OrderItem)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'status_progress', 'total_amount', 'created_at','status','cancel_reason','cancelled_at')
    list_filter = ('status', 'created_at')
    search_fields = ('full_name', 'email', 'id')

    def status_progress(self, obj):
        stages = ['pending', 'processing', 'shipped', 'delivered']
        colors = {
            'pending': '#f0ad4e',
            'processing': '#5bc0de',
            'shipped': '#0275d8',
            'delivered': '#5cb85c'
        }

        html_blocks = []
        for stage in stages:
            color = colors[stage] if stage == obj.status else '#ddd'
            html_blocks.append(
                format_html(
                    '<div style="display:inline-block; width:100px; padding:3px 5px; margin-right:2px; background:{}; color:white; text-align:center; border-radius:3px;">{}</div>',
                    color,
                    stage.capitalize()
                )
            )
        return format_html("{}", format_html_join("", "{}", ((b,) for b in html_blocks)))

    status_progress.short_description = 'Order Status'

