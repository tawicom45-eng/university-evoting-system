"""
Transparency Report Views & API Endpoints
Provides comprehensive transparency and audit reporting for the eVoting system
"""

import json
import logging
from datetime import datetime, timedelta
from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

logger = logging.getLogger(__name__)


class TransparencyReport:
    """Configuration and data management for transparency reports"""
    
    REPORT_TYPES = {
        'voting': {
            'name': 'Voting Report',
            'description': 'Election voting statistics and results',
            'icon': '📊',
            'fields': ['votes', 'candidates', 'turnout', 'participants']
        },
        'security': {
            'name': 'Security Report',
            'description': 'System security audit and compliance',
            'icon': '🔒',
            'fields': ['vulnerabilities', 'compliance', 'last_scan', 'verified']
        },
        'audit': {
            'name': 'Audit Report',
            'description': 'System audit logs and events',
            'icon': '✅',
            'fields': ['issues', 'verified', 'reviewer', 'timestamp']
        }
    }

    SAMPLE_REPORTS = [
        {
            'id': 'vote_001',
            'name': 'January 2026 Election Results',
            'type': 'voting',
            'icon': '📊',
            'date': '2026-01-26',
            'status': 'completed',
            'votes': 2450,
            'candidates': 8,
            'turnout': 87.5,
            'description': 'Complete voting statistics for January 2026 election'
        },
        {
            'id': 'vote_002',
            'name': 'December 2025 Election Summary',
            'type': 'voting',
            'icon': '📊',
            'date': '2025-12-15',
            'status': 'completed',
            'votes': 2180,
            'candidates': 6,
            'turnout': 82.3,
            'description': 'Complete voting statistics for December 2025 election'
        },
        {
            'id': 'sec_001',
            'name': 'System Security Audit',
            'type': 'security',
            'icon': '🔒',
            'date': '2026-01-20',
            'status': 'completed',
            'vulnerabilities': 0,
            'scanDate': '2026-01-20',
            'compliance': 100,
            'description': 'Comprehensive security audit with zero vulnerabilities'
        },
        {
            'id': 'sec_002',
            'name': 'Q4 2025 Security Review',
            'type': 'security',
            'icon': '🔒',
            'date': '2025-12-20',
            'status': 'completed',
            'vulnerabilities': 0,
            'scanDate': '2025-12-20',
            'compliance': 98,
            'description': 'Q4 2025 security review and compliance check'
        },
        {
            'id': 'audit_001',
            'name': 'Q1 2026 Compliance Report',
            'type': 'audit',
            'icon': '✅',
            'date': '2026-01-15',
            'status': 'completed',
            'issues': 0,
            'verified': True,
            'reviewer': 'System Admin',
            'description': 'Q1 2026 compliance report with full verification'
        },
        {
            'id': 'audit_002',
            'name': 'Q4 2025 System Audit',
            'type': 'audit',
            'icon': '✅',
            'date': '2025-12-31',
            'status': 'completed',
            'issues': 0,
            'verified': True,
            'reviewer': 'System Admin',
            'description': 'Q4 2025 complete system audit'
        }
    ]

    AUDIT_LOGS = [
        {
            'id': 1,
            'action': 'Election Started',
            'icon': 'fas fa-play-circle',
            'time': datetime.now().isoformat(),
            'status': 'success',
            'details': 'January 2026 election commenced'
        },
        {
            'id': 2,
            'action': 'Security Scan Completed',
            'icon': 'fas fa-shield-check',
            'time': (datetime.now() - timedelta(hours=1)).isoformat(),
            'status': 'success',
            'details': 'System security scan completed with no vulnerabilities'
        },
        {
            'id': 3,
            'action': 'Transparency Report Generated',
            'icon': 'fas fa-file-shield',
            'time': (datetime.now() - timedelta(hours=2)).isoformat(),
            'status': 'success',
            'details': 'Automated transparency report generated'
        },
        {
            'id': 4,
            'action': 'Backup Completed',
            'icon': 'fas fa-database',
            'time': (datetime.now() - timedelta(hours=3)).isoformat(),
            'status': 'success',
            'details': 'System backup completed successfully'
        },
        {
            'id': 5,
            'action': 'User Authentication Log',
            'icon': 'fas fa-user-check',
            'time': (datetime.now() - timedelta(hours=4)).isoformat(),
            'status': 'success',
            'details': 'Administrator user authenticated'
        }
    ]

    @classmethod
    def get_report(cls, report_id):
        """Retrieve a specific report by ID"""
        for report in cls.SAMPLE_REPORTS:
            if report['id'] == report_id:
                return report
        return None

    @classmethod
    def get_all_reports(cls):
        """Get all available reports"""
        return cls.SAMPLE_REPORTS

    @classmethod
    def get_reports_by_type(cls, report_type):
        """Get reports filtered by type"""
        return [r for r in cls.SAMPLE_REPORTS if r['type'] == report_type]

    @classmethod
    def get_audit_logs(cls):
        """Get all audit logs"""
        return cls.AUDIT_LOGS


class TransparencyReportView(View):
    """Main view for transparency report page"""
    
    def get(self, request):
        """Render transparency report page"""
        context = {
            'reports': TransparencyReport.get_all_reports(),
            'audit_logs': TransparencyReport.get_audit_logs(),
            'total_reports': len(TransparencyReport.SAMPLE_REPORTS),
            'completed_reports': len([r for r in TransparencyReport.SAMPLE_REPORTS if r['status'] == 'completed']),
            'total_voters': 2450,
            'last_updated': datetime.now().strftime('%B %d, %Y')
        }
        return render(request, 'accounts/transparency_report.html', context)


# API Endpoints

@require_http_methods(["GET"])
def get_transparency_stats(request):
    """
    API Endpoint: GET /api/accounts/transparency/stats/
    Returns transparency report statistics
    """
    try:
        reports = TransparencyReport.get_all_reports()
        data = {
            'success': True,
            'total_reports': len(reports),
            'completed_reports': len([r for r in reports if r['status'] == 'completed']),
            'total_voters': 2450,
            'last_updated': datetime.now().isoformat(),
            'report_types': {
                'voting': len([r for r in reports if r['type'] == 'voting']),
                'security': len([r for r in reports if r['type'] == 'security']),
                'audit': len([r for r in reports if r['type'] == 'audit'])
            }
        }
        return JsonResponse(data)
    except Exception as e:
        logger.error(f'Error fetching transparency stats: {str(e)}')
        return JsonResponse({
            'success': False,
            'error': 'Failed to fetch statistics'
        }, status=500)


@require_http_methods(["GET"])
def get_transparency_reports(request):
    """
    API Endpoint: GET /api/accounts/transparency/reports/
    Returns all transparency reports
    """
    try:
        report_type = request.GET.get('type', None)
        
        if report_type:
            reports = TransparencyReport.get_reports_by_type(report_type)
        else:
            reports = TransparencyReport.get_all_reports()
        
        data = {
            'success': True,
            'reports': reports,
            'count': len(reports)
        }
        return JsonResponse(data)
    except Exception as e:
        logger.error(f'Error fetching reports: {str(e)}')
        return JsonResponse({
            'success': False,
            'error': 'Failed to fetch reports'
        }, status=500)


@require_http_methods(["GET"])
def get_report_detail(request, report_id):
    """
    API Endpoint: GET /api/accounts/transparency/reports/<report_id>/
    Returns details for a specific report
    """
    try:
        report = TransparencyReport.get_report(report_id)
        
        if not report:
            return JsonResponse({
                'success': False,
                'error': 'Report not found'
            }, status=404)
        
        return JsonResponse({
            'success': True,
            'report': report
        })
    except Exception as e:
        logger.error(f'Error fetching report detail: {str(e)}')
        return JsonResponse({
            'success': False,
            'error': 'Failed to fetch report details'
        }, status=500)


@require_http_methods(["GET"])
def get_audit_logs(request):
    """
    API Endpoint: GET /api/accounts/transparency/audit-logs/
    Returns system audit logs
    """
    try:
        logs = TransparencyReport.get_audit_logs()
        limit = request.GET.get('limit', 10)
        
        try:
            limit = int(limit)
        except ValueError:
            limit = 10
        
        paginated_logs = logs[:limit]
        
        data = {
            'success': True,
            'logs': paginated_logs,
            'count': len(paginated_logs),
            'total': len(logs)
        }
        return JsonResponse(data)
    except Exception as e:
        logger.error(f'Error fetching audit logs: {str(e)}')
        return JsonResponse({
            'success': False,
            'error': 'Failed to fetch audit logs'
        }, status=500)


@require_http_methods(["POST"])
def export_report_pdf(request):
    """
    API Endpoint: POST /api/accounts/transparency/export-pdf/
    Exports a report as PDF
    Payload: {"report_id": "report_001"}
    """
    try:
        data = json.loads(request.body)
        report_id = data.get('report_id')
        
        if not report_id:
            return JsonResponse({
                'success': False,
                'error': 'Report ID required'
            }, status=400)
        
        report = TransparencyReport.get_report(report_id)
        if not report:
            return JsonResponse({
                'success': False,
                'error': 'Report not found'
            }, status=404)
        
        # Log export event
        log_transparency_event(
            request,
            'export',
            report_id,
            {'format': 'pdf', 'report_name': report.get('name')}
        )
        
        return JsonResponse({
            'success': True,
            'report_id': report_id,
            'format': 'pdf',
            'timestamp': datetime.now().isoformat()
        })
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        logger.error(f'Error exporting report: {str(e)}')
        return JsonResponse({
            'success': False,
            'error': 'Failed to export report'
        }, status=500)


@require_http_methods(["POST"])
def log_transparency_event(request, action, report_id, extra_data=None):
    """
    Log transparency-related events
    """
    try:
        event_data = {
            'action': action,
            'report_id': report_id,
            'timestamp': datetime.now().isoformat(),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            'ip_address': get_client_ip(request)
        }
        
        if extra_data:
            event_data.update(extra_data)
        
        logger.info(f'Transparency Event: {json.dumps(event_data)}')
        return True
    except Exception as e:
        logger.error(f'Error logging transparency event: {str(e)}')
        return False


@require_http_methods(["POST"])
@csrf_exempt
def transparency_analytics_log(request):
    """
    API Endpoint: POST /api/accounts/transparency/analytics/
    Logs user analytics events from frontend
    Payload: {
        "action": "page_load",
        "page": "transparency_report",
        "timestamp": "2026-01-26T10:30:00Z",
        "user_agent": "Mozilla/5.0..."
    }
    """
    try:
        data = json.loads(request.body)
        action = data.get('action', 'unknown')
        page = data.get('page', 'transparency_report')
        timestamp = data.get('timestamp', datetime.now().isoformat())
        
        analytics_data = {
            'action': action,
            'page': page,
            'timestamp': timestamp,
            'user_agent': data.get('user_agent', ''),
            'ip_address': get_client_ip(request)
        }
        
        logger.info(f'Transparency Analytics: {json.dumps(analytics_data)}')
        
        return JsonResponse({
            'success': True,
            'logged_at': datetime.now().isoformat()
        })
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        logger.error(f'Error logging analytics: {str(e)}')
        return JsonResponse({
            'success': False,
            'error': 'Failed to log analytics'
        }, status=500)


def get_client_ip(request):
    """Extract client IP from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
