"""
Kenyan phone number validation and formatting utility.
Handles phone number validation, formatting, and normalization.
"""
import re
from django.core.exceptions import ValidationError


class KenyanPhoneValidator:
    """Validator for Kenyan phone numbers."""
    
    # Kenyan prefixes (starting with +254 or 0, followed by valid network codes)
    KENYAN_PREFIXES = {
        # Safaricom
        '254722': 'Safaricom',
        '254723': 'Safaricom',
        '254724': 'Safaricom',
        '254725': 'Safaricom',
        '254726': 'Safaricom',
        '254727': 'Safaricom',
        '254728': 'Safaricom',
        '254729': 'Safaricom',
        '0722': 'Safaricom',
        '0723': 'Safaricom',
        '0724': 'Safaricom',
        '0725': 'Safaricom',
        '0726': 'Safaricom',
        '0727': 'Safaricom',
        '0728': 'Safaricom',
        '0729': 'Safaricom',
        # Airtel
        '254701': 'Airtel',
        '254702': 'Airtel',
        '254703': 'Airtel',
        '254704': 'Airtel',
        '254705': 'Airtel',
        '254706': 'Airtel',
        '254707': 'Airtel',
        '254708': 'Airtel',
        '254709': 'Airtel',
        '0701': 'Airtel',
        '0702': 'Airtel',
        '0703': 'Airtel',
        '0704': 'Airtel',
        '0705': 'Airtel',
        '0706': 'Airtel',
        '0707': 'Airtel',
        '0708': 'Airtel',
        '0709': 'Airtel',
        # Vodafone (Jio)
        '254740': 'Vodafone',
        '254741': 'Vodafone',
        '254742': 'Vodafone',
        '254743': 'Vodafone',
        '254744': 'Vodafone',
        '254745': 'Vodafone',
        '254746': 'Vodafone',
        '254747': 'Vodafone',
        '254748': 'Vodafone',
        '254749': 'Vodafone',
        '0740': 'Vodafone',
        '0741': 'Vodafone',
        '0742': 'Vodafone',
        '0743': 'Vodafone',
        '0744': 'Vodafone',
        '0745': 'Vodafone',
        '0746': 'Vodafone',
        '0747': 'Vodafone',
        '0748': 'Vodafone',
        '0749': 'Vodafone',
        # Equity Bank (ECOS)
        '254790': 'Equity',
        '254791': 'Equity',
        '0790': 'Equity',
        '0791': 'Equity',
        # Telkom
        '254770': 'Telkom',
        '254771': 'Telkom',
        '254772': 'Telkom',
        '254773': 'Telkom',
        '254774': 'Telkom',
        '254775': 'Telkom',
        '254776': 'Telkom',
        '254777': 'Telkom',
        '254778': 'Telkom',
        '254779': 'Telkom',
        '0770': 'Telkom',
        '0771': 'Telkom',
        '0772': 'Telkom',
        '0773': 'Telkom',
        '0774': 'Telkom',
        '0775': 'Telkom',
        '0776': 'Telkom',
        '0777': 'Telkom',
        '0778': 'Telkom',
        '0779': 'Telkom',
    }
    
    @staticmethod
    def clean_phone_number(phone_number):
        """Clean and normalize phone number.
        
        Args:
            phone_number (str): Raw phone number input
            
        Returns:
            str: Cleaned phone number in E.164 format (+254XXXXXXXXX)
            
        Raises:
            ValidationError: If phone number is invalid
        """
        if not phone_number:
            raise ValidationError('Phone number is required.')
        
        # Remove spaces, hyphens, parentheses
        cleaned = re.sub(r'[\s\-\(\)\.]+', '', str(phone_number).strip())
        
        # Check if starts with +254
        if cleaned.startswith('+254'):
            # Ensure it's 13 digits total (+254 + 9 digits)
            if len(cleaned) != 13:
                raise ValidationError(
                    'Invalid phone number format. Expected +254 followed by 9 digits.'
                )
            return cleaned
        
        # Check if starts with 254 (without +)
        if cleaned.startswith('254'):
            # Ensure it's 12 digits total (254 + 9 digits)
            if len(cleaned) != 12:
                raise ValidationError(
                    'Invalid phone number format. Expected 254 followed by 9 digits.'
                )
            return '+' + cleaned
        
        # Check if starts with 0 (local format)
        if cleaned.startswith('0'):
            # Ensure it's 10 digits total (0 + 9 digits)
            if len(cleaned) != 10:
                raise ValidationError(
                    'Invalid phone number format. Expected 10 digits in local format (0XXXXXXXXX).'
                )
            # Convert to E.164 format
            return '+254' + cleaned[1:]
        
        raise ValidationError(
            'Invalid phone number format. Must start with +254, 254, or 0.'
        )
    
    @staticmethod
    def is_kenyan_number(phone_number):
        """Check if phone number is from a known Kenyan network.
        
        Args:
            phone_number (str): Phone number in E.164 format
            
        Returns:
            bool: True if Kenyan number, False otherwise
        """
        # Clean first
        try:
            cleaned = KenyanPhoneValidator.clean_phone_number(phone_number)
        except ValidationError:
            return False
        
        # Check against known Kenyan prefixes
        for prefix in KenyanPhoneValidator.KENYAN_PREFIXES.keys():
            if cleaned.startswith(prefix) or cleaned.startswith('+' + prefix):
                return True
        
        return False
    
    @staticmethod
    def validate_kenyan_phone(phone_number):
        """Validate that phone number is valid Kenyan format.
        
        Args:
            phone_number (str): Raw phone number input
            
        Returns:
            str: Validated phone number in E.164 format
            
        Raises:
            ValidationError: If not a valid Kenyan number
        """
        # Clean the number
        cleaned = KenyanPhoneValidator.clean_phone_number(phone_number)
        
        # Check if it's Kenyan
        if not KenyanPhoneValidator.is_kenyan_number(cleaned):
            raise ValidationError(
                'This phone number does not belong to a known Kenyan network provider. '
                'Please ensure you are using a Kenyan phone number (Safaricom, Airtel, '
                'Vodafone, Telkom, Equity, etc.)'
            )
        
        return cleaned
    
    @staticmethod
    def get_network_name(phone_number):
        """Get the network provider for a Kenyan phone number.
        
        Args:
            phone_number (str): Phone number in E.164 format or local format
            
        Returns:
            str: Network provider name or 'Unknown'
        """
        try:
            cleaned = KenyanPhoneValidator.clean_phone_number(phone_number)
        except ValidationError:
            return 'Unknown'
        
        # Check prefixes
        for prefix, network in KenyanPhoneValidator.KENYAN_PREFIXES.items():
            if cleaned.startswith('+' + prefix) or cleaned.startswith(prefix):
                return network
        
        return 'Unknown'
    
    @staticmethod
    def format_for_display(phone_number):
        """Format phone number for display (0XXXXXXXXX format).
        
        Args:
            phone_number (str): Phone number in any format
            
        Returns:
            str: Phone number in local format (0XXXXXXXXX)
        """
        try:
            cleaned = KenyanPhoneValidator.clean_phone_number(phone_number)
        except ValidationError:
            return phone_number
        
        # Remove +254 and add 0
        if cleaned.startswith('+254'):
            return '0' + cleaned[4:]
        
        return cleaned
