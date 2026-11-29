"""
SACCO Member Portal Views
Self-service portal for members to view their account details
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import timedelta
from functools import wraps

from .models import Member
from transactions.models import Transaction, SavingsAccount
from loans.models import Loan, LoanRepayment


# Decorator to ensure only members can access
def member_required(view_func):
    """Decorator to restrict access to member users only"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access your account.')
            return redirect('members:member_login')
        
        # Check if user is linked to a member account
        try:
            # Use filter().first() to handle potential duplicate emails
            # Prioritize active members
            member = Member.objects.filter(
                email=request.user.email,
                is_active_member=True
            ).order_by('-registration_date').first()
            
            if not member:
                # If no active member, try any member with this email
                member = Member.objects.filter(email=request.user.email).order_by('-registration_date').first()
            
            if not member:
                messages.error(request, 'No member account found for your user. Please contact admin.')
                logout(request)
                return redirect('members:member_login')
            
            request.member = member  # Attach member to request
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error in member_required decorator: {str(e)}")
            messages.error(request, 'An error occurred. Please contact admin.')
            logout(request)
            return redirect('members:member_login')

        # Enforce password change before accessing the portal
        if getattr(request.user, 'must_change_password', False):
            if request.resolver_match and request.resolver_match.url_name != 'member_change_password':
                messages.warning(request, 'For security, please change your password before continuing.')
                return redirect('members:member_change_password')

        return view_func(request, *args, **kwargs)
    return wrapper


def member_login(request):
    """Member login page"""
    if request.user.is_authenticated:
        # If already logged in, redirect to dashboard
        try:
            # Use filter().first() to handle potential duplicate emails
            member = Member.objects.filter(email=request.user.email, is_active_member=True).first()
            if member:
                return redirect('members:member_dashboard')
            logout(request)
        except Exception:
            logout(request)
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Try to find member by email
        try:
            # Use filter().first() to get the most recent active member with this email
            # Prioritize active members, then order by most recent registration
            member = Member.objects.filter(email=email).filter(
                is_active_member=True
            ).order_by('-registration_date').first()
            
            if not member:
                # If no active member, check for any member with this email
                member = Member.objects.filter(email=email).order_by('-registration_date').first()
            
            if not member:
                messages.error(request, 'No member account found with this email.')
                return render(request, 'members/portal/login_theme.html')
            
            # Authenticate using username (email)
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                # Check member status
                if member.membership_status != 'active':
                    messages.error(request, f'Your membership is {member.membership_status}. Please contact admin.')
                    return render(request, 'members/portal/login_theme.html')
                
                # Capture first-login state before login() updates last_login
                is_first_login = user.last_login is None or getattr(user, 'must_change_password', False)

                login(request, user)

                # Force password change if flagged or on first login
                if is_first_login:
                    if not user.must_change_password:
                        user.must_change_password = True
                        user.save(update_fields=['must_change_password'])
                    messages.warning(request, 'Welcome! For security, please change your temporary password.')
                    return redirect('members:member_change_password')
                
                messages.success(request, f'Welcome back, {member.get_full_name()}!')
                
                # Redirect to next page or dashboard
                next_url = request.GET.get('next', 'members:member_dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid email or password.')
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error during member login for {email}: {str(e)}")
            messages.error(request, 'An error occurred during login. Please contact admin.')
    
    return render(request, 'members/portal/login_theme.html')


@login_required
def member_logout(request):
    """Member logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('members:member_login')


@login_required
@member_required
def member_change_password(request):
    """Change member password"""
    from django.contrib.auth import update_session_auth_hash
    from .member_emails import send_password_changed_email
    
    member = request.member
    
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')
        
        # Validate old password
        if not request.user.check_password(old_password):
            messages.error(request, 'Your current password is incorrect.')
            return render(request, 'members/portal/change_password.html', {'member': member})
        
        # Validate new passwords match
        if new_password1 != new_password2:
            messages.error(request, 'New passwords do not match.')
            return render(request, 'members/portal/change_password.html', {'member': member})
        
        # Validate password strength
        if len(new_password1) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'members/portal/change_password.html', {'member': member})
        
        # Check password is different from old
        if old_password == new_password1:
            messages.error(request, 'New password must be different from current password.')
            return render(request, 'members/portal/change_password.html', {'member': member})
        
        # Change password
        request.user.set_password(new_password1)
        request.user.must_change_password = False
        request.user.save()
        
        # Update session to prevent logout
        update_session_auth_hash(request, request.user)
        
        # Send confirmation email
        try:
            send_password_changed_email(member)
        except:
            pass  # Don't fail if email doesn't send
        
        messages.success(request, '✅ Password changed successfully! You can now access your account.')
        return redirect('members:member_dashboard')
    
    # Check if this is forced password change (first login)
    is_first_login = getattr(request.user, 'must_change_password', False)
    
    return render(request, 'members/portal/change_password.html', {
        'member': member,
        'is_first_login': is_first_login
    })


@login_required
@member_required
def member_dashboard(request):
    """Member personal dashboard"""
    member = request.member
    
    # Get savings accounts
    savings_accounts = SavingsAccount.objects.filter(member=member)
    total_savings = savings_accounts.aggregate(Sum('current_balance'))['current_balance__sum'] or 0
    
    # Get share capital (from Member model)
    total_shares = member.share_value or 0
    
    # Get loans
    active_loans = Loan.objects.filter(member=member, status='active')
    pending_loans = Loan.objects.filter(member=member, status='pending')
    completed_loans = Loan.objects.filter(member=member, status='completed')
    
    # Calculate total loan amounts
    total_borrowed = active_loans.aggregate(Sum('approved_amount'))['approved_amount__sum'] or 0
    total_repaid = LoanRepayment.objects.filter(
        loan__member=member
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    outstanding_balance = 0
    for loan in active_loans:
        outstanding_balance += (loan.approved_amount or 0) - (loan.total_repaid or 0)
    
    # Recent transactions (last 10)
    recent_transactions = Transaction.objects.filter(
        member=member,
        status='completed'
    ).order_by('-transaction_date')[:10]
    
    # Get monthly activity
    thirty_days_ago = timezone.now().date() - timedelta(days=30)
    monthly_deposits = Transaction.objects.filter(
        member=member,
        transaction_type='savings_deposit',
        transaction_date__gte=thirty_days_ago,
        status='completed'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    monthly_withdrawals = Transaction.objects.filter(
        member=member,
        transaction_type='savings_withdrawal',
        transaction_date__gte=thirty_days_ago,
        status='completed'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calculate total balance
    total_balance = total_savings + total_shares
    
    context = {
        'member': member,
        'savings_accounts': savings_accounts,
        'total_savings': total_savings,
        'total_shares': total_shares,
        'total_balance': total_balance,
        'active_loans': active_loans,
        'pending_loans': pending_loans,
        'completed_loans_count': completed_loans.count(),
        'total_borrowed': total_borrowed,
        'total_repaid': total_repaid,
        'outstanding_balance': outstanding_balance,
        'recent_transactions': recent_transactions,
        'monthly_deposits': monthly_deposits,
        'monthly_withdrawals': monthly_withdrawals,
    }
    
    # Use new themed template for all devices
    return render(request, 'members/portal/dashboard_theme.html', context)


@login_required
@member_required
def member_profile(request):
    """Member profile view"""
    member = request.member
    
    context = {
        'member': member,
    }
    
    return render(request, 'members/portal/profile_theme.html', context)


@login_required
@member_required
def member_savings(request):
    """Member savings accounts view"""
    member = request.member
    
    # Get all savings accounts
    savings_accounts = SavingsAccount.objects.filter(member=member).order_by('-created_at')
    
    # Get savings transactions
    savings_transactions = Transaction.objects.filter(
        member=member,
        transaction_type__in=['savings_deposit', 'savings_withdrawal'],
        status='completed'
    ).order_by('-transaction_date')
    
    # Calculate totals
    total_deposits = Transaction.objects.filter(
        member=member,
        transaction_type='savings_deposit',
        status='completed'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_withdrawals = Transaction.objects.filter(
        member=member,
        transaction_type='savings_withdrawal',
        status='completed'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'member': member,
        'savings_accounts': savings_accounts,
        'savings_transactions': savings_transactions,
        'total_deposits': total_deposits,
        'total_withdrawals': total_withdrawals,
    }
    
    return render(request, 'members/portal/savings_theme.html', context)


@login_required
@member_required
def member_loans(request):
    """Member loans view"""
    member = request.member
    
    # Get all loans
    loans = Loan.objects.filter(member=member).order_by('-application_date')
    
    # Separate loans by status
    active_loans = loans.filter(status='active')
    pending_loans = loans.filter(status='pending')
    completed_loans = loans.filter(status='completed')
    
    # Get loan repayments
    loan_repayments = LoanRepayment.objects.filter(
        loan__member=member
    ).order_by('-payment_date')[:20]
    
    # Calculate statistics
    total_borrowed = loans.filter(
        status__in=['approved', 'disbursed', 'active', 'completed']
    ).aggregate(Sum('approved_amount'))['approved_amount__sum'] or 0
    
    total_repaid = LoanRepayment.objects.filter(
        loan__member=member
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    outstanding_balance = total_borrowed - total_repaid
    
    context = {
        'member': member,
        'loans': loans,
        'active_loans': active_loans,
        'pending_loans': pending_loans,
        'completed_loans': completed_loans,
        'loan_repayments': loan_repayments,
        'total_borrowed': total_borrowed,
        'total_approved': total_borrowed,  # Keep for backwards compatibility
        'total_repaid': total_repaid,
        'outstanding_balance': outstanding_balance,
    }
    
    return render(request, 'members/portal/loans_theme.html', context)


@login_required
@member_required
def member_transactions(request):
    """Member transaction history"""
    member = request.member
    
    # Get all transactions
    transactions = Transaction.objects.filter(
        member=member
    ).order_by('-transaction_date')
    
    # Filter by type if requested
    transaction_type = request.GET.get('type')
    if transaction_type:
        transactions = transactions.filter(transaction_type=transaction_type)
    
    # Filter by date range
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if date_from:
        transactions = transactions.filter(transaction_date__gte=date_from)
    if date_to:
        transactions = transactions.filter(transaction_date__lte=date_to)
    
    # Calculate totals
    total_deposits = transactions.filter(
        transaction_type='savings_deposit'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_withdrawals = transactions.filter(
        transaction_type='savings_withdrawal'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_share_purchases = transactions.filter(
        transaction_type='share_purchase'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'member': member,
        'transactions': transactions,
        'total_deposits': total_deposits,
        'total_withdrawals': total_withdrawals,
        'total_share_purchases': total_share_purchases,
        'selected_type': transaction_type,
    }
    
    return render(request, 'members/portal/transactions_theme.html', context)


@login_required
@member_required
def member_shares(request):
    """Member shares view"""
    member = request.member
    
    # Get share transactions
    share_transactions = Transaction.objects.filter(
        member=member,
        transaction_type='share_purchase',
        status='completed'
    ).order_by('-transaction_date')
    
    # Calculate statistics
    total_share_value = share_transactions.aggregate(Sum('amount'))['amount__sum'] or 0
    number_of_purchases = share_transactions.count()
    
    context = {
        'member': member,
        'share_transactions': share_transactions,
        'total_share_value': total_share_value,
        'number_of_purchases': number_of_purchases,
    }
    
    return render(request, 'members/portal/shares_theme.html', context)


@login_required
@member_required
def member_statements(request):
    """Member account statement"""
    member = request.member
    
    # Date range (default: last 3 months)
    date_to = timezone.now().date()
    date_from = date_to - timedelta(days=90)
    
    # Get date range from request
    if request.GET.get('date_from'):
        date_from = request.GET.get('date_from')
    if request.GET.get('date_to'):
        date_to = request.GET.get('date_to')
    
    # Get all transactions in date range
    transactions = Transaction.objects.filter(
        member=member,
        transaction_date__gte=date_from,
        transaction_date__lte=date_to,
        status='completed'
    ).order_by('transaction_date')
    
    # Calculate running balance
    running_balance = 0
    transactions_with_balance = []
    
    for transaction in transactions:
        if transaction.transaction_type in ['savings_deposit', 'share_purchase']:
            running_balance += transaction.amount
        elif transaction.transaction_type == 'savings_withdrawal':
            running_balance -= transaction.amount
        
        transactions_with_balance.append({
            'transaction': transaction,
            'balance': running_balance
        })
    
    # Get opening and closing balances
    opening_balance = member.total_savings - running_balance if running_balance else member.total_savings
    closing_balance = member.total_savings
    
    context = {
        'member': member,
        'transactions_with_balance': transactions_with_balance,
        'date_from': date_from,
        'date_to': date_to,
        'opening_balance': opening_balance,
        'closing_balance': closing_balance,
    }
    
    return render(request, 'members/portal/statement_theme.html', context)


@login_required
@member_required
def member_financial_statement(request):
    """Generate comprehensive financial statement for member"""
    member = request.member
    from datetime import date
    from dateutil.relativedelta import relativedelta
    
    # Date range (default last 12 months)
    date_to = date.today()
    date_from = date_to - relativedelta(months=12)
    
    if request.GET.get('date_from'):
        date_from = datetime.strptime(request.GET.get('date_from'), '%Y-%m-%d').date()
    if request.GET.get('date_to'):
        date_to = datetime.strptime(request.GET.get('date_to'), '%Y-%m-%d').date()
    
    # Assets
    savings_accounts = SavingsAccount.objects.filter(member=member)
    total_savings = savings_accounts.aggregate(Sum('current_balance'))['current_balance__sum'] or 0
    total_shares = member.share_value or 0
    total_assets = total_savings + total_shares
    
    # Liabilities
    active_loans = Loan.objects.filter(member=member, status='active')
    total_loan_balance = 0
    for loan in active_loans:
        total_loan_balance += (loan.approved_amount or 0) - (loan.total_repaid or 0)
    
    # Income (deposits in period)
    income_transactions = Transaction.objects.filter(
        member=member,
        transaction_type__in=['deposit', 'savings_deposit', 'share_purchase'],
        transaction_date__range=[date_from, date_to],
        status='completed'
    )
    total_income = income_transactions.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Expenses (withdrawals and loan payments in period)
    expense_transactions = Transaction.objects.filter(
        member=member,
        transaction_type__in=['withdrawal', 'savings_withdrawal', 'loan_repayment'],
        transaction_date__range=[date_from, date_to],
        status='completed'
    )
    total_expenses = expense_transactions.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Net worth
    net_worth = total_assets - total_loan_balance
    
    # Monthly breakdown
    from django.db.models.functions import TruncMonth
    monthly_summary = Transaction.objects.filter(
        member=member,
        transaction_date__range=[date_from, date_to],
        status='completed'
    ).annotate(
        month=TruncMonth('transaction_date')
    ).values('month').annotate(
        total_deposits=Sum('amount', filter=models.Q(transaction_type__in=['deposit', 'savings_deposit'])),
        total_withdrawals=Sum('amount', filter=models.Q(transaction_type__in=['withdrawal', 'savings_withdrawal']))
    ).order_by('month')
    
    context = {
        'member': member,
        'date_from': date_from,
        'date_to': date_to,
        # Assets
        'savings_accounts': savings_accounts,
        'total_savings': total_savings,
        'total_shares': total_shares,
        'total_assets': total_assets,
        # Liabilities
        'active_loans': active_loans,
        'total_loan_balance': total_loan_balance,
        # Income & Expenses
        'income_transactions': income_transactions[:10],
        'total_income': total_income,
        'expense_transactions': expense_transactions[:10],
        'total_expenses': total_expenses,
        'net_income': total_income - total_expenses,
        # Net Worth
        'net_worth': net_worth,
        # Summary
        'monthly_summary': monthly_summary,
    }
    
    return render(request, 'members/portal/financial_statement.html', context)
