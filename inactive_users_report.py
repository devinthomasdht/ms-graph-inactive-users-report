import requests
import os
from dotenv import load_dotenv

load_dotenv()

tenant_id = os.getenv("TENANT_ID")
client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")

token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"

token_data = {
    "grant_type": "client_credentials",
    "client_id": client_id,
    "client_secret": client_secret,
    "scope": "https://graph.microsoft.com/.default"
}

response = requests.post(token_url, data=token_data)
access_token = response.json()["access_token"]

print("Token received successfully")

headers = {
    "Authorization": f"Bearer {access_token}"
}

users_url = "https://graph.microsoft.com/v1.0/users?$select=id,displayName,userPrincipalName,signInActivity"

users_response = requests.get(users_url, headers=headers)
users = users_response.json()["value"]

print(f"Pulled {len(users)} users")

from datetime import datetime, timedelta, timezone

cutoff = datetime.now(timezone.utc) - timedelta(days=90)
inactive_users = []

for user in users:
    sign_in_info = user.get("signInActivity")
    last_login = sign_in_info.get("lastSignInDateTime") if sign_in_info else None

    if last_login is None:
        inactive_users.append(user)
    else:
        last_login_date = datetime.strptime(last_login, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        if last_login_date < cutoff:
            inactive_users.append(user)

print(f"Found {len(inactive_users)} inactive users")

for user in inactive_users:
    manager_url = f"https://graph.microsoft.com/v1.0/users/{user['id']}/manager"
    manager_response = requests.get(manager_url, headers=headers)

    if manager_response.status_code == 200:
        user["managerName"] = manager_response.json().get("displayName", "No manager listed")
    else:
        user["managerName"] = "No manager listed"

for user in inactive_users:
    print(f"{user.get('displayName')} - Manager: {user.get('managerName')}")

import csv

with open("inactive_users_report.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Display Name", "User Principal Name", "Last Sign In", "Manager"])

    for user in inactive_users:
        sign_in_info = user.get("signInActivity")
        last_login = sign_in_info.get("lastSignInDateTime") if sign_in_info else "Never signed in"

        writer.writerow([
            user.get("displayName"),
            user.get("userPrincipalName"),
            last_login,
            user.get("managerName")
        ])

print("Report exported to inactive_users_report.csv")