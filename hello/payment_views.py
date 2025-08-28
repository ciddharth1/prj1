from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import stripe
import json

# Set Stripe API key
stripe.api_key = settings.STRIPE_SECRET_KEY

def donate_money(request):
    """Money donation page with Stripe integration"""
    context = {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    return render(request, 'hello/donate_money.html', context)

@csrf_exempt
def create_payment_intent(request):
    """Create Stripe payment intent for donation"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            amount = int(float(data.get('amount', 0)) * 100)  # Convert to cents
            currency = data.get('currency', 'usd')
            donor_name = data.get('donor_name', 'Anonymous')
            donor_email = data.get('donor_email', '')
            
            if amount < 50:  # Minimum $0.50
                return JsonResponse({'error': 'Minimum donation amount is $0.50'}, status=400)
            
            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                metadata={
                    'donor_name': donor_name,
                    'donor_email': donor_email,
                    'donation_type': 'money',
                }
            )
            
            return JsonResponse({
                'client_secret': intent.client_secret,
                'amount': amount,
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)

@csrf_exempt
def payment_success(request):
    """Handle successful payment"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            payment_intent_id = data.get('payment_intent_id')
            
            # Verify payment with Stripe
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            if intent.status == 'succeeded':
                # Save donation record (you can create a MoneyDonation model)
                amount = intent.amount / 100  # Convert back to dollars
                donor_name = intent.metadata.get('donor_name', 'Anonymous')
                donor_email = intent.metadata.get('donor_email', '')
                
                # Save donation to database
                from .models import MoneyDonation
                MoneyDonation.objects.create(
                    donor=request.user if request.user.is_authenticated else None,
                    amount=amount,
                    donor_name=donor_name,
                    donor_email=donor_email,
                    stripe_payment_intent_id=payment_intent_id
                )
                
                return JsonResponse({
                    'success': True,
                    'message': f'Thank you {donor_name}! Your donation of ${amount:.2f} has been processed successfully.',
                    'amount': amount,
                    'donor_name': donor_name
                })
            else:
                return JsonResponse({'error': 'Payment not completed'}, status=400)
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)

def donation_success(request):
    """Success page after donation"""
    return render(request, 'hello/donation_success.html')
