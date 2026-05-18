---
name: create-integration
description: Guide for creating a third-party integration client inside utils/integrations/. Follows the project's class-based singleton pattern with lazy initialization. Use when adding a new external service integration (AWS S3, Telegram, Stripe, Twilio, or any other provider). Trigger when the user says "add integration with", "integrate with", "create a client for", "connect to", or similar.
version: 1.0.0
color: blue
---

# Create Integration

All third-party integrations live in `utils/integrations/<provider>/client.py`. Each one is a class-based client that wraps the provider's SDK or API, reads credentials from Django settings, and exposes clean classmethods for the operations the project needs.

## Structure

```
utils/integrations/
├── __init__.py
└── <provider>/
    ├── __init__.py
    └── client.py
```

## Pattern Rules

1. **One class per provider** — named `<Provider>Client` (e.g. `S3Client`, `TelegramClient`).
2. **Lazy singleton** — use a `_client = None` class variable and a `_get_client()` classmethod that initializes it once. This avoids creating connections at import time.
3. **Only classmethods** — no instances, no `__init__`. Every public method is a `@classmethod`.
4. **Read credentials from `django.conf import settings`** — never hardcode or read `os.environ` directly.
5. **One method per operation** — keep methods focused. `upload()`, `delete()`, `send_message()` — not a generic `call()`.
6. **Return plain Python types** — `str`, `dict`, `bool`. Never return the raw SDK response object so callers don't depend on the SDK's types.

## Workflow

### Step 1: Identify the provider and operations

Ask the user (if not already clear from context):
- Which provider? (AWS S3, Telegram, Stripe, Twilio, custom HTTP API, etc.)
- Which specific operations are needed? (upload file, send message, create payment, etc.)

### Step 2: Create the folder structure

```bash
mkdir -p utils/integrations/<provider>
touch utils/integrations/<provider>/__init__.py
```

### Step 3: Create the client

Choose the pattern that fits the provider:

---

**Pattern A — SDK with lazy singleton** (AWS, Twilio, Stripe with SDK)

Use when the provider has an official Python SDK that requires initialization with credentials.

```python
from django.conf import settings


class <Provider>Client:
    _client = None

    @classmethod
    def _get_client(cls):
        if not cls._client:
            # Initialize the SDK client once
            import <sdk>
            cls._client = <sdk>.Client(
                api_key=settings.<PROVIDER>_API_KEY,
                # add other credentials as needed
            )
        return cls._client

    @classmethod
    def <operation>(cls, param: str) -> dict:
        client = cls._get_client()
        result = client.<sdk_method>(param)
        return {"id": result.id, "status": result.status}
```

---

**Pattern B — HTTP API with base URL** (Telegram, custom REST APIs)

Use when the provider has a REST API and no official SDK (or you prefer not to use it).

```python
import requests
from django.conf import settings


class <Provider>Client:
    BASE_URL = "https://api.<provider>.com/v1"

    @classmethod
    def _headers(cls) -> dict:
        return {
            "Authorization": f"Bearer {settings.<PROVIDER>_API_KEY}",
            "Content-Type": "application/json",
        }

    @classmethod
    def <operation>(cls, param: str) -> dict:
        response = requests.post(
            f"{cls.BASE_URL}/<endpoint>/",
            json={"param": param},
            headers=cls._headers(),
        )
        response.raise_for_status()
        return response.json()
```

---

**Pattern C — Module-level init** (Stripe SDK style)

Use when the SDK uses a module-level API key instead of a client instance.

```python
from django.conf import settings


class <Provider>Client:

    @classmethod
    def _init(cls):
        import <sdk>
        <sdk>.api_key = settings.<PROVIDER>_SECRET_KEY

    @classmethod
    def <operation>(cls, amount: int) -> dict:
        cls._init()
        import <sdk>
        result = <sdk>.<Resource>.create(amount=amount)
        return {"id": result.id}
```

---

### Step 4: Add env vars to `.env.example`

Append the required credentials to `.env.example`:

```bash
# <Provider>
<PROVIDER>_API_KEY=your_api_key_here
<PROVIDER>_SECRET=your_secret_here
```

### Step 5: Add settings to `config/settings/base.py`

Read the env vars through `python-decouple`:

```python
from decouple import config

# <Provider>
<PROVIDER>_API_KEY = config("<PROVIDER>_API_KEY")
<PROVIDER>_SECRET = config("<PROVIDER>_SECRET", default="")
```

### Step 6: Add the SDK to `requirements/base.txt`

If the provider has an SDK:
```
<sdk-package>>=<minimum-version>
```

If the integration uses only `requests`, it is already a transitive dependency — no need to add it.

### Step 7: Update `CLAUDE.md`

Add the new integration to the `## Stack` section:
```markdown
- **Integrations**: <Provider> (<what it's used for>)
```

---

## Known Providers — Ready-to-Use Patterns

### AWS S3

```python
import boto3
from django.conf import settings


class S3Client:
    _client = None

    @classmethod
    def _get_client(cls):
        if not cls._client:
            cls._client = boto3.client(
                "s3",
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_S3_REGION,
            )
        return cls._client

    @classmethod
    def upload(cls, file_obj, key: str, bucket: str = None) -> str:
        bucket = bucket or settings.AWS_S3_BUCKET
        cls._get_client().upload_fileobj(file_obj, bucket, key)
        return f"https://{bucket}.s3.amazonaws.com/{key}"

    @classmethod
    def delete(cls, key: str, bucket: str = None) -> None:
        bucket = bucket or settings.AWS_S3_BUCKET
        cls._get_client().delete_object(Bucket=bucket, Key=key)

    @classmethod
    def generate_presigned_url(cls, key: str, expires_in: int = 3600, bucket: str = None) -> str:
        bucket = bucket or settings.AWS_S3_BUCKET
        return cls._get_client().generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket, "Key": key},
            ExpiresIn=expires_in,
        )
```

**Env vars**: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_BUCKET`, `AWS_S3_REGION`
**SDK**: `boto3>=1.26`

---

### Telegram Bot

```python
import requests
from django.conf import settings


class TelegramClient:
    BASE_URL = "https://api.telegram.org/bot{token}/{method}"

    @classmethod
    def _url(cls, method: str) -> str:
        return cls.BASE_URL.format(token=settings.TELEGRAM_BOT_TOKEN, method=method)

    @classmethod
    def send_message(cls, chat_id: str, text: str, parse_mode: str = "HTML") -> dict:
        response = requests.post(
            cls._url("sendMessage"),
            json={"chat_id": chat_id, "text": text, "parse_mode": parse_mode},
        )
        response.raise_for_status()
        return response.json()

    @classmethod
    def send_document(cls, chat_id: str, document_url: str, caption: str = "") -> dict:
        response = requests.post(
            cls._url("sendDocument"),
            json={"chat_id": chat_id, "document": document_url, "caption": caption},
        )
        response.raise_for_status()
        return response.json()
```

**Env vars**: `TELEGRAM_BOT_TOKEN`
**SDK**: none — uses `requests` (already a transitive dep)

---

### Stripe

```python
import stripe
from django.conf import settings


class StripeClient:

    @classmethod
    def _init(cls):
        stripe.api_key = settings.STRIPE_SECRET_KEY

    @classmethod
    def create_payment_intent(cls, amount: int, currency: str = "usd", metadata: dict = None) -> dict:
        cls._init()
        intent = stripe.PaymentIntent.create(
            amount=amount,
            currency=currency,
            metadata=metadata or {},
        )
        return {"client_secret": intent.client_secret, "id": intent.id}

    @classmethod
    def retrieve_payment_intent(cls, payment_intent_id: str) -> dict:
        cls._init()
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        return {"id": intent.id, "status": intent.status, "amount": intent.amount}

    @classmethod
    def create_customer(cls, email: str, name: str = "") -> str:
        cls._init()
        customer = stripe.Customer.create(email=email, name=name)
        return customer.id
```

**Env vars**: `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`
**SDK**: `stripe>=7.0`

---

### Twilio SMS

```python
from twilio.rest import Client
from django.conf import settings


class TwilioClient:
    _client = None

    @classmethod
    def _get_client(cls):
        if not cls._client:
            cls._client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        return cls._client

    @classmethod
    def send_sms(cls, to: str, body: str) -> str:
        message = cls._get_client().messages.create(
            body=body,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to,
        )
        return message.sid
```

**Env vars**: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`
**SDK**: `twilio>=8.0`

---

## Checklist

Before considering an integration complete:

- [ ] `utils/integrations/<provider>/` folder created with `__init__.py`
- [ ] `client.py` created following the correct pattern (A, B, or C)
- [ ] All public methods return plain Python types, not SDK objects
- [ ] Credentials read from `settings`, not `os.environ`
- [ ] Env vars added to `.env.example`
- [ ] Settings added to `config/settings/base.py` using `decouple.config()`
- [ ] SDK added to `requirements/base.txt` (if applicable)
- [ ] `CLAUDE.md` updated with the new integration under `## Stack`
