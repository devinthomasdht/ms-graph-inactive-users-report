# MS Graph Inactive User Report

Automated Python script that authenticates to Microsoft Graph, identifies inactive Entra ID accounts, enriches each one with manager data, and generates an audit ready CSV report.

## The Business Problem

Stale user accounts are a real security risk. Every account that nobody has logged into in months is a door that's still unlocked, and most organizations have no reliable way to find them without someone manually clicking through the admin portal one user at a time. That doesn't scale, and it's exactly the kind of task companies expect an IAM engineer to automate.

## What I Built

A Python script that:

* Authenticates to Microsoft Graph using an app registration and client credentials flow, no human login required
* Pulls the full list of users from an Entra ID tenant along with sign in activity
* Flags any account that has never signed in or hasn't signed in for 90 or more days
* Looks up each flagged user's manager so the report is immediately actionable
* Exports everything into a clean CSV that a non technical reviewer can open in Excel

## Architecture

```
Python script
    -> authenticates to Entra ID (client credentials flow)
    -> receives access token
    -> calls MS Graph /users endpoint
    -> filters for inactive accounts
    -> calls MS Graph /users/{id}/manager for each flagged account
    -> exports results to CSV
```

## Tools and Platforms

* Microsoft Entra ID (app registration, API permissions)
* Microsoft Graph API
* Python 3.14
* `requests` library for HTTP calls
* `python-dotenv` for secure credential handling
* VS Code

## Setup Walkthrough

### 1. Entra ID App Registration

Registered an app in Entra ID to give the script its own identity, separate from any personal login.

![Tenant confirmed](screenshots/00_entra_tenant_confirmed.png)
![App registration created](screenshots/01_entra_app_registration_created.png)

### 2. Client Secret and API Permissions

Created a client secret and granted `User.Read.All` at the application level, with admin consent.

![Client secret generated](screenshots/02_client_secret_generated.png)
![API permissions before consent](screenshots/03_api_permissions_before_consent.png)
![Admin consent granted](screenshots/04_admin_consent_granted.png)

## Troubleshooting

Real engineering work involves hitting errors and working through them. Here are four issues I ran into during this build, what caused them, and how I resolved each one.

**Issue 1: Directory navigation error**

Tried to `cd` into a folder that didn't exist relative to where I was actually standing in the terminal. The error message pointed directly at the path mismatch, and the fix was navigating up a level first before creating the new project folder.

![Path not found](screenshots/05_error_path_not_found_troubleshooting.png)
![Fixed directory](screenshots/06_error_fixed_correct_directory.png)

**Issue 2: Python not installed**

`python --version` and `pip install requests` both failed with "term not recognized," since Python had never been installed on this particular VM. Installed Python with the Add to PATH option checked, then had to fully restart VS Code, not just open a new terminal tab, since VS Code had already cached the old PATH before the install happened.

![Python not installed](screenshots/07_error_python_not_installed.png)
![Python installed confirmed](screenshots/08_python_installed_confirmed.png)
![pip install requests success](screenshots/09_pip_install_requests_success.png)

**Issue 3: f-string syntax error**

Accidentally typed the literal tenant ID value inside an f-string's curly braces instead of referencing the `tenant_id` variable by name. Python tried to evaluate the ID as a math expression and threw a syntax error. Fixed by putting the variable name back inside the braces.

![f-string syntax error](screenshots/10_error_fstring_syntax.png)
![Token auth success](screenshots/11_token_auth_success.png)

**Issue 4: Missing API permission**

The script authenticated fine but crashed with a `KeyError` when pulling users, since the API response didn't contain the expected data. Printed the raw response and found Microsoft's actual error message: the app was missing `AuditLog.Read.All`, a separate, more sensitive permission required specifically to read sign in activity, on top of the basic `User.Read.All` already granted. Added the permission, granted consent again, and the pull succeeded.

![Missing AuditLog permission error](screenshots/12_error_missing_auditlog_permission.png)
![Users pulled with sign in data](screenshots/13_users_pulled_with_signin_data.png)

## Results

![Inactive users filtered](screenshots/14_inactive_users_filtered.png)
![Manager lookup complete](screenshots/15_manager_lookup_complete.png)
![Final CSV report output](screenshots/16_final_csv_report_output.png)

Out of 7 test users in the tenant, the script correctly identified 3 inactive accounts, flagged for having no recorded sign in activity, and successfully enriched the report with manager data for each one.

## Security Note

The client ID, tenant ID, and client secret used during development were removed from the script after initial testing and moved into a `.env` file, which is excluded from this repository through `.gitignore`. The script now reads all three values through environment variables using `python-dotenv`, so no credentials are hardcoded anywhere in the committed code.

![Secrets moved to env file](screenshots/17_secrets_moved_to_env_file.png)

## What I'd Do Differently at Scale

* Add pagination handling for tenants with more than one page of users, since the default Graph response caps results per call
* Move the client secret to a proper secrets manager, like Azure Key Vault, instead of a local `.env` file
* Schedule the script to run automatically on a recurring basis and send the report by email instead of running it manually
* Add retry logic and rate limit handling for the manager lookup loop, since it makes one API call per flagged user
* Log results to a database instead of overwriting a single CSV, so historical trends can be tracked over time

## Resume Bullet

Built Python based MS Graph API integration identifying inactive Entra ID accounts across the tenant; automated remediation reporting with manager lookup and CSV export, reducing manual audit prep time from hours to minutes.
