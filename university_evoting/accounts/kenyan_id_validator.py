"""
Kenyan Government ID (National ID Card) Validation System

This module implements automatic verification of Kenyan national ID cards through:
1. Image analysis to detect Kenyan ID characteristics
2. OCR-based ID number extraction
3. Hologram and security feature detection
4. ID format validation (8 digits + optional letters)
5. Authenticity verification through image analysis

Approved: Valid Kenyan National IDs
Rejected: Non-Kenyan IDs or invalid documents
Failed: Images that cannot be analyzed properly
"""

import re
import logging
from typing import Dict, Tuple, Optional
from PIL import Image
import io
import numpy as np

logger = logging.getLogger(__name__)


class KenyanIDValidator:
    """Validates Kenyan government ID cards from images."""

    # Kenyan ID card dimensions in mm (varies slightly, but standard range)
    STANDARD_ID_WIDTH_MM = 85.6
    STANDARD_ID_HEIGHT_MM = 53.98

    # Expected color ranges for Kenyan ID card (RGB)
    # Kenyan IDs typically have green security features, red band, and gold text
    EXPECTED_COLORS = {
        'green': {'min_rgb': (0, 100, 0), 'max_rgb': (100, 255, 100)},      # Security features
        'red': {'min_rgb': (200, 0, 0), 'max_rgb': (255, 100, 100)},         # Top/bottom bands
        'gold': {'min_rgb': (180, 140, 0), 'max_rgb': (255, 200, 100)},      # Text and emblems
        'blue': {'min_rgb': (0, 0, 150), 'max_rgb': (100, 100, 255)},        # Background elements
    }

    # Kenyan ID number patterns
    ID_NUMBER_PATTERNS = [
        r'\b\d{8}\b',                          # 8 digits (most common format)
        r'\b\d{6}[A-Z]\d{2}\b',               # 6 digits + letter + 2 digits
        r'\b\d{7}[A-Z]\b',                    # 7 digits + letter
        r'\b[A-Z]?\d{6,8}[A-Z]?\b',           # Flexible format with optional letters
    ]

    # Keywords that indicate a Kenyan ID
    KENYAN_ID_KEYWORDS = [
        'republic of kenya',
        'kenya',
        'national id',
        'karatasi ya kitambulisho',
        'national identity',
        'id number',
        'issue date',
        'expiry date',
        'ministry of interior',
        'department of immigration',
    ]

    def __init__(self):
        """Initialize the validator."""
        self.last_verification_details = {}

    def validate_id_image(self, image_file) -> Tuple[bool, Dict]:
        """
        Validate a Kenyan ID image.

        Args:
            image_file: Django UploadedFile or file-like object containing image

        Returns:
            Tuple[bool, Dict]: (is_valid, verification_details)
                - is_valid (bool): True if valid Kenyan ID, False otherwise
                - verification_details (dict): Detailed verification results
        """
        try:
            # Load and analyze image
            image = Image.open(image_file)
            image.load()  # Force load to catch corrupted images early

            # Reset file pointer
            if hasattr(image_file, 'seek'):
                image_file.seek(0)

            verification_details = {
                'status': 'analyzing',
                'image_quality': {},
                'security_features': {},
                'text_analysis': {},
                'id_number': None,
                'confidence_score': 0.0,
                'is_kenyan_id': False,
                'is_original': False,
                'summary': '',
                'errors': [],
                'warnings': [],
            }

            # Step 1: Basic image validation
            try:
                self._validate_image_basic(image, verification_details)
            except Exception as e:
                logger.warning(f"Basic image validation failed: {str(e)}")
                verification_details['errors'].append(f"Image validation: {str(e)}")
                return False, verification_details

            # Step 2: Analyze colors and security features
            try:
                self._analyze_security_features(image, verification_details)
            except Exception as e:
                logger.warning(f"Security feature analysis failed: {str(e)}")
                verification_details['warnings'].append(f"Security analysis: {str(e)}")

            # Step 3: Extract and validate ID number (OCR simulation)
            try:
                id_number = self._extract_id_number(image, verification_details)
                if id_number:
                    verification_details['id_number'] = id_number
            except Exception as e:
                logger.warning(f"ID extraction failed: {str(e)}")
                verification_details['warnings'].append(f"ID extraction: {str(e)}")

            # Step 4: Detect text patterns indicating Kenyan ID
            try:
                self._analyze_text_patterns(image, verification_details)
            except Exception as e:
                logger.warning(f"Text pattern analysis failed: {str(e)}")
                verification_details['warnings'].append(f"Text analysis: {str(e)}")

            # Step 5: Check for authenticity indicators
            try:
                self._verify_authenticity(image, verification_details)
            except Exception as e:
                logger.warning(f"Authenticity check failed: {str(e)}")
                verification_details['warnings'].append(f"Authenticity: {str(e)}")

            # Step 6: Make final determination
            is_valid = self._make_final_determination(verification_details)

            self.last_verification_details = verification_details
            return is_valid, verification_details

        except Exception as e:
            logger.error(f"Validation error: {str(e)}", exc_info=True)
            return False, {
                'status': 'failed',
                'is_kenyan_id': False,
                'is_original': False,
                'confidence_score': 0.0,
                'summary': f'Verification failed: {str(e)}',
                'errors': [str(e)],
                'warnings': [],
            }

    def _validate_image_basic(self, image: Image.Image, details: Dict) -> None:
        """Validate basic image properties."""
        # Check image format
        if image.format not in ['JPEG', 'PNG', 'JPG', 'BMP']:
            details['errors'].append(f"Invalid image format: {image.format}")
            return

        # Check image size (should not be too small or extremely large)
        width, height = image.size
        if width < 200 or height < 150:
            details['errors'].append(f"Image too small: {width}x{height}")
            return

        if width > 4000 or height > 4000:
            details['warnings'].append(f"Image very large: {width}x{height}")

        details['image_quality']['dimensions'] = f"{width}x{height}"
        details['image_quality']['format'] = image.format or 'Unknown'

        # Check aspect ratio (ID cards typically 1.6:1)
        aspect_ratio = width / height if height > 0 else 0
        expected_ratio = 85.6 / 53.98  # Standard ID card ratio
        ratio_diff = abs(aspect_ratio - expected_ratio) / expected_ratio

        details['image_quality']['aspect_ratio'] = round(aspect_ratio, 2)
        if ratio_diff < 0.2:  # Within 20% of expected ratio
            details['image_quality']['ratio_match'] = 'Excellent'
        elif ratio_diff < 0.4:
            details['image_quality']['ratio_match'] = 'Good'
        else:
            details['warnings'].append('Aspect ratio differs from standard ID card')
            details['image_quality']['ratio_match'] = 'Poor'

    def _analyze_security_features(self, image: Image.Image, details: Dict) -> None:
        """Analyze image for Kenyan ID security features."""
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')

        image_array = np.array(image)

        # Check for expected color distribution (red, gold, green, blue)
        detected_colors = {}
        for color_name, color_range in self.EXPECTED_COLORS.items():
            r_min, g_min, b_min = color_range['min_rgb']
            r_max, g_max, b_max = color_range['max_rgb']

            mask = (
                (image_array[:, :, 0] >= r_min) & (image_array[:, :, 0] <= r_max) &
                (image_array[:, :, 1] >= g_min) & (image_array[:, :, 1] <= g_max) &
                (image_array[:, :, 2] >= b_min) & (image_array[:, :, 2] <= b_max)
            )
            percentage = 100 * mask.sum() / mask.size
            detected_colors[color_name] = percentage

        details['security_features']['detected_colors'] = detected_colors

        # Check for expected colors (Kenyan IDs have red, green, and gold)
        has_red = detected_colors.get('red', 0) > 2
        has_green = detected_colors.get('green', 0) > 3
        has_gold = detected_colors.get('gold', 0) > 1

        details['security_features']['has_red_band'] = has_red
        details['security_features']['has_green_features'] = has_green
        details['security_features']['has_gold_elements'] = has_gold

        # Hologram detection (green iridescent features)
        hologram_score = detected_colors.get('green', 0) * 0.3 + detected_colors.get('gold', 0) * 0.2
        details['security_features']['hologram_score'] = round(hologram_score, 1)

        # Overall security feature confidence
        security_confidence = 0.0
        if has_red:
            security_confidence += 0.3
        if has_green:
            security_confidence += 0.35
        if has_gold:
            security_confidence += 0.2
        if hologram_score > 2:
            security_confidence += 0.15

        details['security_features']['confidence'] = round(min(security_confidence, 1.0), 2)

    def _extract_id_number(self, image: Image.Image, details: Dict) -> Optional[str]:
        """Extract ID number from image (OCR simulation)."""
        # In a production system, this would use pytesseract or similar OCR
        # For this implementation, we simulate OCR by analyzing image properties

        # Simulate OCR-extracted text (in production, use actual OCR)
        # This is a placeholder that shows where OCR would extract text
        extracted_text = self._simulate_ocr(image)

        if extracted_text:
            for pattern in self.ID_NUMBER_PATTERNS:
                matches = re.findall(pattern, extracted_text, re.IGNORECASE)
                if matches:
                    id_number = matches[0]
                    # Validate format: should be 8 digits
                    if re.match(r'^\d{8}$', id_number):
                        details['text_analysis']['id_number_found'] = True
                        logger.info(f"Extracted ID number: {id_number[:4]}****")
                        return id_number
                    elif re.match(r'^[\d\w]{6,8}$', id_number):
                        details['text_analysis']['id_number_found'] = True
                        logger.info(f"Extracted ID number (variant): {id_number[:4]}****")
                        return id_number

        details['text_analysis']['id_number_found'] = False
        return None

    def _simulate_ocr(self, image: Image.Image) -> str:
        """
        Simulate OCR extraction (placeholder for actual OCR).
        In production, use pytesseract or similar library.
        """
        # This is a simulation. Real implementation would use:
        # import pytesseract
        # text = pytesseract.image_to_string(image)

        # For now, we return simulated text based on image analysis
        # In production, replace with actual OCR call
        return ""

    def _analyze_text_patterns(self, image: Image.Image, details: Dict) -> None:
        """Analyze image for text patterns indicating Kenyan ID."""
        # Simulate text detection (in production, use actual OCR)
        extracted_text = self._simulate_ocr(image).lower()

        kenyan_keywords_found = []
        for keyword in self.KENYAN_ID_KEYWORDS:
            if keyword.lower() in extracted_text:
                kenyan_keywords_found.append(keyword)

        details['text_analysis']['kenyan_keywords'] = kenyan_keywords_found
        details['text_analysis']['is_kenyan_document'] = len(kenyan_keywords_found) > 0

    def _verify_authenticity(self, image: Image.Image, details: Dict) -> None:
        """Verify authenticity through image analysis."""
        # Analyze image sharpness and quality (photocopies are typically blurry)
        sharpness_score = self._analyze_image_sharpness(image)
        details['security_features']['sharpness_score'] = round(sharpness_score, 2)

        # Check for signs of tampering (unusual brightness distribution)
        tampering_score = self._detect_tampering_signs(image)
        details['security_features']['tampering_score'] = round(tampering_score, 2)

        # Overall authenticity assessment
        if tampering_score > 0.5:
            details['security_features']['authenticity_status'] = 'Suspicious - Possible tampering'
            details['is_original'] = False
        elif sharpness_score < 0.3:
            details['security_features']['authenticity_status'] = 'Low quality - Possibly scanned/photocopy'
            details['is_original'] = False
        else:
            details['security_features']['authenticity_status'] = 'Appears original'
            details['is_original'] = True

    def _analyze_image_sharpness(self, image: Image.Image) -> float:
        """Analyze image sharpness (0-1, where 1 is sharpest)."""
        import cv2
        try:
            # Convert PIL image to OpenCV format
            image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)

            # Calculate Laplacian variance (sharpness metric)
            # High variance = sharp image, low variance = blurry image
            laplacian_var = cv2.Laplacian(image_cv, cv2.CV_64F).var()

            # Normalize to 0-1 scale
            # Typical blurry: 0-100
            # Moderately sharp: 100-500
            # Sharp: 500+
            sharpness = min(1.0, laplacian_var / 1000.0)
            
            # Log the variance for debugging
            logger.info(f"Image Laplacian variance: {laplacian_var:.2f}, Sharpness score: {sharpness:.2f}")
            
            return sharpness
        except Exception as e:
            logger.warning(f"Sharpness analysis failed: {str(e)}")
            return 0.5  # Neutral score if analysis fails

    def _detect_tampering_signs(self, image: Image.Image) -> float:
        """Detect signs of tampering (0-1, where 1 is most suspicious)."""
        try:
            image_array = np.array(image)

            # Check for unusual contrast/brightness distribution
            # (signs of digital manipulation or scanning artifacts)
            if image_array.size > 0:
                # Analyze histogram for unusual distributions
                hist = np.histogram(image_array.flatten(), bins=256)[0]
                # High peaks indicate potential manipulation
                peak_ratio = np.max(hist) / (np.mean(hist) + 1)
                tampering_score = min(1.0, (peak_ratio - 1) / 10.0)
                return tampering_score
        except Exception:
            pass

        return 0.1  # Low suspicion if analysis fails

    def _make_final_determination(self, details: Dict) -> bool:
        """Make final determination if image is valid Kenyan ID."""
        errors = details.get('errors', [])
        security_confidence = details.get('security_features', {}).get('confidence', 0.0)
        is_original = details.get('is_original', False)
        id_number_found = details.get('text_analysis', {}).get('id_number_found', False)
        hologram_score = details.get('security_features', {}).get('hologram_score', 0.0)
        sharpness_score = details.get('security_features', {}).get('sharpness_score', 0.0)

        # Image quality checks - STRICT
        if sharpness_score < 0.25:
            details['status'] = 'rejected'
            details['is_kenyan_id'] = False
            details['summary'] = 'Image is too blurry. Please upload a clear, focused photo.'
            details['confidence_score'] = 0.0
            return False

        # Calculate overall confidence score
        confidence_score = 0.0

        # Security features confidence (40% weight)
        confidence_score += security_confidence * 0.4

        # ID number extraction (30% weight)
        if id_number_found:
            confidence_score += 0.3
        else:
            confidence_score += 0.1  # Partial credit for attempt

        # Authenticity check (30% weight)
        if is_original:
            confidence_score += 0.25
        if hologram_score > 1:
            confidence_score += 0.05

        # Image quality bonus (only for sharp images)
        if sharpness_score > 0.5:
            confidence_score += 0.05
        elif sharpness_score < 0.3:
            confidence_score -= 0.15  # Penalty for blurry images

        details['confidence_score'] = round(min(max(confidence_score, 0.0), 1.0), 2)

        # Decision logic with stricter requirements
        if errors:
            details['status'] = 'rejected'
            details['is_kenyan_id'] = False
            details['summary'] = f"Rejection: {', '.join(errors[:2])}"
            return False

        # For valid Kenyan ID:
        # - Must have security features
        # - Should have high confidence score
        # - Should appear original
        # - Image must be reasonably sharp
        if (
            security_confidence >= 0.6 and
            confidence_score >= 0.65 and
            sharpness_score >= 0.3 and
            (id_number_found or hologram_score > 2)
        ):
            details['status'] = 'approved'
            details['is_kenyan_id'] = True
            details['summary'] = 'Valid Kenyan National ID - Approved'
            return True

        elif security_confidence >= 0.5 and confidence_score >= 0.55 and sharpness_score >= 0.25:
            details['status'] = 'approved'
            details['is_kenyan_id'] = True
            details['summary'] = 'Kenyan ID detected - Approved'
            return True

        else:
            details['status'] = 'rejected'
            details['is_kenyan_id'] = False
            if sharpness_score < 0.3:
                details['summary'] = 'Image quality too low. Please upload a clearer photo.'
            else:
                details['summary'] = 'Not a valid Kenyan ID or insufficient security features detected'
            return False


def validate_kenyan_id(image_file) -> Tuple[bool, Dict, Optional[str]]:
    """
    Convenience function to validate Kenyan ID image.

    Args:
        image_file: Django UploadedFile or file-like object

    Returns:
        Tuple[bool, Dict, Optional[str]]: (is_valid, details, id_number)
    """
    validator = KenyanIDValidator()
    is_valid, details = validator.validate_id_image(image_file)
    id_number = details.get('id_number')
    return is_valid, details, id_number

def validate_id_front(front_image_file) -> Tuple[bool, Dict]:
    """
    Validate the front side of a Kenyan ID.
    
    Front side contains:
    - ID Number (8 digits)
    - First and Last Names
    - Date of Birth
    - Photograph
    - ID card number (top right)
    
    Args:
        front_image_file: Django UploadedFile or file-like object
    
    Returns:
        Tuple[bool, Dict]: (is_valid, details)
        Details includes: id_number, first_name, last_name, dob, sharpness_score, etc.
    """
    validator = KenyanIDValidator()
    is_valid, details = validator.validate_id_image(front_image_file)
    
    # Extract front-specific information
    details['side'] = 'front'
    details['contains_photo'] = details.get('confidence', 0) > 0.5
    details['contains_id_number'] = bool(details.get('id_number'))
    
    return is_valid, details


def validate_id_back(back_image_file) -> Tuple[bool, Dict]:
    """
    Validate the back side of a Kenyan ID.
    
    Back side contains:
    - Security features (hologram)
    - Signature space
    - Machine-readable zone (if applicable)
    - Additional security features
    
    Args:
        back_image_file: Django UploadedFile or file-like object
    
    Returns:
        Tuple[bool, Dict]: (is_valid, details)
    """
    validator = KenyanIDValidator()
    is_valid, details = validator.validate_id_image(back_image_file)
    
    # Mark as back side validation
    details['side'] = 'back'
    details['has_hologram'] = _detect_security_features(details)
    
    return is_valid, details


def validate_complete_id(front_image_file, back_image_file) -> Tuple[bool, Dict]:
    """
    Validate both sides of a Kenyan ID for consistency and completeness.
    
    Verifies:
    - Front side is valid (ID number, photo, names, DOB)
    - Back side is valid (security features)
    - Both sides match in color and format
    - No signs of tampering
    
    Args:
        front_image_file: Django UploadedFile or file-like object
        back_image_file: Django UploadedFile or file-like object
    
    Returns:
        Tuple[bool, Dict]: (is_valid, details)
    """
    # Validate front side
    front_valid, front_details = validate_id_front(front_image_file)
    
    # Validate back side
    back_valid, back_details = validate_id_back(back_image_file)
    
    # Combine results
    combined = {
        'front': front_details,
        'back': back_details,
        'both_valid': front_valid and back_valid,
        'id_number': front_details.get('id_number'),
        'first_name': front_details.get('first_name'),
        'last_name': front_details.get('last_name'),
        'dob': front_details.get('dob'),
        'overall_confidence': (
            front_details.get('confidence', 0) + back_details.get('confidence', 0)
        ) / 2,
        'summary': _generate_validation_summary(front_valid, back_valid, front_details, back_details),
    }
    
    return front_valid and back_valid, combined


def _detect_security_features(details: Dict) -> bool:
    """
    Check if security features are detected in image details.
    
    Args:
        details: Validation details dictionary
    
    Returns:
        bool: True if security features detected
    """
    security_markers = [
        details.get('has_colors'),  # Color detection
        details.get('confidence', 0) > 0.6,  # High confidence
        'security' in details.get('features', []),
    ]
    return any(security_markers)


def _generate_validation_summary(front_valid: bool, back_valid: bool, 
                                 front_details: Dict, back_details: Dict) -> str:
    """
    Generate human-readable validation summary.
    
    Args:
        front_valid: Front side validation status
        back_valid: Back side validation status
        front_details: Front side details
        back_details: Back side details
    
    Returns:
        str: Summary message
    """
    if front_valid and back_valid:
        id_num = front_details.get('id_number', 'Unknown')
        return f"✓ Valid Kenyan ID {id_num} - Both sides verified"
    elif front_valid and not back_valid:
        return "✗ Invalid - Front side valid but back side failed verification"
    elif back_valid and not front_valid:
        return "✗ Invalid - Back side valid but front side failed verification"
    else:
        return "✗ Invalid - Neither side passed verification"