"""
Email notifications for SACCO members
"""

from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from sacco_settings.models import ClinicSettings


def send_welcome_email(member, temporary_password):
    """
    Send welcome email to new member with login credentials
    
    Args:
        member: Member instance
        temporary_password: Generated temporary password
    """
    # Get the dynamic sacco name
    sacco_settings = ClinicSettings.get_settings()
    sacco_name = sacco_settings.sacco_name
    
    subject = f'Welcome to {sacco_name} - Your Login Credentials'
    
    # HTML email content
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #1B5E96 0%, #2E8B57 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .credentials {{ background: white; padding: 20px; border-left: 4px solid #1B5E96; margin: 20px 0; }}
            .credential-item {{ margin: 10px 0; }}
            .credential-label {{ font-weight: bold; color: #1B5E96; }}
            .credential-value {{ font-family: monospace; background: #f0f0f0; padding: 8px 12px; display: inline-block; border-radius: 4px; }}
            .warning {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; }}
            .button {{ display: inline-block; background: #1B5E96; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
            .footer {{ text-align: center; color: #666; margin-top: 30px; font-size: 0.9em; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Welcome to {sacco_name}!</h1>
                <p>Your Member Portal is Ready</p>
            </div>
            <div class="content">
                <p>Dear {member.get_full_name()},</p>
                
                <p>Welcome to {sacco_name}! We're excited to have you as a member.</p>
                
                <p>Your member account has been successfully created with the following details:</p>
                
                <div class="credentials">
                    <div class="credential-item">
                        <span class="credential-label">Member Number:</span>
                        <span class="credential-value">{member.member_number}</span>
                    </div>
                    <div class="credential-item">
                        <span class="credential-label">Account Number:</span>
                        <span class="credential-value">{member.account_number}</span>
                    </div>
                </div>
                
                <h3>🔐 Your Member Portal Access</h3>
                
                <p>You can now access your account online through our Member Portal:</p>
                
                <div class="credentials">
                    <div class="credential-item">
                        <span class="credential-label">Portal URL:</span><br>
                        <a href="http://172.16.61.154:8000/members/portal/login/" style="color: #1B5E96;">
                            http://172.16.61.154:8000/members/portal/login/
                        </a>
                    </div>
                    <div class="credential-item">
                        <span class="credential-label">Email/Username:</span>
                        <span class="credential-value">{member.email}</span>
                    </div>
                    <div class="credential-item">
                        <span class="credential-label">Temporary Password:</span>
                        <span class="credential-value">{temporary_password}</span>
                    </div>
                </div>
                
                <div class="warning">
                    <strong>⚠️ IMPORTANT - Security Notice:</strong>
                    <ul>
                        <li>This is a <strong>temporary password</strong></li>
                        <li>You will be required to <strong>change it</strong> when you first login</li>
                        <li>Choose a strong, unique password</li>
                        <li>Keep your login credentials secure</li>
                        <li>Never share your password with anyone</li>
                    </ul>
                </div>
                
                <center>
                    <a href="http://172.16.61.154:8000/members/portal/login/" class="button">
                        Login to Member Portal
                    </a>
                </center>
                
                <h3>📱 What You Can Do in the Member Portal:</h3>
                <ul>
                    <li>✅ View your savings accounts and balances</li>
                    <li>✅ Check loan status and repayment history</li>
                    <li>✅ Track your share capital</li>
                    <li>✅ Review transaction history</li>
                    <li>✅ Download account statements</li>
                </ul>
                
                <p><strong>Need Help?</strong></p>
                <p>If you have any questions or need assistance, please contact us:</p>
                <ul>
                    <li>📞 Phone: +256 700 000 000</li>
                    <li>📧 Email: info@sacco.com</li>
                    <li>🏢 Visit our office during business hours</li>
                </ul>
                
                <div class="footer">
                    <p>Thank you for choosing {sacco_name}</p>
                    <p><small>This is an automated message. Please do not reply to this email.</small></p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Plain text version
    plain_message = f"""
    Welcome to {sacco_name}!
    
    Dear {member.get_full_name()},
    
    Your member account has been successfully created.
    
    MEMBER DETAILS:
    - Member Number: {member.member_number}
    - Account Number: {member.account_number}
    
    MEMBER PORTAL ACCESS:
    - Portal URL: http://172.16.61.154:8000/members/portal/login/
    - Email/Username: {member.email}
    - Temporary Password: {temporary_password}
    
    IMPORTANT - SECURITY NOTICE:
    - This is a TEMPORARY password
    - You MUST change it when you first login
    - Choose a strong, unique password
    - Keep your credentials secure
    - Never share your password
    
    WHAT YOU CAN DO:
    - View savings accounts and balances
    - Check loan status and repayment history
    - Track share capital
    - Review transaction history
    - Download account statements
    
    NEED HELP?
    Phone: +256 700 000 000
    Email: info@sacco.com
    
    Thank you for choosing {sacco_name}!
    """
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member.email],
            html_message=html_message,
            fail_silently=False,
        )
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Successfully sent welcome email to {member.email}")
        return True
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to send welcome email to {member.email}: {str(e)}")
        logger.error(f"Email settings - HOST: {settings.EMAIL_HOST}, PORT: {settings.EMAIL_PORT}, FROM: {settings.DEFAULT_FROM_EMAIL}")
        print(f"Email error details: {str(e)}")
        return False


def send_password_changed_email(member):
    """
    Send confirmation email after password change
    
    Args:
        member: Member instance
    """
    # Get the dynamic sacco name
    sacco_settings = ClinicSettings.get_settings()
    sacco_name = sacco_settings.sacco_name
    
    subject = f'{sacco_name} - Password Changed Successfully'
    
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: #2E8B57; color: white; padding: 20px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .success {{ background: #d4edda; border-left: 4px solid #28a745; padding: 15px; margin: 20px 0; }}
            .footer {{ text-align: center; color: #666; margin-top: 30px; font-size: 0.9em; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>✅ Password Changed Successfully</h2>
            </div>
            <div class="content">
                <p>Dear {member.get_full_name()},</p>
                
                <div class="success">
                    <strong>Your password has been changed successfully.</strong>
                </div>
                
                <p>Your SACCO Member Portal password was changed on {member.last_updated.strftime('%B %d, %Y at %I:%M %p')}.</p>
                
                <p>If you did not make this change, please contact us immediately:</p>
                <ul>
                    <li>📞 Phone: +256 700 000 000</li>
                    <li>📧 Email: info@sacco.com</li>
                </ul>
                
                <p>For your security:</p>
                <ul>
                    <li>Use a strong, unique password</li>
                    <li>Never share your password</li>
                    <li>Change your password regularly</li>
                </ul>
                
                <div class="footer">
                    <p>Thank you for using {sacco_name}</p>
                    <p><small>This is an automated security notification.</small></p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_message = f"""
    Password Changed Successfully
    
    Dear {member.get_full_name()},
    
    Your SACCO Member Portal password was changed successfully.
    
    If you did not make this change, please contact us immediately:
    Phone: +256 700 000 000
    Email: info@sacco.com
    
    Thank you for using {sacco_name}
    """
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member.email],
            html_message=html_message,
            fail_silently=True,
        )
        return True
    except Exception as e:
        print(f"Failed to send password change confirmation to {member.email}: {str(e)}")
        return False
