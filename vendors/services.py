"""
Vendor Services
Business logic for vendor management, approval workflow, and company validation
"""
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from vendors.models import Company, Vendor, VendorApprovalRequest, ActivityLog


class CompanyMatcher:
    """
    Validates vendor registration against company database
    Both company name and registration number must match EXACTLY
    """
    
    @staticmethod
    def validate_company(company_name, registration_no):
        """
        Validates vendor registration against company database
        Returns (company, is_valid) tuple
        """
        try:
            # Exact match required for both fields
            company = Company.objects.get(
                name__exact=company_name,
                registration_no__exact=registration_no,
                is_active=True
            )
            return company, True
        except Company.DoesNotExist:
            return None, False
        except Company.MultipleObjectsReturned:
            # Should not happen due to unique constraints, but handle it
            return None, False
    
    @staticmethod
    def get_company_by_registration(registration_no):
        """Get company by registration number only"""
        try:
            return Company.objects.get(registration_no=registration_no, is_active=True)
        except Company.DoesNotExist:
            return None


class ApprovalWorkflow:
    """
    Manages vendor approval workflow
    """
    
    @staticmethod
    def create_approval_request(vendor, company):
        """
        Create new approval request when vendor registers
        """
        request = VendorApprovalRequest.objects.create(
            vendor=vendor,
            company=company,
            status='PENDING'
        )
        
        # Send notification email to company owner
        if company.owner and company.owner.email:
            try:
                send_mail(
                    subject=f'New Vendor Approval Request - {vendor.company_name}',
                    message=f"""
                    A new vendor has requested approval for your company.
                    
                    Vendor Details:
                    Company Name: {vendor.company_name}
                    Registration Number: {vendor.registration_number}
                    Contact Person: {vendor.contact_person}
                    Email: {vendor.contact_email}
                    
                    Please log in to your dashboard to review and approve/reject this request.
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[company.owner.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Failed to send approval notification email: {e}")
        
        return request
    
    @staticmethod
    def approve_vendor(vendor_id, approved_by):
        """
        Approve vendor registration
        """
        vendor = Vendor.objects.get(id=vendor_id)
        
        # Update vendor approval status
        vendor.is_approved = True
        vendor.approved_by = approved_by
        vendor.approved_at = timezone.now()
        vendor.save()
        
        # Update user approval status
        vendor.user.is_approved = True
        vendor.user.approved_by = approved_by
        vendor.user.approved_at = timezone.now()
        vendor.user.save()
        
        # Update approval request
        approval_request = VendorApprovalRequest.objects.filter(
            vendor=vendor,
            status='PENDING'
        ).first()
        
        if approval_request:
            approval_request.status = 'APPROVED'
            approval_request.processed_by = approved_by
            approval_request.processed_at = timezone.now()
            approval_request.save()
        
        # Log activity
        ActivityLogger.log_activity(
            user=approved_by,
            action_type='APPROVE_VENDOR',
            description=f"Approved vendor: {vendor.company_name} (ID: {vendor.id})",
            request=None
        )
        
        # Send approval email to vendor
        try:
            send_mail(
                subject='Vendor Account Approved',
                message=f"""
                Congratulations! Your vendor account has been approved.
                
                Company Name: {vendor.company_name}
                
                You can now log in and access all vendor features.
                """,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[vendor.contact_email],
                fail_silently=True,
            )
        except Exception as e:
            print(f"Failed to send approval email: {e}")
        
        return vendor
    
    @staticmethod
    def reject_vendor(vendor_id, rejected_by, reason=''):
        """
        Reject vendor registration
        """
        vendor = Vendor.objects.get(id=vendor_id)
        
        # Update approval request
        approval_request = VendorApprovalRequest.objects.filter(
            vendor=vendor,
            status='PENDING'
        ).first()
        
        if approval_request:
            approval_request.status = 'REJECTED'
            approval_request.processed_by = rejected_by
            approval_request.processed_at = timezone.now()
            approval_request.rejection_reason = reason
            approval_request.save()
        
        # Log activity
        ActivityLogger.log_activity(
            user=rejected_by,
            action_type='REJECT_VENDOR',
            description=f"Rejected vendor: {vendor.company_name} (ID: {vendor.id}). Reason: {reason}",
            request=None
        )
        
        # Send rejection email to vendor
        try:
            send_mail(
                subject='Vendor Account Application Status',
                message=f"""
                Thank you for your interest in registering as a vendor.
                
                Unfortunately, your application has been rejected.
                
                {f'Reason: {reason}' if reason else ''}
                
                If you believe this is an error, please contact the company owner.
                """,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[vendor.contact_email],
                fail_silently=True,
            )
        except Exception as e:
            print(f"Failed to send rejection email: {e}")
        
        return approval_request
    
    @staticmethod
    def get_pending_approvals(company=None):
        """
        Get all pending approval requests
        If company is provided, filter by that company
        """
        queryset = VendorApprovalRequest.objects.filter(status='PENDING')
        if company:
            queryset = queryset.filter(company=company)
        return queryset.select_related('vendor', 'vendor__user', 'company')


class ActivityLogger:
    """
    Logs all user activities for monitoring
    """
    
    @staticmethod
    def log_activity(user, action_type, description, request=None):
        """
        Log user activity with IP address and user agent
        """
        ip_address = '0.0.0.0'
        user_agent = ''
        
        if request:
            # Get IP address
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip_address = x_forwarded_for.split(',')[0].strip()
            else:
                ip_address = request.META.get('REMOTE_ADDR', '0.0.0.0')
            
            # Get user agent
            user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        ActivityLog.objects.create(
            user=user,
            action_type=action_type,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @staticmethod
    def get_vendor_activities(vendor_user_id, limit=100):
        """Get activities for a specific vendor"""
        return ActivityLog.objects.filter(
            user_id=vendor_user_id
        ).order_by('-timestamp')[:limit]
    
    @staticmethod
    def get_all_activities(limit=500):
        """Get all activities (for company owner)"""
        return ActivityLog.objects.select_related('user').order_by('-timestamp')[:limit]


class DataCleaner:
    """
    Safely clean vendor data while preserving login credentials
    """
    
    @staticmethod
    def clear_vendor_data(vendor_id, preserve_credentials=True):
        """
        Clear vendor data while preserving login credentials
        """
        from emissions.models import EmissionLog
        
        vendor = Vendor.objects.get(id=vendor_id)
        
        stats = {
            'emission_logs_deleted': 0,
            'activity_logs_deleted': 0,
            'approval_requests_deleted': 0,
        }
        
        # Clear emission logs
        emission_count = EmissionLog.objects.filter(vendor=vendor).count()
        EmissionLog.objects.filter(vendor=vendor).delete()
        stats['emission_logs_deleted'] = emission_count
        
        # Clear activity logs
        activity_count = ActivityLog.objects.filter(user=vendor.user).count()
        ActivityLog.objects.filter(user=vendor.user).delete()
        stats['activity_logs_deleted'] = activity_count
        
        # Clear old approval requests (keep current approved one)
        old_requests = VendorApprovalRequest.objects.filter(
            vendor=vendor
        ).exclude(status='APPROVED')
        approval_count = old_requests.count()
        old_requests.delete()
        stats['approval_requests_deleted'] = approval_count
        
        # Reset tier score
        vendor.tier = 'UNRATED'
        vendor.tier_score = 0.00
        vendor.save()
        
        # PRESERVE login credentials
        # Do NOT delete user account
        # Do NOT modify password
        # Do NOT modify username or email
        
        return {
            'status': 'success',
            'message': f'Cleared data for vendor: {vendor.company_name}',
            'stats': stats,
            'preserved': 'Login credentials, username, email, and password remain intact'
        }
    
    @staticmethod
    def clear_all_vendor_data(preserve_credentials=True):
        """
        Clear data for all vendors
        """
        vendors = Vendor.objects.all()
        cleared_count = 0
        total_stats = {
            'emission_logs_deleted': 0,
            'activity_logs_deleted': 0,
            'approval_requests_deleted': 0,
        }
        
        for vendor in vendors:
            result = DataCleaner.clear_vendor_data(vendor.id, preserve_credentials)
            if result['status'] == 'success':
                cleared_count += 1
                for key in total_stats:
                    total_stats[key] += result['stats'][key]
        
        return {
            'status': 'success',
            'cleared_count': cleared_count,
            'total_stats': total_stats,
            'preserved': 'All vendor login credentials remain intact'
        }
