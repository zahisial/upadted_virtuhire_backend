import stripe
from django.conf import settings
from django.http import HttpResponse
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone

from notifications.models import Notification
from .models import Payment, Invoice
from .serializers import InvoiceSerializer, PaymentSerializer

stripe.api_key = settings.STRIPE_SECRET_KEY


@api_view(['GET'])
def invoices(request):
    if request.user.is_staff:
        qs = Invoice.objects.all()
    else:
        qs = Invoice.objects.filter(client__user=request.user)
    return Response(InvoiceSerializer(qs, many=True).data)


@api_view(['GET'])
def payments(request):
    if request.user.is_staff:
        qs = Payment.objects.all()
    else:
        qs = Payment.objects.filter(client__user=request.user)
    return Response(PaymentSerializer(qs, many=True).data)


@api_view(['POST'])
def create_payment_intent(request):
    amount = request.data.get('amount')
    payment_type = request.data.get('payment_type', 'hiring_fee')
    if not amount:
        return Response({'error': 'Amount required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        intent = stripe.PaymentIntent.create(
            amount=int(float(amount) * 100),
            currency='aed',
            metadata={'user_id': request.user.id, 'payment_type': payment_type},
            payment_method_types=['card'],
        )

        # Record payment locally
        client = request.user.client_profile
        Payment.objects.create(
            client=client,
            amount=int(amount),
            payment_type=payment_type,
            stripe_payment_intent_id=intent.id,
            status='pending',
        )

        return Response({
            'client_secret': intent.client_secret,
            'payment_intent_id': intent.id,
        })
    except stripe.error.StripeError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def save_card(request):
    payment_method_id = request.data.get('payment_method_id')
    if not payment_method_id:
        return Response({'error': 'Payment method ID required'}, status=status.HTTP_400_BAD_REQUEST)

    user = request.user
    client_profile = user.client_profile
    customer_id = client_profile.stripe_customer_id

    try:
        if not customer_id:
            customer = stripe.Customer.create(email=user.email)
            client_profile.stripe_customer_id = customer.id
            customer_id = customer.id
            client_profile.save()

        stripe.PaymentMethod.attach(payment_method_id, customer=customer_id)
        stripe.Customer.modify(customer_id, invoice_settings={'default_payment_method': payment_method_id})
        client_profile.stripe_payment_method_id = payment_method_id
        client_profile.save()
        return Response({'detail': 'Payment method saved'})
    except stripe.error.StripeError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret)
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)

    if event['type'] == 'payment_intent.succeeded':
        pi = event['data']['object']
        try:
            payment = Payment.objects.get(stripe_payment_intent_id=pi['id'])
            payment.status = 'succeeded'
            payment.save()
        except Payment.DoesNotExist:
            pass

    elif event['type'] == 'invoice.payment_succeeded':
        inv = event['data']['object']
        try:
            invoice = Invoice.objects.get(stripe_invoice_id=inv['id'])
            invoice.status = 'paid'
            invoice.paid_at = timezone.now()
            invoice.save()
        except Invoice.DoesNotExist:
            pass

    return HttpResponse(status=200)
