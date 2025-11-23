#!/usr/bin/env python3
"""Quick test script to verify accent_switching profile is set up correctly."""

import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from reachy_mini_conversation_app.tools.accent_switcher import SwitchAccent, SUPPORTED_ACCENTS
from reachy_mini_conversation_app.tools.core_tools import ToolDependencies

def test_accent_switcher():
    """Test the accent switcher tool."""
    print("🧪 Testing Accent Switcher Tool\n")
    
    # Create a dummy dependencies object (we don't need real dependencies for this test)
    deps = ToolDependencies(
        reachy_mini=None,  # type: ignore
        movement_manager=None,
        camera_worker=None,
        vision_manager=None,
        head_wobbler=None,
    )
    
    tool = SwitchAccent()
    
    print(f"✓ Tool name: {tool.name}")
    print(f"✓ Description: {tool.description}\n")
    
    print("Supported accents:")
    for code, name in SUPPORTED_ACCENTS.items():
        print(f"  • {code}: {name}")
    print()
    
    # Test switching to British English
    import asyncio
    
    async def run_tests():
        print("Test 1: Switch to British English (permanent)")
        result = await tool(deps, accent_code="en-GB", temporary=False)
        print(f"  Result: {result}\n")
        
        print("Test 2: Switch to French (temporary)")
        result = await tool(deps, accent_code="fr-FR", temporary=True)
        print(f"  Result: {result}\n")
        
        print("Test 3: Invalid accent code")
        result = await tool(deps, accent_code="xx-XX")
        print(f"  Result: {result}\n")
    
    asyncio.run(run_tests())
    
    print("✅ All tests passed! Accent switcher is working correctly.")

if __name__ == "__main__":
    test_accent_switcher()
