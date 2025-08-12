from typing import Dict, Any, List, Optional, Union
from decimal import Decimal
import re
from django.db.models import Q
from apps.mappings.models import MappingRule
from apps.catalog.dtos import ProductDTO, VariantDTO
from apps.catalog.channel_dtos import ShopifyProductDTO, EbayInventoryItemDTO, AmazonProductDTO


class MappingEngine:
    """
    Engine for applying mapping rules to transform data between canonical and channel-specific formats
    """
    
    def __init__(self):
        self.operators = {
            'eq': self._eq,
            'in': self._in,
            'startswith': self._startswith,
            'contains': self._contains,
            'not': self._not,
            'and': self._and,
            'or': self._or,
        }
        
        self.transform_ops = {
            'map': self._map,
            'rename': self._rename,
            'concat': self._concat,
            'split': self._split,
            'lower': self._lower,
            'upper': self._upper,
            'prefix': self._prefix,
            'suffix': self._suffix,
            'default': self._default,
            'lookup': self._lookup,
            'math': self._math,
            'if': self._if,
        }

    def get_matching_rules(self, entity_type: str, channel: str, data: Dict[str, Any]) -> List[MappingRule]:
        """
        Get all matching rules for an entity type and channel, ordered by priority
        
        Args:
            entity_type: Type of entity (product, variant, price, inventory)
            channel: Target channel (shopify, ebay, amazon)
            data: Input data to match against
            
        Returns:
            List of matching rules ordered by priority
        """
        rules = MappingRule.objects.filter(
            entity_type=entity_type,
            channel=channel,
            is_active=True
        ).order_by('-priority', 'id')
        
        matching_rules = []
        for rule in rules:
            if self._evaluate_match(rule.match_expr, data):
                matching_rules.append(rule)
                
        return matching_rules

    def _evaluate_match(self, match_expr: Dict[str, Any], data: Dict[str, Any]) -> bool:
        """
        Evaluate a match expression against input data
        
        Args:
            match_expr: Match expression from rule
            data: Input data to match against
            
        Returns:
            True if data matches the expression
        """
        if not match_expr:
            return True
            
        for field, condition in match_expr.items():
            if field in self.operators:
                # Handle logical operators (and, or, not)
                if not self.operators[field](condition, data):
                    return False
            else:
                # Handle field-specific conditions
                if not self._evaluate_field_condition(field, condition, data):
                    return False
                    
        return True

    def _evaluate_field_condition(self, field: str, condition: Dict[str, Any], data: Dict[str, Any]) -> bool:
        """
        Evaluate a condition for a specific field
        
        Args:
            field: Field name to check
            condition: Condition to evaluate
            data: Input data
            
        Returns:
            True if condition is met
        """
        field_value = self._get_nested_value(data, field)
        
        for operator, value in condition.items():
            if operator in self.operators:
                if not self.operators[operator](value, field_value):
                    return False
            else:
                # Default to equality
                if field_value != value:
                    return False
                    
        return True

    def _get_nested_value(self, data: Dict[str, Any], field_path: str) -> Any:
        """
        Get a value from nested dictionary using dot notation
        
        Args:
            data: Input data dictionary
            field_path: Field path like "vendor.name" or "options.0.value"
            
        Returns:
            Value at the specified path
        """
        keys = field_path.split('.')
        value = data
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            elif isinstance(value, list) and key.isdigit():
                index = int(key)
                if 0 <= index < len(value):
                    value = value[index]
                else:
                    return None
            else:
                return None
                
        return value

    def transform_data(self, entity_type: str, channel: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform data using matching rules
        
        Args:
            entity_type: Type of entity
            channel: Target channel
            data: Input data to transform
            
        Returns:
            Transformed data
        """
        rules = self.get_matching_rules(entity_type, channel, data)
        result = data.copy()
        
        for rule in rules:
            result = self._apply_transform(rule.transform, result)
            
        return result

    def _apply_transform(self, transform: Dict[str, Any], data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply transformation rules to data
        
        Args:
            transform: Transformation rules
            data: Input data
            
        Returns:
            Transformed data
        """
        result = data.copy()
        
        for target_field, transform_rule in transform.items():
            if isinstance(transform_rule, str):
                # Simple field mapping
                result[target_field] = self._get_nested_value(data, transform_rule)
            elif isinstance(transform_rule, dict):
                # Complex transformation
                result[target_field] = self._apply_transform_rule(transform_rule, data)
            else:
                # Direct value assignment
                result[target_field] = transform_rule
                
        return result

    def _apply_transform_rule(self, rule: Dict[str, Any], data: Dict[str, Any]) -> Any:
        """
        Apply a single transformation rule
        
        Args:
            rule: Transformation rule
            data: Input data
            
        Returns:
            Transformed value
        """
        for op_name, op_args in rule.items():
            if op_name in self.transform_ops:
                return self.transform_ops[op_name](op_args, data)
                
        return rule  # Return as-is if no recognized operation

    # Match operators
    def _eq(self, expected: Any, actual: Any) -> bool:
        return actual == expected

    def _in(self, expected_list: List[Any], actual: Any) -> bool:
        return actual in expected_list

    def _startswith(self, prefix: str, actual: Any) -> bool:
        return str(actual).startswith(prefix)

    def _contains(self, substring: str, actual: Any) -> bool:
        return substring in str(actual)

    def _not(self, condition: Dict[str, Any], data: Dict[str, Any]) -> bool:
        return not self._evaluate_match(condition, data)

    def _and(self, conditions: List[Dict[str, Any]], data: Dict[str, Any]) -> bool:
        return all(self._evaluate_match(condition, data) for condition in conditions)

    def _or(self, conditions: List[Dict[str, Any]], data: Dict[str, Any]) -> bool:
        return any(self._evaluate_match(condition, data) for condition in conditions)

    # Transform operators
    def _map(self, mapping: Dict[str, Any], data: Dict[str, Any]) -> Any:
        source_field = mapping.get('source')
        value_map = mapping.get('values', {})
        source_value = self._get_nested_value(data, source_field)
        return value_map.get(source_value, source_value)

    def _rename(self, config: Dict[str, str], data: Dict[str, Any]) -> Any:
        old_name = config.get('from')
        new_name = config.get('to')
        value = self._get_nested_value(data, old_name)
        return {new_name: value}

    def _concat(self, config: Union[str, List[str]], data: Dict[str, Any]) -> str:
        if isinstance(config, str):
            # Simple concatenation of fields
            fields = config.split('+')
        else:
            fields = config
            
        parts = []
        for field in fields:
            value = self._get_nested_value(data, field.strip())
            if value is not None:
                parts.append(str(value))
                
        return ' '.join(parts)

    def _split(self, config: Dict[str, Any], data: Dict[str, Any]) -> List[str]:
        field = config.get('field')
        delimiter = config.get('delimiter', ',')
        value = self._get_nested_value(data, field)
        return str(value).split(delimiter) if value else []

    def _lower(self, field: str, data: Dict[str, Any]) -> str:
        value = self._get_nested_value(data, field)
        return str(value).lower() if value else ''

    def _upper(self, field: str, data: Dict[str, Any]) -> str:
        value = self._get_nested_value(data, field)
        return str(value).upper() if value else ''

    def _prefix(self, config: Dict[str, str], data: Dict[str, Any]) -> str:
        field = config.get('field')
        prefix = config.get('prefix', '')
        value = self._get_nested_value(data, field)
        return f"{prefix}{value}" if value else prefix

    def _suffix(self, config: Dict[str, str], data: Dict[str, Any]) -> str:
        field = config.get('field')
        suffix = config.get('suffix', '')
        value = self._get_nested_value(data, field)
        return f"{value}{suffix}" if value else suffix

    def _default(self, config: Dict[str, Any], data: Dict[str, Any]) -> Any:
        field = config.get('field')
        default_value = config.get('default')
        value = self._get_nested_value(data, field)
        return value if value is not None else default_value

    def _lookup(self, config: Dict[str, Any], data: Dict[str, Any]) -> Any:
        # This would typically query a lookup table
        # For now, return a placeholder implementation
        table = config.get('table')
        key = config.get('key')
        key_value = self._get_nested_value(data, key)
        # TODO: Implement actual lookup table querying
        return f"lookup_{table}_{key_value}"

    def _math(self, config: Dict[str, Any], data: Dict[str, Any]) -> Union[int, float, Decimal]:
        operation = config.get('operation')
        field = config.get('field')
        value = self._get_nested_value(data, field)
        
        if not value:
            return 0
            
        try:
            value = float(value)
        except (ValueError, TypeError):
            return 0
            
        if operation == '+':
            return value + config.get('amount', 0)
        elif operation == '-':
            return value - config.get('amount', 0)
        elif operation == '*':
            return value * config.get('amount', 1)
        elif operation == '/':
            divisor = config.get('amount', 1)
            return value / divisor if divisor != 0 else 0
        else:
            return value

    def _if(self, config: Dict[str, Any], data: Dict[str, Any]) -> Any:
        condition = config.get('condition', {})
        true_value = config.get('true')
        false_value = config.get('false')
        
        if self._evaluate_match(condition, data):
            return self._resolve_value(true_value, data)
        else:
            return self._resolve_value(false_value, data)

    def _resolve_value(self, value: Any, data: Dict[str, Any]) -> Any:
        """Resolve a value, which might be a field reference or literal"""
        if isinstance(value, str) and value.startswith('$'):
            # Field reference
            return self._get_nested_value(data, value[1:])
        else:
            # Literal value
            return value

    def generate_dedupe_key(self, data: Dict[str, Any], channel: str, entity_type: str) -> str:
        """
        Generate a deterministic dedupe key for idempotency
        
        Args:
            data: Input data
            channel: Target channel
            entity_type: Type of entity
            
        Returns:
            Deterministic dedupe key
        """
        import hashlib
        import json
        
        # Create a canonical representation
        canonical_data = {
            'channel': channel,
            'entity_type': entity_type,
            'data': data
        }
        
        # Sort keys for deterministic ordering
        canonical_json = json.dumps(canonical_data, sort_keys=True, separators=(',', ':'))
        
        # Generate hash
        return hashlib.sha256(canonical_json.encode()).hexdigest()
