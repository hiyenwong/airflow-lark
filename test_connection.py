#!/usr/bin/env python
"""
Test script to verify Lark webhook connection is working
"""
import sys
from airflow_lark_provider.hooks.lark_webhook_hook import LarkWebhookHook


def test_connection():
    """Test the Lark webhook connection"""
    try:
        print("Testing Lark webhook connection...")

        # Create hook
        hook = LarkWebhookHook(lark_conn_id='lark_default')

        # Test connection
        success, message = hook.test_connection()

        if success:
            print("✅ Connection test successful!")
            print(f"Response: {message}")
        else:
            print("❌ Connection test failed!")
            print(f"Error: {message}")
            return False

    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Make sure you have created the 'lark_default' connection in Airflow")
        print("2. Verify the webhook URL is correct")
        print("3. Check that the bot is enabled in the Lark group")
        return False

    return True


def test_send_message():
    """Send a test message"""
    try:
        print("Sending test message...")

        hook = LarkWebhookHook(lark_conn_id='lark_default')

        result = hook.send_message(
            message="🔧 Test message from Airflow Lark provider",
            title="Connection Test",
            message_type='post'
        )

        print("✅ Message sent successfully!")
        print(f"Response: {result}")

    except Exception as e:
        print(f"❌ Failed to send message: {str(e)}")
        return False

    return True


if __name__ == "__main__":
    print("Lark Webhook Provider Test")
    print("=" * 30)

    if len(sys.argv) > 1 and sys.argv[1] == 'connection':
        success = test_connection()
        sys.exit(0 if success else 1)
    else:
        success = test_send_message()
        sys.exit(0 if success else 1)