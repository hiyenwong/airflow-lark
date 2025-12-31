# Lark Provider Setup Guide for Apache Airflow

This guide will walk you through setting up the Lark (Feishu) provider for Apache Airflow.

## Prerequisites

- Apache Airflow 2.0.0 or higher
- Python 3.8 or higher
- Active Lark/Feishu account with admin access to a group

## Quick Start

### 1. Install the Provider

```bash
# Install from PyPI (when available)
pip install airflow-lark-provider

# Or install from source
pip install -e .

# Or with development dependencies
pip install -e .[dev]
```

### 2. Create a Lark Bot

1. Open Lark/Feishu and go to your target group
2. Click **Group Settings** → **Bots** → **Add Custom Bot**
3. Configure the bot:
   - Name: "Airflow Bot"
   - Security Settings: Enable webhook signature (optional but recommended)
   - Features: Enable send messages
4. Copy the webhook URL (starts with `https://open.larksuite.com/open-apis/bot/v2/hook/`)

### 3. Configure Airflow Connection

Using Airflow CLI:
```bash
airflow connections add 'lark_default' \
    --conn-type 'lark_webhook' \
    --conn-password 'YOUR_WEBHOOK_URL_HERE'
```

Using Airflow UI:
1. Navigate to **Admin** → **Connections**
2. Click **Create**
3. Set:
   - **Connection Id**: `lark_default`
   - **Connection Type**: `lark_webhook`
   - **Password**: Your webhook URL
4. Save

### 4. Test the Connection

```bash
# Run the test script
python test_connection.py

# Or with connection verification
python test_connection.py connection
```

### 5. Use in Your DAG

```python
from airflow import DAG
from airflow.utils.dates import days_ago
from airflow_lark_provider import LarkWebhookOperator

with DAG(
    dag_id='notify_via_lark',
    start_date=days_ago(1),
    schedule_interval=None,
) as dag:

    notify = LarkWebhookOperator(
        task_id='send_notification',
        lark_conn_id='lark_default',
        message='Hello from Airflow!',
        message_type='text',
    )
```

## Advanced Configuration

### Multiple Lark Bots

You can configure multiple connections for different teams or environments:

```bash
# Development
airflow connections add 'lark_dev_bot' \
    --conn-type 'lark_webhook' \
    --conn-password 'https://open.larksuite.com/open-apis/bot/v2/hook/DEV_BOT_ID'

# Production
airflow connections add 'lark_prod_bot' \
    --conn-type 'lark_webhook' \
    --conn-password 'https://open.larksuite.com/open-apis/bot/v2/hook/PROD_BOT_ID'
```

### Environment Variables

You can also use environment variables:
```bash
export AIRFLOW_CONN_LARK_DEFAULT='lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/YOUR_ID'
```

### Docker / Docker Compose

Add to your Dockerfile:
```dockerfile
RUN pip install airflow-lark-provider
```

Or in docker-compose.yml:
```yaml
services:
  airflow-webserver:
    image: apache/airflow:2.x.x
    environment:
      - AIRFLOW_CONN_LARK_DEFAULT=lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/YOUR_ID
```

## Troubleshooting

### Connection Test Failed

1. Verify the webhook URL is complete and correct
2. Ensure the bot is enabled in the Lark group
3. Check if the webhook URL is accessible from Airflow
4. Review Airflow logs for detailed error messages

### Messages Not Sending

1. Check the connection configuration in Airflow
2. Verify the bot has permission to send messages
3. Ensure the webhook URL hasn't changed
4. Try using the command line test first

### Rate Limiting

Lark has rate limits for bot messages. If you hit limits:
- Add delays between messages
- Use a single message instead of multiple
- Consider using a message queue

## Best Practices

1. **Use Different Connections**: Create separate connections for different environments
2. **Secure Your Webhook URL**: Don't expose webhook URLs in code or logs
3. **Error Handling**: The provider includes retries, but consider adding task retries in Airflow
4. **Message Formatting**: Use templates for consistent message formatting
5. **Monitoring**: Set up monitoring for failed message deliveries

## Example Use Cases

- Notify team when a data pipeline completes
- Alert on DAG failures
- Send daily reports
- Inform about scheduled maintenance
- Celebrate successful deployments

## Links

- [Lark Bot Documentation](https://open.larksuite.com/document/client-docs/bot-v3/add-custom-bot?lang=en-US)
- [Airflow Connections Documentation](https://airflow.apache.org/docs/apache-airflow/stable/concepts/connections.html)
- [GitHub Repository](https://github.com/yourusername/airflow-lark-provider)

## Support

For issues or questions:
1. Check this guide and the main README
2. Run the connection test script
3. Create an issue on the GitHub repository