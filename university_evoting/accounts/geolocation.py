"""
Geolocation utilities for IP-based access control.

This module provides IP geolocation functionality to detect and block
non-Kenyan IP addresses.
"""

import requests
import logging
from functools import lru_cache
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class GeoLocationService:
    """Service for checking IP geolocation."""

    # Known Kenyan IP ranges (ISP ASNs and CIDR blocks)
    KENYAN_ASNS = {
        37638,  # Safaricom
        37649,  # Airtel Kenya
        37144,  # Jamii Telecom
        30842,  # Kenya Data Networks
        36907,  # Zuku
        37303,  # Wiocc
        37461,  # Liquid Intelligent Technologies
        36915,  # Nairobi Internet Exchange Point
    }

    # Geolocation API endpoints (free services)
    GEO_SERVICES = [
        {
            'name': 'ip-api',
            'url': 'http://ip-api.com/json/{ip}',
            'country_field': 'country',
            'country_code_field': 'countryCode',
        },
        {
            'name': 'ipapi',
            'url': 'https://ipapi.co/{ip}/json/',
            'country_field': 'country_name',
            'country_code_field': 'country_code',
        },
    ]

    KENYAN_COUNTRIES = {
        'Kenya',
        'KE',
        'kenya',
    }

    # Cache duration in seconds (1 hour)
    CACHE_DURATION = 3600

    @staticmethod
    def get_client_ip(request):
        """Extract client IP from request, accounting for proxies."""
        # Check X-Forwarded-For header (for proxies/load balancers)
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    @staticmethod
    def is_local_ip(ip):
        """Check if IP is localhost or private."""
        private_prefixes = ('127.', '192.168.', '10.', '172.1', 'localhost', '::1')
        return any(ip.startswith(prefix) for prefix in private_prefixes) or ip == 'localhost'

    @classmethod
    @lru_cache(maxsize=1000)
    def get_country_from_ip(cls, ip):
        """
        Get country information from IP address using geolocation API.
        
        Returns:
            dict: {
                'country': Country name,
                'country_code': 2-letter country code,
                'asn': Autonomous System Number,
                'isp': ISP name,
                'latitude': latitude,
                'longitude': longitude,
            }
        """
        # Check cache first
        cache_key = f'geoip_{ip}'
        cached = cache.get(cache_key)
        if cached:
            return cached

        # Skip geolocation for local IPs
        if cls.is_local_ip(ip):
            result = {
                'country': 'Local',
                'country_code': 'LOCAL',
                'asn': None,
                'isp': 'localhost',
                'latitude': None,
                'longitude': None,
                'is_local': True,
            }
            cache.set(cache_key, result, cls.CACHE_DURATION)
            return result

        # Try each geolocation service
        for service in cls.GEO_SERVICES:
            try:
                url = service['url'].format(ip=ip)
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                data = response.json()

                # Parse response based on service
                if service['name'] == 'ip-api':
                    if data.get('status') != 'success':
                        continue
                    result = {
                        'country': data.get('country', 'Unknown'),
                        'country_code': data.get('countryCode', '').upper(),
                        'asn': data.get('as', '').split()[0] if data.get('as') else None,
                        'isp': data.get('isp', 'Unknown'),
                        'latitude': data.get('lat'),
                        'longitude': data.get('lon'),
                        'is_local': False,
                    }
                elif service['name'] == 'ipapi':
                    result = {
                        'country': data.get('country_name', 'Unknown'),
                        'country_code': data.get('country_code', '').upper(),
                        'asn': data.get('asn', '').replace('AS', '') if data.get('asn') else None,
                        'isp': data.get('org', 'Unknown'),
                        'latitude': data.get('latitude'),
                        'longitude': data.get('longitude'),
                        'is_local': False,
                    }
                else:
                    continue

                # Cache the result
                cache.set(cache_key, result, cls.CACHE_DURATION)
                logger.info(f"Geolocation lookup for {ip}: {result['country']} ({result['country_code']})")
                return result

            except requests.exceptions.RequestException as e:
                logger.warning(f"Geolocation service {service['name']} failed for {ip}: {str(e)}")
                continue
            except Exception as e:
                logger.error(f"Error parsing geolocation response from {service['name']}: {str(e)}")
                continue

        # If all services fail, return unknown
        logger.warning(f"All geolocation services failed for {ip}")
        result = {
            'country': 'Unknown',
            'country_code': 'UNKNOWN',
            'asn': None,
            'isp': 'Unknown',
            'latitude': None,
            'longitude': None,
            'is_local': False,
        }
        cache.set(cache_key, result, cls.CACHE_DURATION)
        return result

    @classmethod
    def is_kenyan_ip(cls, ip):
        """
        Check if IP address is from Kenya.
        
        Returns:
            bool: True if IP is from Kenya, False otherwise
        """
        # Allow local/development IPs
        if cls.is_local_ip(ip):
            return True

        geo_info = cls.get_country_from_ip(ip)
        
        # Check against known Kenyan countries
        country = geo_info.get('country', '')
        country_code = geo_info.get('country_code', '')
        
        is_kenyan = (
            country in cls.KENYAN_COUNTRIES or
            country_code in cls.KENYAN_COUNTRIES
        )

        if not is_kenyan:
            logger.warning(
                f"Non-Kenyan IP detected: {ip} | Country: {country} ({country_code})"
            )
        
        return is_kenyan

    @classmethod
    def get_location_details(cls, ip):
        """Get detailed location information for display."""
        geo_info = cls.get_country_from_ip(ip)
        return {
            'ip': ip,
            'country': geo_info.get('country', 'Unknown'),
            'country_code': geo_info.get('country_code', 'UNKNOWN'),
            'isp': geo_info.get('isp', 'Unknown'),
            'latitude': geo_info.get('latitude'),
            'longitude': geo_info.get('longitude'),
            'is_local': geo_info.get('is_local', False),
        }


def is_ip_blocked(request):
    """
    Utility function to check if request IP is blocked (non-Kenyan).
    
    Args:
        request: Django HttpRequest object
        
    Returns:
        bool: True if IP should be blocked, False otherwise
    """
    # Check if IP blocking is enabled in settings
    ip_blocking_enabled = getattr(settings, 'IP_BLOCKING_ENABLED', True)
    if not ip_blocking_enabled:
        return False

    ip = GeoLocationService.get_client_ip(request)
    # Also allow explicit BlockedIP table entries to force blocking
    try:
        from .models import BlockedIP
        if BlockedIP.objects.filter(ip_address=ip).exists():
            return True
    except Exception:
        # If the model isn't available or DB access fails, ignore and fallback to geo check
        pass

    return not GeoLocationService.is_kenyan_ip(ip)


def get_blocked_ip_context(request):
    """
    Get context data for IP blocked page.
    
    Args:
        request: Django HttpRequest object
        
    Returns:
        dict: Context for rendering IP blocked page
    """
    ip = GeoLocationService.get_client_ip(request)
    location = GeoLocationService.get_location_details(ip)
    
    return {
        'ip_address': location['ip'],
        'country': location['country'],
        'isp': location['isp'],
        'blocked_reason': f"Access restricted to Kenya. Your location: {location['country']}",
        'blocking_date': None,  # Set by view
        'block_status': 'permanent',
        'remaining_time': 'Permanent block - Contact support to appeal',
    }
