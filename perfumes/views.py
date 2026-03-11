from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from .models import Perfume, CartItem, Subscriber, Order, OrderItem
import json
from django.shortcuts import redirect, get_object_or_404
from .models import Order
from django.utils import timezone


# ---------------- HOME ----------------
def home(request):
    return render(request, "perfumes/home.html")


# ---------------- SHOP ----------------
def shop(request):
    perfumes = Perfume.objects.all()

    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for pid, qty in cart.items():
        perfume = get_object_or_404(Perfume, id=pid)
        item_total = perfume.price * qty
        total += item_total

        cart_items.append({
            'id': perfume.id,
            'name': perfume.name,
            'qty': qty,
            'price': perfume.price,
            'total_price': item_total
        })

    return render(request, "perfumes/shop.html", {
        'perfumes': perfumes,
        'cart_items': cart_items,
        'cart_total': total
    })


# ---------------- ADD TO CART ----------------
def add_to_cart(request, perfume_id):
    cart = request.session.get('cart', {})
    cart[str(perfume_id)] = cart.get(str(perfume_id), 0) + 1
    request.session['cart'] = cart
    return redirect('cart')


def about_us(request):
    return render(request, "perfumes/about_us.html")


def perfume_detail(request, perfume_id):
    perfume = get_object_or_404(Perfume, id=perfume_id)
    return render(request, "perfumes/perfume_detail.html", {"perfume": perfume})

# ---------------- CART ----------------
def cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for pid, qty in cart.items():
        perfume = get_object_or_404(Perfume, id=pid)
        item_total = perfume.price * qty
        total += item_total

        cart_items.append({
            'perfume': perfume,
            'quantity': qty,
            'total_price': item_total
        })
    cart_items = list(reversed(cart_items))
    return render(request, "cart.html", {
        "items": cart_items,
        "total": total
    })


# ---------------- QUANTITY UPDATE ----------------
def increase_quantity(request, perfume_id):
    cart = request.session.get('cart', {})
    cart[str(perfume_id)] = cart.get(str(perfume_id), 0) + 1
    request.session['cart'] = cart
    return redirect('cart')


def decrease_quantity(request, perfume_id):
    cart = request.session.get('cart', {})
    if str(perfume_id) in cart:
        cart[str(perfume_id)] -= 1
        if cart[str(perfume_id)] <= 0:
            del cart[str(perfume_id)]
    request.session['cart'] = cart
    return redirect('cart')


def remove_from_cart(request, perfume_id):
    cart = request.session.get('cart', {})
    if str(perfume_id) in cart:
        del cart[str(perfume_id)]
    request.session['cart'] = cart
    return redirect('cart')


# ================== CHECKOUT ==================

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    perfumes = []
    total = 0

    for pid, qty in cart.items():
        perfume = get_object_or_404(Perfume, id=pid)
        item_total = perfume.price * qty
        total += item_total

        perfumes.append({
            'perfume': perfume,
            'quantity': qty,
            'total_price': item_total
        })

    if request.method == "POST":
        # Save shipping details in session
        request.session['shipping'] = {
            'full_name': request.POST.get('full_name'),
            'email': request.POST.get('email'),
            'phone': request.POST.get('phone'),
            'address': request.POST.get('address'),
            'city': request.POST.get('city'),
            'pincode': request.POST.get('pincode'),
        }

        return redirect('payment')  # Go to payment page

    return render(request, "checkout.html", {
        "items": perfumes,
        "total": total
    })


# ================== PAYMENT PAGE ==================



def payment(request):
    cart = request.session.get('cart', {})
    shipping = request.session.get('shipping')

    if not cart or not shipping:
        return redirect('cart')

    perfumes = []
    total = 0

    for pid, qty in cart.items():
        perfume = get_object_or_404(Perfume, id=pid)
        item_total = perfume.price * qty
        total += item_total

        perfumes.append({
            'perfume': perfume,
            'quantity': qty,
            'total_price': item_total
        })

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")

        # Create Order
        order = Order.objects.create(
            user=None,
            full_name=shipping['full_name'],
            email=shipping['email'],
            phone=shipping['phone'],
            address=shipping['address'],
            city=shipping['city'],
            pincode=shipping['pincode'],
            total_amount=total,
            payment_method=payment_method
        )

        # Create Order Items
        for item in perfumes:
            OrderItem.objects.create(
                order=order,
                perfume=item['perfume'],
                perfume_name=item['perfume'].name,
                perfume_image=item['perfume'].image,
                price=item['perfume'].price,
                quantity=item['quantity']
            )

        # Clear session
        request.session['cart'] = {}
        request.session['shipping'] = {}

        return redirect('order_success')

    return render(request, "perfumes/payment.html", {
        "items": perfumes,
        "total": total
    })

# ================== SUCCESS ==================
def order_success(request):
    return render(request, "order_success.html")


# ================== SUBSCRIBE ==================
def subscribe(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            email = data.get("email")

            if not email:
                return JsonResponse({
                    "status": "error",
                    "message": "Email is required."
                })

            if Subscriber.objects.filter(email=email).exists():
                return JsonResponse({
                    "status": "error",
                    "message": "You are already subscribed!"
                })

            Subscriber.objects.create(email=email)

            return JsonResponse({
                "status": "success",
                "message": "Subscribed successfully!"
            })

        except Exception:
            return JsonResponse({
                "status": "error",
                "message": "Something went wrong."
            })

    return JsonResponse({
        "status": "error",
        "message": "Invalid request method."
    })




    



def my_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, "perfumes/my_orders.html", {"orders": orders})






def cancel_order(request):
    if request.method == "POST":
        order_id = request.POST.get("order_id")
        reason = request.POST.get("reason")
        other_reason = request.POST.get("other_reason")

        if reason == "Other":
            reason = other_reason

        order = Order.objects.get(id=order_id)

        order.status = "cancelled"
        order.cancel_reason = reason
        order.cancelled_at = timezone.now()   # current date and time
        order.save()

    return redirect("my_orders")



