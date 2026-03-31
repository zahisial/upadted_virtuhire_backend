from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404

from .models import CandidateProfile
from .serializers import (
    CandidateApplicationSerializer,
    CandidatePublicSerializer,
    CandidateAdminSerializer,
)
from notifications.models import Notification


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
@parser_classes([MultiPartParser, FormParser])
def apply(request):
    serializer = CandidateApplicationSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response({
            'message': 'Application submitted. Status: Under Review.',
            'status': 'pending',
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def browse(request):
    qs = CandidateProfile.objects.filter(status='approved')
    category = request.query_params.get('category')
    work_pref = request.query_params.get('work_preference')
    if category:
        qs = qs.filter(category=category)
    if work_pref:
        qs = qs.filter(work_preference=work_pref)
    qs = qs.order_by('-is_featured', '-is_priority', '-rating')

    paginator = PageNumberPagination()
    paginator.page_size = 20
    page = paginator.paginate_queryset(qs, request)
    serializer = CandidatePublicSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
def candidate_detail(request, pk):
    try:
        candidate = CandidateProfile.objects.get(pk=pk, status='approved')
    except CandidateProfile.DoesNotExist:
        return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(CandidatePublicSerializer(candidate).data)


@api_view(['GET'])
def my_application(request):
    try:
        profile = request.user.candidate_profile
    except CandidateProfile.DoesNotExist:
        return Response({'error': 'No application found'}, status=status.HTTP_404_NOT_FOUND)
    return Response({
        'status': profile.status,
        'submitted_at': profile.created_at,
    })


# Admin endpoints
@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_list_candidates(request):
    qs = CandidateProfile.objects.all().order_by('-created_at')
    stat = request.query_params.get('status')
    if stat:
        qs = qs.filter(status=stat)
    serializer = CandidateAdminSerializer(qs, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def approve_candidate(request, pk):
    candidate = get_object_or_404(CandidateProfile, pk=pk)
    candidate.status = 'approved'
    candidate.save()
    if hasattr(candidate, 'user') and candidate.user:
        Notification.objects.create(
            user=candidate.user,
            title='Application Approved',
            message='Your application has been approved. You are now visible to clients.',
            type='candidate_approval',
        )
    return Response({'detail': 'Candidate approved'})


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def reject_candidate(request, pk):
    candidate = get_object_or_404(CandidateProfile, pk=pk)
    candidate.status = 'rejected'
    candidate.save()
    if hasattr(candidate, 'user') and candidate.user:
        Notification.objects.create(
            user=candidate.user,
            title='Application Rejected',
            message='We regret to inform you that your application was not approved at this time.',
            type='candidate_rejection',
        )
    return Response({'detail': 'Candidate rejected'})


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def request_update_candidate(request, pk):
    candidate = get_object_or_404(CandidateProfile, pk=pk)
    candidate.status = 'update'
    candidate.admin_notes = request.data.get('notes', '')
    candidate.save()
    if hasattr(candidate, 'user') and candidate.user:
        Notification.objects.create(
            user=candidate.user,
            title='Profile Update Requested',
            message=f'Please update your profile: {candidate.admin_notes}',
            type='candidate_update',
        )
    return Response({'detail': 'Update requested'})
