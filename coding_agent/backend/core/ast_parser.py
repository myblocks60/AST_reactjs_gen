"""
AST Parser using Tree-sitter
=============================
Parses source code into Abstract Syntax Trees for:
- Syntax validation
- Function/class extraction
- Import detection
- Structural analysis

Supports: Python, JavaScript (easily extensible)
"""

from typing import Dict, List, Any, Optional
import tree_sitter_python as tspython
import tree_sitter_javascript as tsjavascript
from tree_sitter import Language, Parser


class ASTParser:
    """
    Multi-language AST parser using Tree-sitter.
    Provides syntax validation and code structure extraction.
    """
    
    def __init__(self):
        # Initialize language parsers
        self.languages = {
            "python": Language(tspython.language()),
            "javascript": Language(tsjavascript.language()),
            "js": Language(tsjavascript.language()),  # Alias
        }
        
        self.parsers = {}
        for lang_name, language in self.languages.items():
            parser = Parser(language)
            self.parsers[lang_name] = parser
    
    def validate_syntax(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Validate code syntax.
        Returns dict with 'is_valid' and list of 'errors'.
        """
        parser = self._get_parser(language)
        if not parser:
            return {
                "is_valid": False,
                "errors": [f"Unsupported language: {language}"]
            }
        
        # Parse the code
        tree = parser.parse(bytes(code, "utf8"))
        
        # Check for ERROR nodes in the tree
        errors = []
        self._find_errors(tree.root_node, code, errors)
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }
    
    def extract_functions(self, code: str, language: str = "python") -> List[str]:
        """
        Extract all function/method names from code.
        """
        parser = self._get_parser(language)
        if not parser:
            return []
        
        tree = parser.parse(bytes(code, "utf8"))
        functions = []
        
        # Node types for functions vary by language
        if language == "python":
            func_types = ["function_definition", "async_function_definition"]
        else:  # JavaScript
            func_types = ["function_declaration", "arrow_function", "method_definition"]
        
        self._find_nodes_by_type(tree.root_node, func_types, functions, code)
        
        return functions
    
    def extract_imports(self, code: str, language: str = "python") -> List[str]:
        """
        Extract all import statements from code.
        """
        parser = self._get_parser(language)
        if not parser:
            return []
        
        tree = parser.parse(bytes(code, "utf8"))
        imports = []
        
        # Node types for imports
        if language == "python":
            import_types = ["import_statement", "import_from_statement"]
        else:  # JavaScript
            import_types = ["import_statement", "import_specifier"]
        
        self._find_import_nodes(tree.root_node, import_types, imports, code)
        
        return imports
    
    def get_structure(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Get full structural analysis of code.
        Returns functions, classes, imports, and more.
        """
        parser = self._get_parser(language)
        if not parser:
            return {"error": f"Unsupported language: {language}"}
        
        tree = parser.parse(bytes(code, "utf8"))
        
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "variables": [],
            "line_count": code.count('\n') + 1
        }
        
        self._extract_structure(tree.root_node, code, structure, language)
        
        return structure
    
    def _get_parser(self, language: str) -> Optional[Parser]:
        """Get parser for language, return None if unsupported."""
        return self.parsers.get(language.lower())
    
    def _find_errors(self, node, code: str, errors: List[str], depth: int = 0):
        """
        Recursively find ERROR nodes in the syntax tree.
        """
        if node.type == "ERROR" or node.is_missing:
            # Get the line/column info
            start = node.start_point
            end = node.end_point
            
            # Extract the problematic text
            lines = code.split('\n')
            if start[0] < len(lines):
                context = lines[start[0]]
                error_msg = f"Syntax error at line {start[0] + 1}, column {start[1]}: near '{context.strip()[:50]}'"
            else:
                error_msg = f"Syntax error at line {start[0] + 1}, column {start[1]}"
            
            errors.append(error_msg)
        
        # Recurse into children
        for child in node.children:
            self._find_errors(child, code, errors, depth + 1)
    
    def _find_nodes_by_type(
        self,
        node,
        types: List[str],
        results: List[str],
        code: str
    ):
        """
        Find all nodes of specified types and extract their names.
        """
        if node.type in types:
            # Find the name child node
            for child in node.children:
                if child.type == "identifier" or child.type == "property_identifier":
                    name = code[child.start_byte:child.end_byte]
                    results.append(name)
                    break
        
        for child in node.children:
            self._find_nodes_by_type(child, types, results, code)
    
    def _find_import_nodes(
        self,
        node,
        types: List[str],
        results: List[str],
        code: str
    ):
        """
        Extract import statements.
        """
        if node.type in types:
            # Get the full import text
            import_text = code[node.start_byte:node.end_byte]
            results.append(import_text.strip())
        
        for child in node.children:
            self._find_import_nodes(child, types, results, code)
    
    def _extract_structure(
        self,
        node,
        code: str,
        structure: Dict[str, Any],
        language: str
    ):
        """
        Extract full structure from AST.
        """
        if language == "python":
            if node.type == "function_definition":
                for child in node.children:
                    if child.type == "identifier":
                        structure["functions"].append({
                            "name": code[child.start_byte:child.end_byte],
                            "line": node.start_point[0] + 1
                        })
                        break
            
            elif node.type == "class_definition":
                for child in node.children:
                    if child.type == "identifier":
                        structure["classes"].append({
                            "name": code[child.start_byte:child.end_byte],
                            "line": node.start_point[0] + 1
                        })
                        break
            
            elif node.type in ["import_statement", "import_from_statement"]:
                structure["imports"].append(code[node.start_byte:node.end_byte].strip())
        
        else:  # JavaScript
            if node.type in ["function_declaration", "method_definition"]:
                for child in node.children:
                    if child.type in ["identifier", "property_identifier"]:
                        structure["functions"].append({
                            "name": code[child.start_byte:child.end_byte],
                            "line": node.start_point[0] + 1
                        })
                        break
            
            elif node.type == "class_declaration":
                for child in node.children:
                    if child.type == "identifier":
                        structure["classes"].append({
                            "name": code[child.start_byte:child.end_byte],
                            "line": node.start_point[0] + 1
                        })
                        break
            
            elif node.type == "import_statement":
                structure["imports"].append(code[node.start_byte:node.end_byte].strip())
        
        # Recurse
        for child in node.children:
            self._extract_structure(child, code, structure, language)


# Quick test
if __name__ == "__main__":
    parser = ASTParser()
    
    test_code = """
def hello_world():
    print("Hello, World!")

def add(a: int, b: int) -> int:
    return a + b

class Calculator:
    def multiply(self, x, y):
        return x * y
"""
    
    print("=== Validation ===")
    result = parser.validate_syntax(test_code, "python")
    print(f"Valid: {result['is_valid']}")
    
    print("\n=== Functions ===")
    funcs = parser.extract_functions(test_code, "python")
    print(funcs)
    
    print("\n=== Structure ===")
    structure = parser.get_structure(test_code, "python")
    print(structure)
