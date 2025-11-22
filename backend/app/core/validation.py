"""
Numeric Validation Layer
Prevents LLM hallucination by validating all numbers in responses
"""
import re
from typing import List, Set, Optional, Tuple, Dict
from app.core.trace import TraceContext


class NumericValidator:
    """
    Validates that all numbers in LLM output come from TraceContext
    
    CEO Safety Guarantee:
    - Extracts all numbers from LLM response
    - Verifies each number exists in TraceContext
    - Rejects response if fabricated numbers detected
    """
    
    # Multipliers for abbreviated numbers
    MULTIPLIERS = {
        'K': 1_000,
        'M': 1_000_000,
        'B': 1_000_000_000,
        'T': 1_000_000_000_000
    }
    
    @staticmethod
    def extract_numbers_from_text(text: str) -> Dict[float, str]:
        """
        Extract all numeric values from text with context
        
        Args:
            text: Text to extract numbers from
        
        Returns:
            Dict mapping float value to original text representation
        """
        numbers = {}
        
        # Pattern for currencies with abbreviations: $2.5M, $123K
        currency_abbrev_pattern = r'\$\s*[\d,]+\.?\d*\s*[KMBT]'
        for match in re.finditer(currency_abbrev_pattern, text, re.IGNORECASE):
            matched_text = match.group()
            # Extract number and multiplier
            num_match = re.search(r'[\d,]+\.?\d*', matched_text)
            mult_match = re.search(r'[KMBT]', matched_text, re.IGNORECASE)
            
            if num_match and mult_match:
                base_num = float(num_match.group().replace(',', ''))
                multiplier = NumericValidator.MULTIPLIERS[mult_match.group().upper()]
                numbers[base_num * multiplier] = matched_text
        
        # Pattern for plain currencies: $1,234.56
        currency_pattern = r'\$\s*[\d,]+\.?\d*'
        for match in re.finditer(currency_pattern, text):
            matched_text = match.group()
            cleaned = matched_text.replace('$', '').replace(',', '').strip()
            try:
                numbers[float(cleaned)] = matched_text
            except ValueError:
                continue
        
        # Pattern for percentages: 12.5%, +23.4%
        percentage_pattern = r'[+-]?\s*[\d,]+\.?\d*\s*%'
        for match in re.finditer(percentage_pattern, text):
            matched_text = match.group()
            cleaned = matched_text.replace('%', '').replace(',', '').replace('+', '').strip()
            try:
                # Store as percentage value (not decimal)
                numbers[float(cleaned)] = matched_text
            except ValueError:
                continue
        
        # Pattern for plain numbers: 1,234.56
        plain_pattern = r'(?<!\w)(?<!\$)[\d,]+\.?\d*(?!\w)(?!%)'
        for match in re.finditer(plain_pattern, text):
            matched_text = match.group()
            cleaned = matched_text.replace(',', '').strip()
            try:
                numbers[float(cleaned)] = matched_text
            except ValueError:
                continue
        
        return numbers
    
    @staticmethod
    def get_allowed_numbers(trace: TraceContext) -> Set[float]:
        """
        Get all numbers that are allowed to appear in response
        
        Args:
            trace: TraceContext containing all source numbers
        
        Returns:
            Set of allowed float values (including variants)
        """
        allowed = set()
        
        # Add all numeric values from trace with formatting variants
        for nv in trace.numeric_values:
            # Add exact value
            allowed.add(nv.value)
            
            # Add rounded versions (0, 1, 2 decimals)
            allowed.add(round(nv.value, 0))
            allowed.add(round(nv.value, 1))
            allowed.add(round(nv.value, 2))
            
            # Add abbreviated versions (K, M, B)
            if abs(nv.value) >= 1000:
                allowed.add(round(nv.value / 1_000, 1))  # 2.5 (K)
                allowed.add(round(nv.value / 1_000, 2))
            if abs(nv.value) >= 1_000_000:
                allowed.add(round(nv.value / 1_000_000, 1))  # 2.5 (M)
                allowed.add(round(nv.value / 1_000_000, 2))
            if abs(nv.value) >= 1_000_000_000:
                allowed.add(round(nv.value / 1_000_000_000, 1))  # 2.5 (B)
                allowed.add(round(nv.value / 1_000_000_000, 2))
        
        # ONLY add percentage changes if explicitly marked in trace
        # Look for values labeled as "change", "variance", "growth", etc.
        for nv in trace.numeric_values:
            if any(keyword in nv.label.lower() for keyword in ['change', 'variance', 'growth', 'decline', 'percent']):
                # This is already a percentage, add it
                allowed.add(abs(nv.value))
                allowed.add(round(abs(nv.value), 0))
                allowed.add(round(abs(nv.value), 1))
                allowed.add(round(abs(nv.value), 2))
        
        return allowed
    
    @staticmethod
    def validate_response(
        llm_response: str,
        trace: TraceContext,
        strict: bool = True
    ) -> Tuple[bool, List[str]]:
        """
        Validate that all numbers in LLM response come from TraceContext
        
        Args:
            llm_response: Text generated by LLM
            trace: TraceContext with source numbers
            strict: If True, reject any fabricated numbers
        
        Returns:
            (is_valid, list_of_violations)
        """
        # Extract numbers from response (returns dict: value -> original text)
        response_numbers = NumericValidator.extract_numbers_from_text(llm_response)
        
        # Get allowed numbers
        allowed_numbers = NumericValidator.get_allowed_numbers(trace)
        
        # Find violations
        violations = []
        for num, original_text in response_numbers.items():
            # Check if number is allowed (with tolerance)
            is_allowed = False
            
            # Try exact match first
            if num in allowed_numbers:
                is_allowed = True
            else:
                # Try with tolerance (for floating point issues)
                for allowed in allowed_numbers:
                    # Absolute tolerance for small numbers, relative for large
                    if abs(num) < 10:
                        if abs(num - allowed) < 0.01:
                            is_allowed = True
                            break
                    else:
                        # 1% relative tolerance
                        relative_diff = abs(num - allowed) / max(abs(num), abs(allowed))
                        if relative_diff < 0.01:
                            is_allowed = True
                            break
            
            if not is_allowed:
                violations.append(f"Fabricated number detected: '{original_text}' (value: {num})")
        
        if strict and violations:
            return False, violations
        
        return True, violations
    
    @staticmethod
    def create_safe_fallback(trace: TraceContext) -> str:
        """
        Create a safe fallback response using only numbers from trace
        
        Args:
            trace: TraceContext with verified numbers
        
        Returns:
            Safe response string
        """
        if not trace.numeric_values:
            return "Data for this query is not available or incomplete in the warehouse."
        
        # Build deterministic response
        parts = []
        for nv in trace.numeric_values:
            value_str = f"{nv.value:,.2f}" if nv.value >= 1000 else f"{nv.value:.2f}"
            parts.append(f"{nv.label}: {value_str} ({nv.aggregation} from {nv.source_table})")
        
        return " | ".join(parts)
