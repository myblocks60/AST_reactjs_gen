"""
Diff Engine
===========
Generates and applies code patches.
Allows surgical edits instead of full file replacement.

Key Features:
- Unified diff generation
- Safe patch application
- LLM output parsing (SEARCH/REPLACE blocks)
"""

import difflib
from typing import List, Dict, Any, Optional
from pathlib import Path
import re


class DiffEngine:
    """
    Handles code diff generation and application.
    """
    
    def generate_diff(self, original: str, modified: str, filename: str = "file") -> str:
        """
        Generate a unified diff between original and modified code.
        """
        original_lines = original.splitlines(keepends=True)
        modified_lines = modified.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            original_lines,
            modified_lines,
            fromfile=f"a/{filename}",
            tofile=f"b/{filename}",
            lineterm=""
        )
        
        return "".join(diff)
    
    def apply_patch(self, file_path: Path, diff: str) -> bool:
        """
        Apply a unified diff patch to a file.
        Returns True if successful.
        """
        try:
            # Read original file
            original = file_path.read_text()
            
            # Parse and apply the diff
            patched = self._apply_unified_diff(original, diff)
            
            if patched is None:
                return False
            
            # Write patched content
            file_path.write_text(patched)
            return True
            
        except Exception as e:
            print(f"Error applying patch: {e}")
            return False
    
    def parse_search_replace(self, llm_output: str) -> List[Dict[str, str]]:
        """
        Parse LLM output containing <<<SEARCH>>> and <<<REPLACE>>> blocks.
        This format is used by some coding agents (like Aider).
        
        Example LLM output:
        <<<SEARCH>>>
        def old_function():
            pass
        <<<REPLACE>>>
        def new_function():
            return True
        <<<END>>>
        """
        edits = []
        
        # Pattern to match SEARCH/REPLACE blocks
        pattern = r"<<<SEARCH>>>\n(.*?)<<<REPLACE>>>\n(.*?)<<<END>>>"
        matches = re.findall(pattern, llm_output, re.DOTALL)
        
        for search, replace in matches:
            edits.append({
                "search": search.strip(),
                "replace": replace.strip()
            })
        
        return edits
    
    def apply_search_replace(self, content: str, edits: List[Dict[str, str]]) -> str:
        """
        Apply a list of search/replace edits to content.
        """
        result = content
        
        for edit in edits:
            search = edit["search"]
            replace = edit["replace"]
            
            if search in result:
                result = result.replace(search, replace, 1)  # Only first occurrence
            else:
                # Try fuzzy matching if exact match fails
                fuzzy_match = self._fuzzy_find(result, search)
                if fuzzy_match:
                    result = result.replace(fuzzy_match, replace, 1)
        
        return result
    
    def _apply_unified_diff(self, original: str, diff: str) -> Optional[str]:
        """
        Apply a unified diff to original content.
        Returns patched content or None if failed.
        """
        lines = original.splitlines(keepends=True)
        diff_lines = diff.splitlines(keepends=True)
        
        # Parse diff hunks
        result = []
        original_idx = 0
        
        i = 0
        while i < len(diff_lines):
            line = diff_lines[i]
            
            # Skip header lines
            if line.startswith("---") or line.startswith("+++"):
                i += 1
                continue
            
            # Parse hunk header: @@ -start,count +start,count @@
            if line.startswith("@@"):
                match = re.match(r"@@ -(\d+),?(\d*) \+(\d+),?(\d*) @@", line)
                if match:
                    orig_start = int(match.group(1)) - 1
                    
                    # Add unchanged lines before this hunk
                    while original_idx < orig_start:
                        result.append(lines[original_idx])
                        original_idx += 1
                
                i += 1
                continue
            
            # Process hunk content
            if line.startswith("-"):
                # Line removed - skip in original
                original_idx += 1
            elif line.startswith("+"):
                # Line added
                result.append(line[1:])
            elif line.startswith(" "):
                # Context line
                result.append(lines[original_idx])
                original_idx += 1
            
            i += 1
        
        # Add remaining lines
        while original_idx < len(lines):
            result.append(lines[original_idx])
            original_idx += 1
        
        return "".join(result)
    
    def _fuzzy_find(self, content: str, search: str, threshold: float = 0.8) -> Optional[str]:
        """
        Try to find a fuzzy match for search in content.
        Useful when LLM output has minor differences from actual code.
        """
        search_lines = search.splitlines()
        content_lines = content.splitlines()
        
        # Sliding window search
        window_size = len(search_lines)
        best_match = None
        best_ratio = 0
        
        for i in range(len(content_lines) - window_size + 1):
            window = "\n".join(content_lines[i:i + window_size])
            ratio = difflib.SequenceMatcher(None, search, window).ratio()
            
            if ratio > best_ratio and ratio >= threshold:
                best_ratio = ratio
                best_match = window
        
        return best_match


# Quick test
if __name__ == "__main__":
    engine = DiffEngine()
    
    original = """def hello():
    print("Hello")

def world():
    print("World")
"""
    
    modified = """def hello():
    print("Hello, World!")

def world():
    print("World")

def new_func():
    return 42
"""
    
    print("=== Generated Diff ===")
    diff = engine.generate_diff(original, modified, "example.py")
    print(diff)
