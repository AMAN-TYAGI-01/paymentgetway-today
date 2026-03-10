from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect, get_object_or_404
from .forms import ItemForm
from .models import *
from django.views.decorators.csrf import csrf_exempt
import razorpay

# Landing Page + Search
def landing(request):
    search_query = request.GET.get("search", "")
    if search_query:
        items = Item.objects.filter(name__icontains=search_query)
    else:
        items = Item.objects.all()

    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('landing')
    else:
        form = ItemForm()

    return render(request, "landing.html", {"fm": form, "item": items})


# Update Item
def edit_item(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == "POST":
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("landing")
    else:
        form = ItemForm(instance=item)
    return render(request, "edit.html", {"fm": form})


# Delete Item
def delete_item(request, pk):
    item = get_object_or_404(Item, pk=pk)
    item.delete()
    return redirect("landing")


# Add to Cart
def addtocard(request, pk):
    cart = request.session.get("cart", [])
    cart.append(pk)
    request.session["cart"] = cart
    return redirect("card")


# Show Cart + Total

def card(request):
    cart = request.session.get("cart", [])
    items = []
    total = 0

    for item_id in cart:
        product = Item.objects.get(id=item_id)
        items.append(product)
        total += product.price

    return render(request, "card.html", {"data": items, "count": len(items), "total": total})


# Remove Item from Cart
def remove(request, pk):
    cart = request.session.get("cart", [])
    if pk in cart:
        cart.remove(pk)
        request.session["cart"] = cart
    return redirect("card")


# Payment
# def payment(request):
#     request.session["cart"] = []  # Empty cart after payment
#     return render(request, "payment.html")

def payment(request):
    global payment
    if request.method=="POST":
        # amount in paisa        
        amount = int(request.POST.get('amount')) * 100
        print(amount)
        print(type(amount))
        client = razorpay.Client(auth =("rzp_test_pr99iascS1WRtU" , "UTDIzPGwICnAssu3Q3lk7zUi"))
        # create order
        
        data = { "amount": amount, "currency": "INR", "receipt": "order_rcptid_11" }
        payment = client.order.create(data=data)
        print(payment)
        product = Product.objects.create( amount =amount , order_id = payment['id'])
        cart = request.session.get('cart',[])
        quantity = request.session.get('quantity',[])
        alldata = []
        i=0
        j=0
        total=0
        while i < len(cart):
            data = Item.objects.get(id=cart[i])
            total = total + (data.items)*quantity[j]
            alldata.append({
                'id':data.id,
                'iten_name':data.items,
                'item_desc':data.items,
                'item_price':data.items,
               
            })
            i+=1
            j+=1
        # print(payment)
        return render(request,'card.html',{'key':alldata,'amount':total,'payment':payment})
    



@csrf_exempt
def payment_status(request):
       if request.method=="POST": 
        response = request.POST
        # print(response) 
        # print(payment)

        razorpay_data = {
            'razorpay_order_id': response['razorpay_order_id'],
            'razorpay_payment_id': response['razorpay_payment_id'],
            'razorpay_signature': response['razorpay_signature']
        }

        # client instance
        client = razorpay.Client(auth =("rzp_test_pr99iascS1WRtU" , "UTDIzPGwICnAssu3Q3lk7zUi"))

        try:
            status = client.utility.verify_payment_signature(razorpay_data)
            product = Product.objects.get(order_id=response['razorpay_order_id'])
            product.razorpay_payment_id = response ['razorpay_payment_id']
            product.paid = True
            product.save()
            
            return render(request, 'app/success.html', {'status': True})
        except:
            return render(request, 'app/success.html', {'status': False})