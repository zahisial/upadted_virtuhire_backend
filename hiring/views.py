from rest_framework import status, permissions
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from accounts.email import send_hire_confirmation, send_interview_request_notification
from notifications.models import Notification
from .models import HiringRequest, Shortlist, InterviewRequest, Employee
from .serializers import (
    HiringRequestSerializer, ShortlistSerializer,
    InterviewRequestSerializer, EmployeeSerializer,
)


@api_view(['POST', 'GET'])
def hiring_requests(request):
    client = request.user.client_profile
    if request.method == 'GET':
        qs = HiringRequest.objects.filter(client=client).order_by('-created_at')
        return Response(HiringRequestSerializer(qs, many=True).data)

    serializer = HiringRequestSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        hr = serializer.save()
        return Response(HiringRequestSerializer(hr).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def shortlist(request, hiring_request_id):
    try:
        hr = HiringRequest.objects.get(pk=hiring_request_id, client=request.user.client_profile)
    except HiringRequest.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ShortlistSerializer(data=request.data, context={'hiring_request': hr})
    if serializer.is_valid():
        serializer.save(hiring_request=hr)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def remove_shortlist(request, hiring_request_id, candidate_id):
    Shortlist.objects.filter(
        hiring_request_id=hiring_request_id,
        candidate_id=candidate_id,
        hiring_request__client=request.user.client_profile,
    ).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
def request_interview(request, hiring_request_id):
    try:
        hr = HiringRequest.objects.get(pk=hiring_request_id, client=request.user.client_profile)
    except HiringRequest.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = InterviewRequestSerializer(data=request.data)
    if serializer.is_valid():
        interview = serializer.save(hiring_request=hr)
        candidate = interview.candidate
        client = hr.client
        send_interview_request_notification(
            client_email=client.user.email,
            candidate_name=candidate.full_name,
            client_name=client.full_name or client.user.email,
        )
        Notification.objects.create(
            user=client.user,
            title='Interview Requested',
            message=f'Your interview request for {candidate.full_name} has been submitted.',
            type='interview_request',
        )
        return Response(InterviewRequestSerializer(interview).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def my_employees(request):
    client = request.user.client_profile
    employees = Employee.objects.filter(client=client).select_related('candidate')
    return Response(EmployeeSerializer(employees, many=True).data)


@api_view(['POST'])
def confirm_hire(request, hiring_request_id):
    try:
        hr = HiringRequest.objects.get(pk=hiring_request_id, client=request.user.client_profile)
    except HiringRequest.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

    candidate_id = request.data.get('candidate_id')
    from candidates.models import CandidateProfile
    try:
        candidate = CandidateProfile.objects.get(pk=candidate_id, status='approved')
    except CandidateProfile.DoesNotExist:
        return Response({'error': 'Candidate not found'}, status=status.HTTP_404_NOT_FOUND)

    employee = Employee.objects.create(
        client=hr.client,
        candidate=candidate,
        hiring_request=hr,
        start_date=timezone.now().date(),
        monthly_rate=candidate.monthly_rate,
    )
    hr.status = 'completed'
    hr.save()

    client = hr.client
    send_hire_confirmation(
        client_email=client.user.email,
        client_name=client.full_name or client.user.email,
        candidate_name=candidate.full_name,
        role=candidate.get_category_display(),
        monthly_rate=candidate.monthly_rate,
    )
    Notification.objects.create(
        user=client.user,
        title='Employee Activated',
        message=f'{candidate.full_name} is now active as your employee.',
        type='hire_confirmed',
    )
    return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def request_employee_replacement(request, employee_id):
    try:
        employee = Employee.objects.get(id=employee_id, client__user=request.user, status='active')
    except Employee.DoesNotExist:
        return Response({'error': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)

    employee.replacement_requested = True
    employee.replacement_effective_date = timezone.now().date() + timedelta(days=30)
    employee.save()

    Notification.objects.create(
        user=request.user,
        title='Replacement Requested',
        message=f'Replacement for {employee.candidate.full_name} effective {employee.replacement_effective_date}.',
        type='replacement',
    )
    return Response({
        'detail': 'Replacement requested',
        'effective_date': employee.replacement_effective_date,
    })


@api_view(['POST'])
def add_employee_to_request(request, hiring_request_id):
    try:
        hr = HiringRequest.objects.get(id=hiring_request_id, client__user=request.user)
    except HiringRequest.DoesNotExist:
        return Response({'error': 'Hiring request not found'}, status=status.HTTP_404_NOT_FOUND)
    hr.employee_count += 1
    hr.save()
    return Response({'detail': 'Employee added', 'employee_count': hr.employee_count})
