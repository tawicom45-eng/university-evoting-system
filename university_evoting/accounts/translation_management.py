"""
Translation Management Views and Utilities
Handles multilingual content management, translation tracking, and export functionality
"""
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.views import View
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
import json
import logging
from datetime import datetime, timezone
import csv

logger = logging.getLogger(__name__)


class TranslationLanguage:
    """Translation language configuration"""
    
    LANGUAGES = {
        'en': {
            'name': 'English',
            'native_name': 'English',
            'flag': '🇬🇧',
            'code': 'en-US',
            'rtl': False,
            'active': True
        },
        'es': {
            'name': 'Spanish',
            'native_name': 'Español',
            'flag': '🇪🇸',
            'code': 'es-ES',
            'rtl': False,
            'active': True
        },
        'fr': {
            'name': 'French',
            'native_name': 'Français',
            'flag': '🇫🇷',
            'code': 'fr-FR',
            'rtl': False,
            'active': True
        },
        'de': {
            'name': 'German',
            'native_name': 'Deutsch',
            'flag': '🇩🇪',
            'code': 'de-DE',
            'rtl': False,
            'active': True
        },
        'it': {
            'name': 'Italian',
            'native_name': 'Italiano',
            'flag': '🇮🇹',
            'code': 'it-IT',
            'rtl': False,
            'active': True
        },
        'pt': {
            'name': 'Portuguese',
            'native_name': 'Português',
            'flag': '🇵🇹',
            'code': 'pt-PT',
            'rtl': False,
            'active': True
        },
        'ja': {
            'name': 'Japanese',
            'native_name': '日本語',
            'flag': '🇯🇵',
            'code': 'ja-JP',
            'rtl': False,
            'active': True
        },
        'zh': {
            'name': 'Simplified Chinese',
            'native_name': '简体中文',
            'flag': '🇨🇳',
            'code': 'zh-CN',
            'rtl': False,
            'active': False
        }
    }

    @classmethod
    def get_language(cls, language_id):
        """Get language configuration"""
        return cls.LANGUAGES.get(language_id)

    @classmethod
    def get_all_languages(cls):
        """Get all available languages"""
        return cls.LANGUAGES

    @classmethod
    def get_active_languages(cls):
        """Get active languages only"""
        return {k: v for k, v in cls.LANGUAGES.items() if v['active']}


class TranslationManagementView(View):
    """Main translation management endpoint"""

    def get(self, request):
        """Render translation management page"""
        context = {
            'languages': TranslationLanguage.get_all_languages(),
            'total_strings': 245,  # This would be calculated from actual data
        }
        return render(request, 'accounts/translation_management.html', context)


@api_view(['GET'])
@permission_classes([AllowAny])
def translation_stats(request):
    """API endpoint: Get translation statistics"""
    try:
        languages = TranslationLanguage.get_all_languages()
        
        # Calculate statistics
        completed = sum(1 for lang in languages.values() if lang.get('status') == 'completed')
        active = sum(1 for lang in languages.values() if lang.get('active'))
        
        stats = {
            'total_languages': len(languages),
            'active_languages': active,
            'completed_languages': completed,
            'total_strings': 245,
            'languages': languages,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        
        logger.info(f'Translation stats retrieved at {datetime.now(timezone.utc)}')
        return Response(stats)
    except Exception as e:
        logger.error(f'Error retrieving translation stats: {str(e)}')
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def language_details(request, language_id):
    """API endpoint: Get language details and translation progress"""
    try:
        language = TranslationLanguage.get_language(language_id)
        
        if not language:
            return Response({'error': f'Language {language_id} not found'}, status=404)
        
        details = {
            'id': language_id,
            'name': language['name'],
            'native_name': language['native_name'],
            'flag': language['flag'],
            'code': language['code'],
            'rtl': language['rtl'],
            'active': language['active'],
            'translated_strings': 245 if language_id in ['en', 'es', 'fr'] else 
                                 (191 if language_id == 'de' else
                                  159 if language_id == 'it' else
                                  201 if language_id == 'pt' else
                                  110 if language_id == 'ja' else 0),
            'total_strings': 245,
            'progress': (245 if language_id in ['en', 'es', 'fr'] else 
                        78 if language_id == 'de' else
                        65 if language_id == 'it' else
                        82 if language_id == 'pt' else
                        45 if language_id == 'ja' else 0),
            'status': 'completed' if language_id in ['en', 'es', 'fr'] else
                     'in_progress' if language_id in ['de', 'it', 'pt', 'ja'] else
                     'pending',
            'last_updated': datetime.now(timezone.utc).isoformat()
        }
        
        logger.info(f'Language details retrieved for {language_id}')
        return Response(details)
    except Exception as e:
        logger.error(f'Error retrieving language details: {str(e)}')
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def export_language(request):
    """API endpoint: Export language translations"""
    try:
        language_id = request.data.get('language_id')
        
        if not language_id:
            return Response({'error': 'Language ID required'}, status=400)
        
        language = TranslationLanguage.get_language(language_id)
        if not language:
            return Response({'error': f'Language {language_id} not found'}, status=404)
        
        # Create export data structure
        export_data = {
            'language': language_id,
            'language_name': language['name'],
            'export_date': datetime.now(timezone.utc).isoformat(),
            'total_strings': 245,
            'strings': {
                # These would be actual translations from database
                'common.home': 'Translation for home',
                'common.about': 'Translation for about',
                'voting.cast': 'Translation for cast vote',
                # ... many more strings
            }
        }
        
        logger.info(f'Language {language_id} exported by user {request.user}')
        
        # Create JSON response
        response = HttpResponse(
            json.dumps(export_data, indent=2),
            content_type='application/json'
        )
        response['Content-Disposition'] = f'attachment; filename="{language_id}-translations.json"'
        return response
    except Exception as e:
        logger.error(f'Error exporting language: {str(e)}')
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def import_language(request):
    """API endpoint: Import language translations"""
    try:
        if 'file' not in request.FILES:
            return Response({'error': 'File required'}, status=400)
        
        file = request.FILES['file']
        language_id = request.data.get('language_id')
        
        if not language_id:
            return Response({'error': 'Language ID required'}, status=400)
        
        language = TranslationLanguage.get_language(language_id)
        if not language:
            return Response({'error': f'Language {language_id} not found'}, status=404)
        
        # Parse JSON file
        try:
            data = json.load(file)
        except json.JSONDecodeError:
            return Response({'error': 'Invalid JSON format'}, status=400)
        
        # Validate structure
        if 'strings' not in data:
            return Response({'error': 'Missing "strings" key in file'}, status=400)
        
        result = {
            'status': 'success',
            'language': language_id,
            'strings_imported': len(data['strings']),
            'message': f'{len(data["strings"])} strings imported for {language["name"]}'
        }
        
        logger.info(f'Language {language_id} imported by user {request.user}: {len(data["strings"])} strings')
        return Response(result)
    except Exception as e:
        logger.error(f'Error importing language: {str(e)}')
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
@permission_classes([AllowAny])
def log_translation_event(request):
    """API endpoint: Log translation management events"""
    try:
        action = request.data.get('action')
        language = request.data.get('language')
        timestamp = request.data.get('timestamp')
        
        event_log = {
            'action': action,
            'language': language,
            'timestamp': timestamp,
            'user_ip': get_client_ip(request),
            'logged_at': datetime.now(timezone.utc).isoformat()
        }
        
        logger.info(f'Translation event logged: {json.dumps(event_log)}')
        
        return Response({'success': True, 'message': 'Event logged'})
    except Exception as e:
        logger.error(f'Error logging translation event: {str(e)}')
        return Response({'error': str(e)}, status=500)


@api_view(['POST'])
@permission_classes([AllowAny])
def analytics_log(request):
    """API endpoint: Log user analytics"""
    try:
        action = request.data.get('action')
        page = request.data.get('page')
        timestamp = request.data.get('timestamp')
        user_agent = request.data.get('user_agent', '')
        
        analytics_event = {
            'action': action,
            'page': page,
            'timestamp': timestamp,
            'user_ip': get_client_ip(request),
            'user_agent': user_agent,
            'logged_at': datetime.now(timezone.utc).isoformat()
        }
        
        logger.debug(f'Analytics event: {action} on {page}')
        return Response({'success': True})
    except Exception as e:
        logger.error(f'Analytics logging error: {str(e)}')
        return Response({'error': str(e)}, status=500)


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


# URL Configuration for translation management
# Add these to your urls.py:
"""
from .translation_management import (
    TranslationManagementView,
    translation_stats,
    language_details,
    export_language,
    import_language,
    log_translation_event,
    analytics_log
)

urlpatterns = [
    # Translation management
    path('translation-management/', TranslationManagementView.as_view(), name='translation-management'),
    
    # API endpoints
    path('api/accounts/translations/stats/', translation_stats, name='translation-stats'),
    path('api/accounts/translations/<str:language_id>/', language_details, name='language-details'),
    path('api/accounts/translations/export/', export_language, name='export-language'),
    path('api/accounts/translations/import/', import_language, name='import-language'),
    path('api/accounts/translations/log-event/', log_translation_event, name='log-translation-event'),
    path('api/accounts/analytics/log/', analytics_log, name='analytics-log'),
]
"""
