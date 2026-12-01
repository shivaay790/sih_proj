#!/usr/bin/env python3
"""
Test the exact message that's failing
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_specific_message():
    """Test the exact message that's failing"""
    print("🔍 Testing Specific Message")
    print("=" * 50)
    
    try:
        from bot_service import BotService
        
        # Initialize bot service
        bot_service = BotService()
        
        # Test the exact message from the user
        test_message = "I am not allocated any internship even after applying to many places, but i have all the skills required"
        
        print(f"Testing message: '{test_message}'")
        print("-" * 50)
        
        # Test the matching logic step by step
        message_lower = test_message.lower().strip()
        print(f"Lowercase message: '{message_lower}'")
        
        # Test Pattern 1: Second question - "not allocated internship" pattern
        not_allocated_patterns = [
            "not allocated", "not allocated any", "not allocated internship",
            "allocated any internship", "allocated internship even",
            "applying to many places", "applying many places",
            "even after applying", "after applying to many"
        ]
        
        print("\nTesting Pattern 1 - Not Allocated Patterns:")
        for i, pattern in enumerate(not_allocated_patterns):
            match = pattern in message_lower
            print(f"  {i+1}. '{pattern}' -> {match}")
            if match:
                print(f"     ✅ MATCH FOUND! Should return second answer.")
                break
        
        # Test Pattern 2: First question - "how to apply" pattern
        apply_patterns = [
            "how do i apply", "how to apply", "how do i go about",
            "want to apply", "i want to apply", "apply for internship",
            "how to go about", "go about it"
        ]
        
        print("\nTesting Pattern 2 - Apply Patterns:")
        for i, pattern in enumerate(apply_patterns):
            match = pattern in message_lower
            print(f"  {i+1}. '{pattern}' -> {match}")
        
        # Test the actual method
        print("\n" + "=" * 50)
        print("Testing actual method:")
        response = bot_service._check_hardcoded_answers(test_message, "test_conversation")
        if response:
            print(f"✅ Method returned: {response.summary}")
        else:
            print("❌ Method returned None")
        
        # Test the full process_message method
        print("\n" + "=" * 50)
        print("Testing full process_message method:")
        full_response = bot_service.process_message("test_user", test_message, "test_conversation")
        print(f"Full response summary: {full_response.summary}")
        print(f"Response type: {full_response.response_type}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the test"""
    print("🚀 Starting Specific Message Test")
    print("=" * 60)
    
    success = test_specific_message()
    
    if success:
        print("\n🎉 Test completed!")
    else:
        print("\n⚠️ Test failed. Check the errors above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
