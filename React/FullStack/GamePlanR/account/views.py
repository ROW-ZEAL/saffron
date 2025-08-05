from rest_framework.response import Response
from rest_framework import status, serializers
from rest_framework.views import APIView
from account.serializers import (SendPasswordResetEmailSerializer, UserChangePasswordSerializer, 
    UserLoginSerializer, UserPasswordResetSerializer, UserProfileSerializer, 
    UserRegistrationSerializer, AdminRegistrationSerializer, AdminRequestSerializer)
from account.models import AdminRegistrationRequest
from django.contrib.auth import authenticate
from account.renderers import UserRenderer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone

# Generate Token Manually
def get_tokens_for_user(user):
  refresh = RefreshToken.for_user(user)
  return {
      'refresh': str(refresh),
      'access': str(refresh.access_token),
  }

class UserRegistrationView(APIView):
  renderer_classes = [UserRenderer]
  def post(self, request, format=None):
    serializer = UserRegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token = get_tokens_for_user(user)
    return Response({'token':token, 'msg':'Registration Successful'}, status=status.HTTP_201_CREATED)

class UserLoginView(APIView):
  renderer_classes = [UserRenderer]
  def post(self, request, format=None):
    serializer = UserLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.data.get('email')
    password = serializer.data.get('password')
    user = authenticate(email=email, password=password)
    if user is not None:
      token = get_tokens_for_user(user)
      return Response({'token':token, 'msg':'Login Success'}, status=status.HTTP_200_OK)
    else:
      return Response({'errors':{'non_field_errors':['Email or Password is not Valid']}}, status=status.HTTP_404_NOT_FOUND)

class UserProfileView(APIView):
  renderer_classes = [UserRenderer]
  permission_classes = [IsAuthenticated]
  def get(self, request, format=None):
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)

class UserChangePasswordView(APIView):
  renderer_classes = [UserRenderer]
  permission_classes = [IsAuthenticated]
  def post(self, request, format=None):
    serializer = UserChangePasswordSerializer(data=request.data, context={'user':request.user})
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Changed Successfully'}, status=status.HTTP_200_OK)

class SendPasswordResetEmailView(APIView):
  renderer_classes = [UserRenderer]
  def post(self, request, format=None):
    serializer = SendPasswordResetEmailSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset link send. Please check your Email'}, status=status.HTTP_200_OK)

class UserPasswordResetView(APIView):
    renderer_classes = [UserRenderer]
    def post(self, request, uid, token, format=None):
        serializer = UserPasswordResetSerializer(data=request.data, context={'uid':uid, 'token':token})
        serializer.is_valid(raise_exception=True)
        return Response({'msg':'Password Reset Successfully'}, status=status.HTTP_200_OK)


class AdminRegistrationView(APIView):
    renderer_classes = [UserRenderer]
    
    def post(self, request, format=None):
        print('Request Data:', request.data)
        serializer = AdminRegistrationSerializer(data=request.data)
        try:
            print('Validating data...')
            if not serializer.is_valid():
                print('Validation errors:', serializer.errors)
                return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            
            print('Creating user...')
            user = serializer.save()
            print('User created successfully')
            return Response({
                'msg': 'Admin registration request submitted successfully. Waiting for approval.',
                'user': UserProfileSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        except serializers.ValidationError as e:
            print('Validation error:', e.detail)
            return Response({'errors': e.detail}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print('Exception:', str(e))
            return Response(
                {'errors': {'non_field_errors': str(e)}},
                status=status.HTTP_400_BAD_REQUEST
            )

class AdminRequestActionView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    def post(self, request, request_id, action):
        try:
            admin_request = AdminRegistrationRequest.objects.get(id=request_id)
            
            if admin_request.status != 'pending':
                return Response(
                    {'error': 'This request has already been processed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if action == 'approve':
                admin_request.status = 'approved'
                admin_request.user.is_admin = True
                admin_request.user.save()
            elif action == 'reject':
                admin_request.status = 'rejected'
                admin_request.reason = request.data.get('reason', '')
            else:
                return Response(
                    {'error': 'Invalid action'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            admin_request.response_date = timezone.now()
            admin_request.response_by = request.user
            admin_request.save()
            
            return Response({'status': 'success'}, status=status.HTTP_200_OK)
            
        except AdminRegistrationRequest.DoesNotExist:
            return Response(
                {'error': 'Admin request not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AdminRequestListView(APIView):
    renderer_classes = [UserRenderer]
    permission_classes = [IsAuthenticated]
    
    def get(self, request, format=None):
        if not request.user.is_admin:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        requests = AdminRegistrationRequest.objects.filter(status='pending')
        serializer = AdminRequestSerializer(requests, many=True)
        return Response(serializer.data)


class AdminLoginView(APIView):
    renderer_classes = [UserRenderer]

    def post(self, request, format=None):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.data.get('email')
        password = serializer.data.get('password')
        user = authenticate(email=email, password=password)

        if user is not None and user.is_staff:
            token = get_tokens_for_user(user)
            return Response({
                'token': token,
                'msg': 'Admin Login Success',
                'user': {
                    'email': user.email,
                    'name': user.name,
                    'is_admin': user.is_staff
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response(
                {'errors': {'non_field_errors': ['Invalid admin credentials']}},
                status=status.HTTP_401_UNAUTHORIZED
            )


class AdminRequestActionView(APIView):
    renderer_classes = [UserRenderer]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, request_id, format=None):
        if not request.user.is_admin:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            admin_request = AdminRegistrationRequest.objects.get(id=request_id)
        except AdminRegistrationRequest.DoesNotExist:
            return Response({'error': 'Request not found'}, status=status.HTTP_404_NOT_FOUND)
        
        action = request.data.get('action')
        reason = request.data.get('reason', '')
        
        if action not in ['approve', 'reject']:
            return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
        
        admin_request.status = 'approved' if action == 'approve' else 'rejected'
        admin_request.response_by = request.user
        admin_request.reason = reason
        admin_request.save()
        
        if action == 'approve':
            admin_request.user.is_admin = True
            admin_request.user.save()
            msg = 'Admin request approved successfully'
        else:
            msg = 'Admin request rejected successfully'
        
        return Response({'msg': msg}, status=status.HTTP_200_OK)
