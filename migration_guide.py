#!/usr/bin/env python
"""
Migration guide from custom Lark notification to Lark provider
"""

print("""
Lark Provider Migration Guide
=============================

If you are currently using custom HTTP operators or custom code to send notifications
to Lark/Feishu, here's how to migrate to this new provider:


## Before - Using HTTP Operator
```python
from airflow.providers.http.operators.http import SimpleHttpOperator

notify_task = SimpleHttpOperator(
    task_id='notify_lark',
    method='POST',
    http_conn_id='lark_webhook',
    endpoint='open-apis/bot/v2/hook/your_webhook_id',
    data='{"msg_type": "text", "content": {"text": "Task completed"}}',
    headers={"Content-Type": "application/json"},
)
```


## After - Using Lark Provider
```python
from airflow_lark_provider import LarkWebhookOperator

notify_task = LarkWebhookOperator(
    task_id='notify_lark',
    lark_conn_id='lark_default',
    message='Task completed',
    message_type='text',
)
```


## Before - Using Python Function
```python
def send_lark_notification(**context):
    import requests
    import json

    webhook_url = "https://open.larksuite.com/open-apis/bot/v2/hook/your_webhook_id"
    message = {
        "msg_type": "text",
        "content": {
            "text": "Task completed: " + context['ti'].dag_id
        }
    }

    response = requests.post(webhook_url, json=message)
    response.raise_for_status()

PythonOperator(
    task_id='notify',
    python_callable=send_lark_notification,
)
```


## After - Using Lark Provider
```python
from airflow_lark_provider import LarkWebhookOperator

notify_task = LarkWebhookOperator(
    task_id='notify_lark',
    lark_conn_id='lark_default',
    message='Task completed: {{ ti.dag_id }}',
    message_type='text',
)
```


## Configuration Changes

1. Replace your HTTP or Python operators with the LarkWebhookOperator
2. Configure the connection in Airflow's UI or CLI:
   - Create a new connection with type `lark_webhook`
   - Paste your webhook URL in the password field
3. Update your DAG code to use the new operator
4. Enjoy better error handling and built-in retry logic!


## Benefits

- No need to manually manage HTTP requests
- Built-in retry logic
- Support for @mentions and rich text
- Connection management instead of hardcoded URLs
- Better error messages and debugging
- Template support for dynamic messages


## Rollback

If you need to rollback, simply:
1. Comment out the LarkWebhookOperator lines
2. Reactivate your old notification code
3. The webhook URL remains the same so no changes needed on Lark side
""")