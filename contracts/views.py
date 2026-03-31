from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone

from .models import Contract
from .serializers import ContractSerializer


@api_view(['GET'])
def my_contracts(request):
    contracts = Contract.objects.filter(client__user=request.user)
    return Response(ContractSerializer(contracts, many=True).data)


@api_view(['POST'])
def sign_contract(request):
    client = request.user.client_profile
    language = request.data.get('language', 'en')
    signature = request.data.get('signature', '')

    if not signature:
        return Response({'error': 'Signature is required'}, status=status.HTTP_400_BAD_REQUEST)

    contract = Contract.objects.create(
        client=client,
        language=language,
        status='signed',
        signature_data=signature,
        signed_at=timezone.now(),
        ip_address=request.META.get('REMOTE_ADDR'),
    )

    client.contract_signed = True
    client.contract_signed_at = timezone.now()
    client.signature_image = signature
    client.save()

    return Response(ContractSerializer(contract).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def contract_detail(request, pk):
    try:
        contract = Contract.objects.get(pk=pk, client__user=request.user)
    except Contract.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(ContractSerializer(contract).data)
