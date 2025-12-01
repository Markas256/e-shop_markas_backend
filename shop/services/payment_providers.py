import os
import requests

MTN_API_URL = os.getenv('MTN_API_URL', '')
MTN_API_KEY = os.getenv('MTN_API_KEY', '')

AIRTEL_API_URL = os.getenv('AIRTEL_API_URL', '')
AIRTEL_API_KEY = os.getenv('AIRTEL_API_KEY', '')

def initiate_payment(provider: str, phone: str, amount: float, order_id: int, callback_url: str):
    """
    Initiate payment with the chosen provider.
    This is a stub. Use the provider's sandbox/production docs to implement auth and payloads.
    Should return a dict with at least {'reference': 'provider_reference'} or raise on error.
    """
    data = {
        "phone": phone,
        "amount": str(amount),
        "order_id": order_id,
        "callback_url": callback_url,
    }
    if provider == "mtn":
        # Example: POST to MTN collection endpoint
        resp = requests.post(f"{MTN_API_URL}/collection", json=data, headers={"Authorization": f"Bearer {MTN_API_KEY}"})
        resp.raise_for_status()
        return resp.json()
    elif provider == "airtel":
        resp = requests.post(f"{AIRTEL_API_URL}/collection", json=data, headers={"Authorization": f"Bearer {AIRTEL_API_KEY}"})
        resp.raise_for_status()
        return resp.json()
    else:
        raise ValueError("Unsupported provider")

def validate_webhook(provider: str, request):
    """
    Validate webhook signature or token. Provider-specific.
    For now returns True (NOT secure) — implement signature verification per provider docs.
    """
    return True
