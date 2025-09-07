"""
Input validation and error handling for lease analysis.
"""
from typing import Dict, Union, Optional, List, Tuple
from datetime import date
import os
from pathlib import Path
import re

class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass

def validate_required_fields(data: Dict[str, any], required_fields: List[str]) -> List[str]:
    """
    Validate that all required fields are present and not empty.
    
    Args:
        data: Dictionary of input data
        required_fields: List of required field names
        
    Returns:
        List of error messages, empty if all valid
    """
    errors = []
    for field in required_fields:
        if field not in data or data[field] is None:
            errors.append(f"{field} is required")
        elif isinstance(data[field], (str, list)) and not data[field]:
            errors.append(f"{field} cannot be empty")
    return errors

def validate_numeric_range(
    value: Union[int, float],
    field_name: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    required: bool = True,
    allow_zero: bool = False
) -> List[str]:
    """
    Validate a numeric value within specified range.
    
    Args:
        value: The numeric value to validate
        field_name: Name of the field for error messages
        min_value: Minimum allowed value
        max_value: Maximum allowed value
        required: Whether the field is required
        allow_zero: Whether zero is allowed even if required=True
        
    Returns:
        List of error messages, empty if valid
    """
    errors = []
    
    try:
        if value is None:
            if required:
                errors.append(f"{field_name} is required")
            return errors
            
        num_value = float(value)
        
        if not allow_zero and num_value == 0 and required:
            errors.append(f"{field_name} must be non-zero")
            
        if min_value is not None and num_value < min_value:
            errors.append(f"{field_name} must be at least {min_value:,}")
            
        if max_value is not None and num_value > max_value:
            errors.append(f"{field_name} must be no more than {max_value:,}")
            
    except (ValueError, TypeError):
        errors.append(f"{field_name} must be a valid number")
        
    return errors

def validate_date_range(
    value: date,
    field_name: str,
    min_date: Optional[date] = None,
    max_date: Optional[date] = None,
    required: bool = True
) -> List[str]:
    """
    Validate a date within specified range.
    
    Args:
        value: The date to validate
        field_name: Name of the field for error messages
        min_date: Earliest allowed date
        max_date: Latest allowed date
        required: Whether the field is required
        
    Returns:
        List of error messages, empty if valid
    """
    errors = []
    
    if value is None:
        if required:
            errors.append(f"{field_name} is required")
        return errors
        
    if min_date and value < min_date:
        errors.append(f"{field_name} must be on or after {min_date:%m/%d/%Y}")
        
    if max_date and value > max_date:
        errors.append(f"{field_name} must be on or before {max_date:%m/%d/%Y}")
        
    return errors

def validate_lease_inputs(data: Dict[str, any]) -> List[str]:
    """
    Validate all lease analysis inputs.
    
    Args:
        data: Dictionary containing lease parameters
        
    Returns:
        List of error messages, empty if all valid
    """
    errors = []
    
    # Required fields
    required = ["name", "term_mos", "start_date", "sqft", "base", "lease_type"]
    errors.extend(validate_required_fields(data, required))
    
    # Numeric validations
    if "term_mos" in data:
        errors.extend(validate_numeric_range(
            data["term_mos"], "Lease Term",
            min_value=1, max_value=600,
            allow_zero=False  # Prevent double-counting zero validation
        ))
        
    if "sqft" in data:
        errors.extend(validate_numeric_range(
            data["sqft"], "Square Footage",
            min_value=1, max_value=10_000_000
        ))
        
    if "base" in data:
        errors.extend(validate_numeric_range(
            data["base"], "Base Rent",
            min_value=0, max_value=1000
        ))
        
    if "opex" in data:
        errors.extend(validate_numeric_range(
            data["opex"], "Operating Expenses",
            min_value=0, max_value=100,
            required=False
        ))
        
    if "opexinc" in data:
        errors.extend(validate_numeric_range(
            data["opexinc"], "OPEX Increase",
            min_value=0, max_value=100,
            required=False
        ))
        
    if "park_cost" in data:
        errors.extend(validate_numeric_range(
            data["park_cost"], "Parking Cost",
            min_value=0, max_value=2000,
            required=False
        ))
        
    if "park_spaces" in data:
        errors.extend(validate_numeric_range(
            data["park_spaces"], "Parking Spaces",
            min_value=0, max_value=10000,
            required=False,
            allow_zero=True
        ))
        
    if "ti" in data:
        errors.extend(validate_numeric_range(
            data["ti"], "TI Allowance",
            min_value=0, max_value=500,
            required=False
        ))
        
    if "move_exp" in data:
        errors.extend(validate_numeric_range(
            data["move_exp"], "Moving Expense",
            min_value=0, max_value=100,
            required=False
        ))
        
    if "disc" in data:
        errors.extend(validate_numeric_range(
            data["disc"], "Discount Rate",
            min_value=0, max_value=100,
            required=False
        ))
        
    # Date validation
    if "start_date" in data:
        errors.extend(validate_date_range(
            data["start_date"], "Start Date",
            min_date=date.today()
        ))
        
    # Lease type validation
    if "lease_type" in data:
        valid_types = ["Full Service (Gross)", "Triple Net (NNN)"]
        if data["lease_type"] not in valid_types:
            errors.append(f"Lease type must be one of: {', '.join(valid_types)}")
            
    return errors

def validate_export_path(path: Union[str, Path], file_type: str) -> Tuple[Path, List[str]]:
    """
    Validate and normalize an export file path.
    
    Args:
        path: The file path to validate
        file_type: Expected file type (e.g., 'excel', 'pdf')
        
    Returns:
        Tuple of (normalized Path object, list of error messages)
    """
    errors = []
    
    # Convert to Path object
    try:
        path_obj = Path(path)
    except Exception as e:
        errors.append(f"Invalid path: {str(e)}")
        return Path(), errors
        
    # Check file type
    expected_extensions = {
        'excel': ['.xlsx', '.xls'],
        'pdf': ['.pdf']
    }
    
    if file_type in expected_extensions:
        if path_obj.suffix.lower() not in expected_extensions[file_type]:
            errors.append(f"File must have extension: {' or '.join(expected_extensions[file_type])}")
            
    # Ensure directory exists
    try:
        path_obj.parent.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        errors.append(f"Cannot create directory: {str(e)}")
        
    # Check write permissions
    try:
        if path_obj.exists() and not os.access(str(path_obj), os.W_OK):
            errors.append("File exists but is not writable")
    except Exception as e:
        errors.append(f"Cannot check file permissions: {str(e)}")
        
    # Sanitize filename
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', path_obj.name)
    if safe_name != path_obj.name:
        path_obj = path_obj.parent / safe_name
        
    return path_obj, errors
