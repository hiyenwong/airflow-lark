"""
Example DAG showing how to use Lark webhook operators
"""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago

# Import the Lark operators
from airflow_lark_provider.operators.lark_webhook_operator import (
    LarkWebhookOperator,
    LarkWebhookSentimentAnalysisOperator,
)


# Default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
}

# Create the DAG
dag = DAG(
    'example_lark_webhook',
    default_args=default_args,
    description='Example DAG showing Lark webhook integration',
    schedule_interval=None,
    start_date=days_ago(1),
    tags=['example', 'lark', 'webhook'],
    catchup=False,
)

# Task 1: Send a simple text message
send_simple_message = LarkWebhookOperator(
    task_id='send_simple_message',
    dag=dag,
    lark_conn_id='lark_default',
    message='Hello from Airflow! This is a test message.',
    message_type='text',
    doc_md="""
    ### Send Simple Message
    This task sends a simple text message to the configured Lark bot.
    """
)

# Task 2: Send a rich text message with title
send_rich_message = LarkWebhookOperator(
    task_id='send_rich_message',
    dag=dag,
    lark_conn_id='lark_default',
    title='📊 DAG Execution Report',
    message=(
        '✅ **Task Completion Status**\n\n'
        '• Extract Data: Completed Successfully\n'
        '• Transform Data: Completed Successfully\n'
        '• Load Data: In Progress\n\n'
        'Runtime: 5 minutes\n'
        'Status: Partial Success'
    ),
    message_type='post',
    doc_md="""
    ### Send Rich Message
    This task sends a formatted message with a title to the Lark bot.
    """
)

# Task 3: @ mention specific users
mention_users = LarkWebhookOperator(
    task_id='mention_users',
    dag=dag,
    lark_conn_id='lark_default',
    message='This is an urgent task that requires your attention!',
    at_user_ids=['user1@example.com', 'user2@example.com'],
    doc_md="""
    ### @Mention Users
    This task sends a message and @mentions specific users.
    """
)

# Task 4: @ mention all users
announce_to_all = LarkWebhookOperator(
    task_id='announce_to_all',
    dag=dag,
    lark_conn_id='lark_default',
    message='🚨 IMPORTANT: Scheduled maintenance will begin at 2 AM.',
    at_all=True,
    doc_md="""
    ### @Mention All
    This task sends an announcement to all users in the Lark group.
    """
)

# Task 5: Demo sentiment analysis
sentiment_analysis = LarkWebhookSentimentAnalysisOperator(
    task_id='sentiment_analysis',
    dag=dag,
    lark_conn_id='lark_default',
    text='Pipeline execution completed successfully! Great job team!',
    doc_md="""
    ### Sentiment Analysis
    This task performs sentiment analysis on text and sends the result.
    """
)

# Task 6: Simulate a data pipeline result
def simulate_data_pipeline(**context):
    """Simulate a data pipeline and return status"""
    import random

    task_results = {
        'extract': 'Success',
        'transform': 'Success',
        'load': random.choice(['Success', 'Failed']),
        'validation': 'Success'
    }

    failed_tasks = [task for task, status in task_results.items() if status == 'Failed']
    success_count = len(task_results) - len(failed_tasks)

    # Return summary
    return {
        'total_tasks': len(task_results),
        'success_count': success_count,
        'failed_tasks': failed_tasks,
        'task_results': task_results,
        'success_rate': f"{(success_count/len(task_results)*100):.1f}%"
    }

run_pipeline = PythonOperator(
    task_id='run_data_pipeline',
    python_callable=simulate_data_pipeline,
    dag=dag,
)

# Task 7: Send pipeline results to Lark based on context
def send_pipeline_results(**context):
    """Send pipeline results to Lark based on task instance"""
    ti = context['task_instance']
    results = ti.xcom_pull(task_ids='run_data_pipeline', key='return_value')

    if results:
        if results['failed_tasks']:
            # Send failure message
            message = (
                f"🚨 **Pipeline Failed**\n\n"
                f"Success Rate: {results['success_rate']}\n"
                f"Failed Tasks: {', '.join(results['failed_tasks'])}\n\n"
                f"Please check the logs for more details."
            )
        else:
            # Send success message
            message = (
                f"✅ **Pipeline Completed Successfully**\n\n"
                f"All {results['total_tasks']} tasks completed successfully!\n"
                f"Total Runtime: 15 minutes"
            )

        # Use the hook directly to send message
        from airflow_lark_provider.hooks.lark_webhook_hook import LarkWebhookHook
        hook = LarkWebhookHook(lark_conn_id='lark_default')
        hook.send_message(
            message=message,
            title='Pipeline Execution Report',
            message_type='post'
        )

        return f"Sent {'failure' if results['failed_tasks'] else 'success'} notification"

send_results = PythonOperator(
    task_id='send_pipeline_results',
    python_callable=send_pipeline_results,
    dag=dag,
)

# Define task dependencies
send_simple_message >> send_rich_message >> mention_users >> announce_to_all >> sentiment_analysis

# Pipeline example workflow
[run_pipeline, sentiment_analysis] >> send_results

dag.doc_md = __doc__

def send_test_notifications():
    """Helper function to test the Lark integration"""
    from airflow_lark_provider.hooks.lark_webhook_hook import LarkWebhookHook

    # Test connection
    hook = LarkWebhookHook(lark_conn_id='lark_default')

    # Send different types of messages
    messages = [
        ("Test 1: Simple message", "This is a test message from Airflow", 'text'),
        ("Test 2: Rich message", "This is a **formatted** message with *emphasis*", 'post'),
    ]

    for title, message, msg_type in messages:
        try:
            result = hook.send_message(
                message=message,
                title=title,
                message_type=msg_type
            )
            print(f"✅ Sent: {title}")
        except Exception as e:
            print(f"❌ Failed to send: {title}")
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    # Run test function if script is executed directly
    send_test_notifications()