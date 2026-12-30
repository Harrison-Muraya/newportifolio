# Daraja STK Push Configuration

The portfolio includes a backend-only Safaricom Daraja STK Push integration. The live form does not send or claim a payment until the server has a complete configuration and receives a matching callback.

## Required environment values

Set these in the deployment environment or private `.env`, never in JavaScript or source control:

- `DARAJA_ENVIRONMENT`: `sandbox` or `production`
- `DARAJA_CONSUMER_KEY`
- `DARAJA_CONSUMER_SECRET`
- `DARAJA_SHORT_CODE`
- `DARAJA_PASSKEY`
- `DARAJA_CALLBACK_BASE_URL`: public HTTPS origin used by Daraja
- `DARAJA_CALLBACK_TOKEN`: random high-entropy token embedded in the callback path

Optional display values:

- `DARAJA_ACCOUNT_REFERENCE`
- `DARAJA_TRANSACTION_DESCRIPTION`

## Callback verification

Only a callback using the configured secret token is accepted. A transaction is marked successful only when:

1. The callback resolves a matching `MerchantRequestID` or `CheckoutRequestID`.
2. The callback `ResultCode` is exactly `0`.
3. The callback metadata is received.

The UI status endpoint reads the persisted status; it cannot mark a payment successful. Test and sandbox callbacks can still be absent or delayed, so the interface keeps the transaction pending until confirmation.

## PayPal direction

The Daraja implementation is deliberately separate from provider selection. PayPal should be added behind a provider interface only after credentials and sandbox callbacks are available. Do not report PayPal as integrated until its own implementation and verification tests pass.
