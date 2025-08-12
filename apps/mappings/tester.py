from typing import Dict, Any, List
import json
from jsondiff import diff
from .engine import MappingEngine
from apps.catalog.dtos import ProductDTO, VariantDTO


class MappingTester:
    """
    Utility for testing mapping rules with sample data
    """
    
    def __init__(self):
        self.engine = MappingEngine()

    def test_rule(self, rule_id: int, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Test a specific mapping rule
        
        Args:
            rule_id: ID of the mapping rule to test
            input_data: Input data to test against
            
        Returns:
            Test results including transformed data and diff
        """
        from apps.mappings.models import MappingRule
        
        try:
            rule = MappingRule.objects.get(id=rule_id)
        except MappingRule.DoesNotExist:
            return {
                'error': f'Rule {rule_id} not found'
            }
        
        # Check if rule matches the input data
        matches = self.engine._evaluate_match(rule.match_expr, input_data)
        
        if not matches:
            return {
                'rule_id': rule_id,
                'rule_name': rule.name,
                'matches': False,
                'reason': 'Input data does not match rule conditions'
            }
        
        # Apply transformation
        transformed_data = self.engine._apply_transform(rule.transform, input_data)
        
        # Generate diff
        data_diff = diff(input_data, transformed_data)
        
        return {
            'rule_id': rule_id,
            'rule_name': rule.name,
            'matches': True,
            'input_data': input_data,
            'transformed_data': transformed_data,
            'diff': data_diff,
            'rule_details': {
                'entity_type': rule.entity_type,
                'channel': rule.channel,
                'priority': rule.priority,
                'match_expr': rule.match_expr,
                'transform': rule.transform
            }
        }

    def test_channel_mapping(self, entity_type: str, channel: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Test all matching rules for a channel
        
        Args:
            entity_type: Type of entity
            channel: Target channel
            input_data: Input data to test
            
        Returns:
            Test results for all matching rules
        """
        # Get all matching rules
        rules = self.engine.get_matching_rules(entity_type, channel, input_data)
        
        if not rules:
            return {
                'entity_type': entity_type,
                'channel': channel,
                'matches': False,
                'reason': 'No matching rules found'
            }
        
        # Apply transformations in order
        current_data = input_data.copy()
        applied_rules = []
        
        for rule in rules:
            transformed_data = self.engine._apply_transform(rule.transform, current_data)
            data_diff = diff(current_data, transformed_data)
            
            applied_rules.append({
                'rule_id': rule.id,
                'rule_name': rule.name,
                'priority': rule.priority,
                'transformed_data': transformed_data,
                'diff': data_diff
            })
            
            current_data = transformed_data
        
        return {
            'entity_type': entity_type,
            'channel': channel,
            'matches': True,
            'input_data': input_data,
            'final_data': current_data,
            'applied_rules': applied_rules,
            'total_rules_applied': len(applied_rules)
        }

    def get_sample_data(self, entity_type: str) -> Dict[str, Any]:
        """
        Get sample data for testing different entity types
        
        Args:
            entity_type: Type of entity to generate sample for
            
        Returns:
            Sample data dictionary
        """
        if entity_type == 'product':
            return {
                'id': 1,
                'handle': 'sample-product',
                'title': 'Sample Product',
                'description': 'This is a sample product description',
                'vendor': 'Sample Brand',
                'product_type': 'Electronics',
                'tags': 'sample,test,electronics',
                'status': 'active',
                'option1_name': 'Size',
                'option2_name': 'Color',
                'option3_name': 'Material',
                'variants': [
                    {
                        'id': 1,
                        'sku': 'SAMPLE-001-S-BLUE',
                        'option1_value': 'Small',
                        'option2_value': 'Blue',
                        'option3_value': 'Cotton',
                        'price': '29.99',
                        'compare_at_price': '39.99',
                        'inventory_quantity': 10,
                        'barcode': '123456789012'
                    }
                ],
                'images': [
                    {
                        'src': 'https://example.com/image1.jpg',
                        'position': 1,
                        'alt': 'Sample product image'
                    }
                ]
            }
        elif entity_type == 'variant':
            return {
                'id': 1,
                'product_id': 1,
                'sku': 'SAMPLE-001-S-BLUE',
                'option1_value': 'Small',
                'option2_value': 'Blue',
                'option3_value': 'Cotton',
                'price': '29.99',
                'compare_at_price': '39.99',
                'inventory_quantity': 10,
                'barcode': '123456789012',
                'weight': '0.5',
                'weight_unit': 'kg'
            }
        elif entity_type == 'inventory':
            return {
                'variant_id': 1,
                'location': 'default',
                'available': 10,
                'reserved': 2,
                'committed': 1
            }
        else:
            return {
                'id': 1,
                'data': 'Sample data for unknown entity type'
            }

    def validate_rule_syntax(self, match_expr: Dict[str, Any], transform: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the syntax of mapping rules
        
        Args:
            match_expr: Match expression to validate
            transform: Transform rules to validate
            
        Returns:
            Validation results
        """
        errors = []
        warnings = []
        
        # Validate match expression
        if match_expr:
            errors.extend(self._validate_match_expr(match_expr))
        
        # Validate transform rules
        if transform:
            errors.extend(self._validate_transform(transform))
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }

    def _validate_match_expr(self, match_expr: Dict[str, Any]) -> List[str]:
        """Validate match expression syntax"""
        errors = []
        
        for field, condition in match_expr.items():
            if field in ['and', 'or', 'not']:
                # Logical operators
                if field in ['and', 'or'] and not isinstance(condition, list):
                    errors.append(f"'{field}' operator requires a list of conditions")
                elif field == 'not' and not isinstance(condition, dict):
                    errors.append("'not' operator requires a condition dictionary")
            else:
                # Field conditions
                if not isinstance(condition, dict):
                    errors.append(f"Field '{field}' condition must be a dictionary")
                else:
                    for operator in condition:
                        if operator not in self.engine.operators:
                            errors.append(f"Unknown operator '{operator}' for field '{field}'")
        
        return errors

    def _validate_transform(self, transform: Dict[str, Any]) -> List[str]:
        """Validate transform rules syntax"""
        errors = []
        
        for target_field, rule in transform.items():
            if isinstance(rule, dict):
                for op_name in rule:
                    if op_name not in self.engine.transform_ops:
                        errors.append(f"Unknown transform operation '{op_name}' for field '{target_field}'")
        
        return errors
