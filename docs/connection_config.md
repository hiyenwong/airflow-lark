# Lark Webhook Connection Configuration

This document explains how to configure Lark webhook connections in Apache Airflow.

## Connection Fields

| Field | Description | Required | Example |
|-------|-------------|----------|---------|
| **Connection Id** | Unique identifier for this connection | Yes | `lark_default` |
| **Connection Type** | Must be `lark_webhook` | Yes | `lark_webhook` |
| **Host** | Host part of webhook URL | Optional* | `open.larksuite.com/open-apis/bot/v2/hook/abc123` |
| **Schema** | Protocol (http/https) | Optional* | `https` |
| **Password** | Full webhook URL | Alternative*** | `https://open.larksuite.com/open-apis/bot/v2/hook/abc123` |
| **Extra** | Additional configuration | Optional** | `{"path": "/open-apis/bot/v2/hook/abc123"}` |

\* Either use Host + Schema + (Optional) Extra['path'], or use Password for full URL

\** Only used when Host/Schema are provided

\*** Using Password for full URL is the recommended approach

## Configuration Examples

### Method 1: Using Password Field (Recommended)

```python
# CLI
airflow connections add 'lark_default' \
    --conn-type 'lark_webhook' \
    --conn-password 'https://open.larksuite.com/open-apis/bot/v2/hook/abc123def456'

# Environment Variable
AIRFLOW_CONN_LARK_DEFAULT='lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/abc123def456'
```

### Method 2: Using Host and Schema

```python
# CLI
airflow connections add 'lark_default' \
    --conn-type 'lark_webhook' \
    --conn-host 'open.larksuite.com/open-apis/bot/v2/hook/abc123def456' \
    --conn-schema 'https'

# With path in Extra
airflow connections add 'lark_default' \
    --conn-type 'lark_webhook' \
    --conn-host 'open.larksuite.com' \
    --conn-schema 'https' \
    --conn-extra '{"path": "/open-apis/bot/v2/hook/abc123def456"}'
```

### Method 3: Web Interface

1. Go to Admin → Connections
2. Click Create
3. Fill in the fields as shown:

**Using Password (Recommended)**:
```
Connection Id: lark_default
Connection Type: lark_webhook
Password: https://open.larksuite.com/open-apis/bot/v2/hook/abc123def456
```

**Using Host/Schema**:
```
Connection Id: lark_default
Connection Type: lark_webhook
Host: open.larksuite.com/open-apis/bot/v2/hook/abc123def456
Schema: https
```

## Multiple Bot Configuration

You can configure multiple bots for different purposes:

```bash
# Development/Test bot
airflow connections add 'lark_dev_bot' \
    --conn-type 'lark_webhook' \
    --conn-password 'https://open.larksuite.com/open-apis/bot/v2/hook/dev_webhook_id'

# Production bot
airflow connections add 'lark_prod_bot' \
    --conn-type 'lark_webhook' \
    --conn-password 'https://open.larksuite.com/open-apis/bot/v2/hook/prod_webhook_id'

# Alerts bot
airflow connections add 'lark_alerts_bot' \
    --conn-type 'lark_webhook' \
    --conn-password 'https://open.larksuite.com/open-apis/bot/v2/hook/alerts_webhook_id'
```

## Environment Variables

All connection configurations can be set using environment variables:

```bash
# Format: AIRFLOW_CONN_<UPPERCASE_CONNECTION_ID>
export AIRFLOW_CONN_LARK_DEFAULT='lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/your_webhook_id'

export AIRFLOW_CONN_LARK_DEV='lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/dev_webhook_id'

# For Docker
ENV AIRFLOW_CONN_LARK_DEFAULT='lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/your_webhook_id'
```

## Connection URL Format

The connection URL follows this format:
```
lark_webhook://[user[:password]@]host[:port]/[?extra parameters]
```

However, for Lark webhooks, we typically use:
```
lark_webhook://:@https%3A//open.larksuite.com/open-apis/bot/v2/hook/your_webhook_id
```

## Security Best Practices

1. **Never commit webhook URLs to code** - Use environment variables or secure vaults
2. **Use different bots for different environments** - Dev, Staging, Production
3. **Limit bot permissions** - Only enable necessary features
4. **Secure your Airflow UI** - Connections with webhook URLs should be protected
5. **Rotate webhook IDs if compromised** - Change webhook URLs in the Lark bot settings

## Troubleshooting

### Connection Test Fails

1. Verify the webhook URL is complete and correct
2. Check if the connection type is set to `lark_webhook`
3. Ensure the webhook URL is accessible from the Airflow server
4. Check Airflow logs for detailed error messages

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `Invalid webhook URL` | Malformed URL | Verify the webhook URL format |
| `No host or schema found` | Missing connection fields | Use Password field for full URL |
| `Connection test successful` but no message | Bot not activated | Check bot status in Lark group |

## Getting Webhook URL

1. Open your Lark/Feishu group
2. Click **Settings** → **Bots** → **Add Bot** → **Custom Bot**
3. Configure the bot with necessary permissions
4. Copy the webhook URL (it starts with `https://open.larksuite.com/open-apis/bot/v2/hook/`)

Note: Keep your webhook URL secret - anyone with this URL can send messages to your group!