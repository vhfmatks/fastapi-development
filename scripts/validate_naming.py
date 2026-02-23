#!/usr/bin/env python3
"""
Naming Convention Validator

Validates Python code against project naming conventions.

Usage:
    python scripts/validate_naming.py <file_or_directory>
    python scripts/validate_naming.py src/
    python scripts/validate_naming.py src/models/user.py
"""

import ast
import re
import sys
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple

# Load terminology database (simplified version embedded)
# In production, load from config/terminology_database.yaml
TERMINOLOGY_DB = {
    "forbidden_abbreviations": {
        "usr", "uacc", "uaccnt", "usracc", "eml", "mail_addr", "emailaddr",
        "uname", "usrnm", "usernm", "pwd_hash", "pass_hash", "dob",
        "reg_date", "reg_dt", "itm", "lnitm", "orderitem", "tot", "amt",
        "order_tot", "order_amt", "shp_addr", "shipaddr", "shipping_addr",
        "bill_addr", "billaddr", "billing_addr", "pmt_mthd", "pay_method",
        "stat", "order_stat", "prod_inv", "stock", "cat", "prod_cat",
        "desc", "prod_desc", "unit_prc", "prc", "qty", "qty_avail",
        "acc_tkn", "access_tkn", "rfrsh_tkn", "refresh_tkn", "login_attmpt",
        "sess_id", "sid", "data", "info", "desc", "config", "conn", "addr"
    },
    "approved_abbreviations": {
        "id", "url", "http", "https", "api", "db", "sql", "jwt", "uuid",
        "json", "xml", "csv", "dto", "dao", "vo", "po", "ui", "ux",
        "env"
    },
    "compound_words": {
        "email_address", "phone_number", "date_of_birth",
        "shipping_address", "billing_address", "order_total_amount",
        "product_inventory", "access_token", "refresh_token"
    }
}

# Regex patterns for naming validation
PATTERNS = {
    "snake_case": r'^[a-z][a-z0-9_]*[a-z0-9]$',
    "camel_case": r'^[a-z][a-zA-Z0-9]*$',
    "PascalCase": r'^[A-Z][a-zA-Z0-9]*$',
    "SCREAMING_SNAKE_CASE": r'^[A-Z][A-Z0-9_]*$',
    "private_member": r'^_[a-z][a-z0-9_]*[a-z0-9]$',
}

# Generic names to avoid
GENERIC_NAMES = {
    "data", "info", "result", "output", "input", "temp",
    "value", "item", "obj", "param", "args", "kwargs",
    "var", "variable", "thing", "stuff", "list", "dict"
}

# Single letter names (only allowed in specific contexts)
SINGLE_LETTER_NAMES = {"i", "j", "k", "x", "y", "z", "_"}


class NamingValidator(ast.NodeVisitor):
    """AST visitor to check naming conventions"""
    
    def __init__(self, filename: str):
        self.filename = filename
        self.errors: List[Dict] = []
        self.warnings: List[Dict] = []
        self.current_class: Optional[str] = None
        self.current_function: Optional[str] = None
        self.constants: Set[str] = set()
        self.function_stack: List[Tuple[str, int]] = []
    
    def visit_Name(self, node: ast.Name):
        """Check variable names"""
        name = node.id
        
        # Skip if it's a constant
        if name in self.constants:
            self.generic_visit(node)
            return
        
        # Check for forbidden abbreviations
        self._check_forbidden_abbreviations(name, node.lineno, node.col_offset)
        
        # Check for generic names
        self._check_generic_names(name, node.lineno, node.col_offset)
        
        # Check snake_case (unless it's a constant or private member)
        if not name.isupper():
            if not re.match(PATTERNS["snake_case"], name):
                # Allow single letter names in specific contexts
                if name not in SINGLE_LETTER_NAMES:
                    self.errors.append({
                        "line": node.lineno,
                        "column": node.col_offset,
                        "type": "invalid_naming_case",
                        "message": f"Variable '{name}' should be snake_case",
                        "severity": "error"
                    })
        
        self.generic_visit(node)
    
    def visit_FunctionDef(self, node: ast.FunctionDef):
        """Check function/method names"""
        name = node.name
        
        # Push function context
        self.function_stack.append((name, node.lineno))
        self.current_function = name
        
        # Check for forbidden abbreviations
        self._check_forbidden_abbreviations(name, node.lineno, node.col_offset)
        
        # Check snake_case
        if not re.match(PATTERNS["snake_case"], name):
            self.errors.append({
                "line": node.lineno,
                "column": node.col_offset,
                "type": "invalid_naming_case",
                "message": f"Function '{name}' should be snake_case",
                "severity": "error"
            })
        
        # Check function name pattern (verb-noun)
        if not self._is_valid_function_name(name):
            self.warnings.append({
                "line": node.lineno,
                "column": node.col_offset,
                "type": "function_naming_pattern",
                "message": f"Function '{name}' should follow verb-noun pattern (e.g., get_user_account, create_order)",
                "severity": "warning"
            })
        
        # Check parameter names
        for arg in node.args.args:
            self._check_parameter_name(arg.arg, arg.lineno, arg.col_offset)
        
        self.generic_visit(node)
        
        # Pop function context
        self.function_stack.pop()
        if self.function_stack:
            self.current_function = self.function_stack[-1][0]
        else:
            self.current_function = None
    
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        """Check async function/method names"""
        # Use same validation as regular functions
        self.visit_FunctionDef(node)
    
    def visit_ClassDef(self, node: ast.ClassDef):
        """Check class names"""
        name = node.name
        previous_class = self.current_class
        self.current_class = name
        
        # Check for forbidden abbreviations
        self._check_forbidden_abbreviations(name, node.lineno, node.col_offset)
        
        # Check PascalCase
        if not re.match(PATTERNS["PascalCase"], name):
            self.errors.append({
                "line": node.lineno,
                "column": node.col_offset,
                "type": "invalid_naming_case",
                "message": f"Class '{name}' should be PascalCase",
                "severity": "error"
            })
        
        # Check for generic class names
        if name.lower() in {"manager", "handler", "helper", "util", "utils"}:
            self.warnings.append({
                "line": node.lineno,
                "column": node.col_offset,
                "type": "generic_class_name",
                "message": f"Class name '{name}' is too generic. Use descriptive domain-specific name.",
                "severity": "warning"
            })
        
        self.generic_visit(node)
        self.current_class = previous_class
    
    def visit_Assign(self, node: ast.Assign):
        """Check constant assignments"""
        for target in node.targets:
            if isinstance(target, ast.Name):
                if target.id.isupper():
                    # This is a constant
                    self.constants.add(target.id)
                    self._check_constant_name(target.id, node.lineno, node.col_offset)
        self.generic_visit(node)
    
    def visit_AnnAssign(self, node: ast.AnnAssign):
        """Check annotated assignments"""
        if isinstance(node.target, ast.Name):
            name = node.target.id
            if name.isupper():
                self.constants.add(name)
                self._check_constant_name(name, node.lineno, node.col_offset)
        self.generic_visit(node)
    
    def visit_For(self, node: ast.For):
        """Check for loop variable names"""
        if isinstance(node.target, ast.Name):
            target = node.target.id
            
            # Allow single letter names for loop variables
            if target not in SINGLE_LETTER_NAMES:
                if not re.match(PATTERNS["snake_case"], target):
                    self.errors.append({
                        "line": node.lineno,
                        "column": node.col_offset,
                        "type": "invalid_naming_case",
                        "message": f"Loop variable '{target}' should be snake_case",
                        "severity": "error"
                    })
        
        self.generic_visit(node)
    
    def _check_forbidden_abbreviations(self, name: str, lineno: int, col_offset: int):
        """Check for forbidden abbreviations in name"""
        name_lower = name.lower()
        
        for forbidden in TERMINOLOGY_DB["forbidden_abbreviations"]:
            if forbidden.lower() in name_lower:
                # Check if it's part of an approved compound word
                is_compound = any(
                    compound.lower() in name_lower 
                    for compound in TERMINOLOGY_DB["compound_words"]
                )
                
                if not is_compound:
                    self.errors.append({
                        "line": lineno,
                        "column": col_offset,
                        "type": "forbidden_abbreviation",
                        "message": f"Forbidden abbreviation '{forbidden}' in '{name}'",
                        "severity": "error"
                    })
    
    def _check_generic_names(self, name: str, lineno: int, col_offset: int):
        """Check for generic names"""
        # Allow single letter names
        if name in SINGLE_LETTER_NAMES:
            return
        
        # Check against generic names
        if name.lower() in GENERIC_NAMES:
            self.errors.append({
                "line": lineno,
                "column": col_offset,
                "type": "generic_name",
                "message": f"Name '{name}' is too generic. Use more descriptive name.",
                "severity": "error"
            })
    
    def _check_parameter_name(self, name: str, lineno: int, col_offset: int):
        """Check parameter naming"""
        # Allow 'self' and 'cls'
        if name in {"self", "cls"}:
            return
        
        # Check for forbidden abbreviations
        self._check_forbidden_abbreviations(name, lineno, col_offset)
        
        # Check snake_case
        if not re.match(PATTERNS["snake_case"], name):
            self.errors.append({
                "line": lineno,
                "column": col_offset,
                "type": "invalid_naming_case",
                "message": f"Parameter '{name}' should be snake_case",
                "severity": "error"
            })
    
    def _check_constant_name(self, name: str, lineno: int, col_offset: int):
        """Check constant naming"""
        # Check SCREAMING_SNAKE_CASE
        if not re.match(PATTERNS["SCREAMING_SNAKE_CASE"], name):
            self.errors.append({
                "line": lineno,
                "column": col_offset,
                "type": "invalid_naming_case",
                "message": f"Constant '{name}' should be SCREAMING_SNAKE_CASE",
                "severity": "error"
            })
        
        # Check for forbidden abbreviations
        self._check_forbidden_abbreviations(name, lineno, col_offset)
    
    def _is_valid_function_name(self, name: str) -> bool:
        """Check if function name follows verb-noun pattern"""
        # Common verbs for function names
        verbs = {
            "get", "set", "create", "update", "delete", "remove",
            "add", "find", "search", "fetch", "load", "save",
            "send", "receive", "process", "handle", "execute",
            "validate", "check", "verify", "authenticate", "authorize",
            "calculate", "compute", "transform", "convert", "parse",
            "generate", "build", "construct", "destroy", "clear"
        }
        
        # Skip special methods
        if name.startswith("__") and name.endswith("__"):
            return True
        
        # Check if it starts with a verb
        parts = name.split("_")
        if parts and parts[0] in verbs:
            return True
        
        # Check if it's a test function
        if name.startswith("test_"):
            return True
        
        # Check if it's a setup/teardown function
        if name in {"setup", "teardown", "setUp", "tearDown", "before_each", "after_each"}:
            return True
        
        return False
    
    def get_results(self) -> Dict:
        """Return validation results"""
        return {
            "filename": self.filename,
            "errors": self.errors,
            "warnings": self.warnings,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings)
        }


def validate_file(file_path: Path) -> Dict:
    """Validate a single Python file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content, filename=str(file_path))
        validator = NamingValidator(str(file_path))
        validator.visit(tree)
        return validator.get_results()
    except SyntaxError as e:
        return {
            "filename": str(file_path),
            "errors": [{
                "line": e.lineno,
                "column": e.offset or 0,
                "type": "syntax_error",
                "message": f"Syntax error: {e.msg}",
                "severity": "error"
            }],
            "warnings": [],
            "error_count": 1,
            "warning_count": 0
        }
    except Exception as e:
        return {
            "filename": str(file_path),
            "errors": [{
                "line": 0,
                "column": 0,
                "type": "parse_error",
                "message": f"Failed to parse file: {str(e)}",
                "severity": "error"
            }],
            "warnings": [],
            "error_count": 1,
            "warning_count": 0
        }


def validate_directory(directory: Path) -> Dict:
    """Validate all Python files in a directory"""
    python_files = list(directory.rglob("*.py"))
    
    # Filter out __pycache__, venv, etc.
    python_files = [
        f for f in python_files
        if not any(
            skip in f.parts 
            for skip in {"__pycache__", ".pytest_cache", "venv", ".venv", "node_modules"}
        )
    ]
    
    all_errors = []
    all_warnings = []
    results = []
    
    for py_file in python_files:
        result = validate_file(py_file)
        results.append(result)
        all_errors.extend(result["errors"])
        all_warnings.extend(result["warnings"])
    
    return {
        "directory": str(directory),
        "files_validated": len(python_files),
        "total_errors": len(all_errors),
        "total_warnings": len(all_warnings),
        "results": results
    }


def print_results(result: Dict, verbose: bool = False):
    """Print validation results in a readable format"""
    if "directory" in result:
        # Directory results
        print(f"\n{'='*70}")
        print(f"Naming Validation Results")
        print(f"{'='*70}")
        print(f"\nDirectory: {result['directory']}")
        print(f"Files validated: {result['files_validated']}")
        print(f"Total errors: {result['total_errors']}")
        print(f"Total warnings: {result['total_warnings']}")
        
        if result["total_errors"] > 0 or verbose:
            print(f"\n{'-'*70}")
            print("Errors:")
            print(f"{'-'*70}")
            
            for file_result in result["results"]:
                if file_result["error_count"] > 0:
                    print(f"\n{file_result['filename']}:")
                    for error in file_result["errors"]:
                        print(f"  Line {error['line']}, Col {error['column']}: {error['message']}")
        
        if result["total_warnings"] > 0 or verbose:
            print(f"\n{'-'*70}")
            print("Warnings:")
            print(f"{'-'*70}")
            
            for file_result in result["results"]:
                if file_result["warning_count"] > 0:
                    print(f"\n{file_result['filename']}:")
                    for warning in file_result["warnings"]:
                        print(f"  Line {warning['line']}, Col {warning['column']}: {warning['message']}")
    
    else:
        # Single file results
        print(f"\n{'='*70}")
        print(f"Naming Validation Results")
        print(f"{'='*70}")
        print(f"\nFile: {result['filename']}")
        print(f"Errors: {result['error_count']}")
        print(f"Warnings: {result['warning_count']}")
        
        if result["error_count"] > 0 or verbose:
            print(f"\n{'-'*70}")
            print("Errors:")
            print(f"{'-'*70}")
            
            for error in result["errors"]:
                print(f"  Line {error['line']}, Col {error['column']}: {error['message']}")
        
        if result["warning_count"] > 0 or verbose:
            print(f"\n{'-'*70}")
            print("Warnings:")
            print(f"{'-'*70}")
            
            for warning in result["warnings"]:
                print(f"  Line {warning['line']}, Col {warning['column']}: {warning['message']}")
    
    # Print summary
    print(f"\n{'='*70}")
    if result.get("total_errors", result.get("error_count", 0)) == 0:
        print("✅ All naming conventions passed!")
    else:
        print("❌ Naming convention violations found!")
        print("   Please fix the errors above before committing.")
    print(f"{'='*70}\n")


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python validate_naming.py <file_or_directory> [--verbose]")
        print("  file_or_directory: Path to Python file or directory to validate")
        print("  --verbose: Show all results, even when no errors")
        sys.exit(1)
    
    target = Path(sys.argv[1])
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    
    if not target.exists():
        print(f"Error: Path '{target}' does not exist")
        sys.exit(1)
    
    if target.is_file():
        if target.suffix != ".py":
            print(f"Error: '{target}' is not a Python file")
            sys.exit(1)
        result = validate_file(target)
    elif target.is_dir():
        result = validate_directory(target)
    else:
        print(f"Error: '{target}' is not a file or directory")
        sys.exit(1)
    
    print_results(result, verbose)
    
    # Exit with appropriate code
    total_errors = result.get("total_errors", result.get("error_count", 0))
    sys.exit(0 if total_errors == 0 else 1)


if __name__ == "__main__":
    main()
