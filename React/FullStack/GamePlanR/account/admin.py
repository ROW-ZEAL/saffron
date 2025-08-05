from django.contrib import admin
from django.utils import timezone
from account.models import User, AdminRegistrationRequest
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib import messages

class UserModelAdmin(BaseUserAdmin):
  # The fields to be used in displaying the User model.
  # These override the definitions on the base UserModelAdmin
  # that reference specific fields on auth.User.
  list_display = ('id', 'email', 'name', 'tc', 'is_admin', 'is_admin_requested')
  list_filter = ('is_admin', 'is_admin_requested')
  fieldsets = (
      ('User Credentials', {'fields': ('email', 'password')}),
      ('Personal info', {'fields': ('name', 'tc')}),
      ('Permissions', {'fields': ('is_admin', 'is_admin_requested')}),
  )
  # add_fieldsets is not a standard ModelAdmin attribute. UserModelAdmin
  # overrides get_fieldsets to use this attribute when creating a user.
  add_fieldsets = (
      (None, {
          'classes': ('wide',),
          'fields': ('email', 'name', 'tc', 'password1', 'password2'),
      }),
  )
  search_fields = ('email',)
  ordering = ('email', 'id')
  filter_horizontal = ()


class AdminRegistrationRequestAdmin(admin.ModelAdmin):
    list_display = ('user_email', 'user_name', 'status', 'request_date', 'response_date')
    list_filter = ('status',)
    search_fields = ('user__email', 'user__name')
    readonly_fields = ('request_date', 'response_date', 'response_by')
    ordering = ('-request_date',)
    actions = ['approve_requests', 'reject_requests']

    def user_email(self, obj):
        return obj.user.email if obj and obj.user else ''
    user_email.short_description = 'Email'

    def user_name(self, obj):
        return obj.user.name if obj and obj.user else ''
    user_name.short_description = 'Name'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

    def has_add_permission(self, request):
        return False

    def approve_requests(self, request, queryset):
        for admin_request in queryset:
            if admin_request.status == 'pending':
                admin_request.status = 'approved'
                admin_request.response_date = timezone.now()
                admin_request.response_by = request.user
                admin_request.user.is_admin = True
                admin_request.user.save()
                admin_request.save()
        
        count = queryset.count()
        self.message_user(request, f'{count} request(s) were successfully approved.')
    approve_requests.short_description = 'Approve selected requests'

    def reject_requests(self, request, queryset):
        for admin_request in queryset:
            if admin_request.status == 'pending':
                admin_request.status = 'rejected'
                admin_request.response_date = timezone.now()
                admin_request.response_by = request.user
                admin_request.save()
        
        count = queryset.count()
        self.message_user(request, f'{count} request(s) were successfully rejected.')
    reject_requests.short_description = 'Reject selected requests'

# Register the models
admin.site.register(User, UserModelAdmin)
admin.site.register(AdminRegistrationRequest, AdminRegistrationRequestAdmin)