import base64
import json
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urlencode

from django.conf import settings
from django.urls import reverse


class DarajaConfigurationError(RuntimeError):
    pass


class DarajaGatewayError(RuntimeError):
    pass


def mask_phone(phone):
    digits = str(phone or "").strip()
    if len(digits) < 4:
        return digits
    return f"{digits[:4]}***{digits[-3:]}"


def normalize_phone(phone):
    digits = "".join(character for character in str(phone or "") if character.isdigit())
    if digits.startswith("254") and len(digits) == 12:
        return digits
    if digits.startswith("0") and len(digits) == 10:
        return "254" + digits[1:]
    if digits.startswith("7") and len(digits) == 9:
        return "254" + digits
    if digits.startswith("1") and len(digits) == 9:
        return "254" + digits
    raise ValueError("Enter a valid Kenyan Safaricom phone number.")


class DarajaClient:
    SANDBOX_AUTH_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate"
    PRODUCTION_AUTH_URL = "https://api.safaricom.co.ke/oauth/v1/generate"
    SANDBOX_STK_URL = (
        "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
    )
    PRODUCTION_STK_URL = (
        "https://api.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
    )

    def __init__(self):
        self.environment = (
            str(getattr(settings, "DARAJA_ENVIRONMENT", "sandbox")).strip().lower()
        )
        if self.environment not in {"sandbox", "production"}:
            self.environment = "sandbox"
        self.consumer_key = str(
            getattr(settings, "DARAJA_CONSUMER_KEY", "") or ""
        ).strip()
        self.consumer_secret = str(
            getattr(settings, "DARAJA_CONSUMER_SECRET", "") or ""
        ).strip()
        self.short_code = str(
            getattr(settings, "DARAJA_SHORT_CODE", "") or ""
        ).strip()
        self.passkey = str(
            getattr(settings, "DARAJA_PASSKEY", "") or ""
        ).strip()
        self.callback_base_url = str(
            getattr(settings, "DARAJA_CALLBACK_BASE_URL", "") or ""
        ).strip().rstrip("/")
        self.callback_token = str(
            getattr(settings, "DARAJA_CALLBACK_TOKEN", "") or ""
        ).strip()

    def configured(self):
        return all(
            (
                self.consumer_key,
                self.consumer_secret,
                self.short_code,
                self.passkey,
                self.callback_base_url,
                self.callback_token,
            )
        )

    def callback_url(self):
        if not self.callback_base_url or not self.callback_token:
            raise DarajaConfigurationError(
                "DARAJA_CALLBACK_BASE_URL and DARAJA_CALLBACK_TOKEN are required."
            )
        path = reverse(
            "daraja_callback",
            kwargs={"token": self.callback_token},
        )
        return f"{self.callback_base_url}{path}"

    def _request_json(self, url, payload=None, headers=None, timeout=20):
        request_headers = dict(headers or {})
        data = None
        method = "GET"
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            request_headers.setdefault("Content-Type", "application/json")
            method = "POST"
        request = urllib.request.Request(
            url,
            data=data,
            headers=request_headers,
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
                return json.loads(raw or "{}")
        except urllib.error.HTTPError as exc:
            try:
                detail = exc.read().decode("utf-8")
            except Exception:
                detail = ""
            raise DarajaGatewayError(
                f"Daraja returned HTTP {exc.code}"
                + (f": {detail[:300]}" if detail else "")
            ) from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise DarajaGatewayError("Daraja could not be reached.") from exc

    def access_token(self):
        if not self.consumer_key or not self.consumer_secret:
            raise DarajaConfigurationError(
                "DARAJA_CONSUMER_KEY and DARAJA_CONSUMER_SECRET are required."
            )
        auth_url = (
            self.PRODUCTION_AUTH_URL
            if self.environment == "production"
            else self.SANDBOX_AUTH_URL
        )
        encoded = base64.b64encode(
            f"{self.consumer_key}:{self.consumer_secret}".encode("utf-8")
        ).decode("ascii")
        response = self._request_json(
            f"{auth_url}?{urlencode({'grant_type': 'client_credentials'})}",
            headers={
                "Authorization": f"Basic {encoded}",
                "Accept": "application/json",
            },
        )
        token = str(response.get("access_token") or "").strip()
        if not token:
            raise DarajaGatewayError("Daraja did not return an access token.")
        return token

    def initiate_stk_push(self, phone, amount):
        if not self.configured():
            raise DarajaConfigurationError(
                "Live Daraja STK is not configured. Add the Daraja environment values "
                "and a secure callback URL before enabling this demo."
            )

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(
            f"{self.short_code}{self.passkey}{timestamp}".encode("utf-8")
        ).decode("ascii")
        token = self.access_token()
        payload = {
            "BusinessShortCode": self.short_code,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": str(int(amount)),
            "PartyA": phone,
            "PartyB": self.short_code,
            "PhoneNumber": phone,
            "CallBackURL": self.callback_url(),
            "AccountReference": str(
                getattr(
                    settings,
                    "DARAJA_ACCOUNT_REFERENCE",
                    "Harrison Muraya",
                )
            )[:12],
            "TransactionDesc": str(
                getattr(
                    settings,
                    "DARAJA_TRANSACTION_DESCRIPTION",
                    "Portfolio payment demo",
                )
            )[:13],
        }
        stk_url = (
            self.PRODUCTION_STK_URL
            if self.environment == "production"
            else self.SANDBOX_STK_URL
        )
        return self._request_json(
            stk_url,
            payload=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
        )
