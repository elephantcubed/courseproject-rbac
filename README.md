# RBAC in Practice: Protecting Tasks from IDOR

This Flask task manager demonstrates a role-based access control (RBAC)
retrofit. It runs in two modes:

- **Hardened mode:** standard users can manage their own tasks; admins can
  manage all tasks.
- **Baseline mode:** users must log in, but the server intentionally does not
  check task ownership or role permissions. This makes cross-user access
  reproducible for a local classroom demonstration.

The project is an educational example, not a production-ready service. The
baseline is deliberately vulnerable. Keep it on your own computer, use only
synthetic demo accounts, and never expose it to a network.

This project adapts [TaskFlow](https://github.com/JpMonestelC/task-manager-flask)
at commit `5b04032a2a6ba6bac9e9b6ac8f606f0379567454`; see [`LICENSE`](LICENSE)
for the upstream MIT license. The upstream app already included ownership
checks; the login-only baseline here is an intentionally modified teaching
comparison.

## What the security design does

| Account | Hardened-mode access |
|---|---|
| Anonymous visitor | Must log in |
| `user` | Create tasks and list/read/update/delete own tasks |
| `admin` | Create tasks, manage all tasks, and open the admin task list |
| Unknown role | Denied |

The hardened policy maps roles to permissions and checks task ownership for
standard users. These server-side checks protect direct HTTP requests as well
as actions started from the web interface. Authentication identifies the
account; authorization decides what that account may do.

The baseline preserves login but intentionally skips those authorization
decisions. Consequently, a signed-in user can read, change, or delete a task
belonging to another user. Both modes use the same local demo database so the
same request can be compared.

## Requirements

- Python 3.10 or later
- Git
- A terminal (the examples below use Windows PowerShell)

## Get the project and install dependencies

Clone the public repository and enter its folder:

```powershell
git clone https://github.com/kgajula1-stack/courseproject-rbac.git
Set-Location courseproject-rbac
```

Create a virtual environment and install the pinned packages:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, allow scripts for this
terminal only, then activate:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

The policy change applies only to the current PowerShell process. Alternatively,
run commands using the virtual environment directly, for example
`.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

### macOS or Linux

Use the equivalent commands for a POSIX shell:

```sh
git clone https://github.com/kgajula1-stack/courseproject-rbac.git
cd courseproject-rbac
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Create synthetic demo accounts

From the project directory, run:

```powershell
python seed_demo.py
```

The seeder asks for four two-digit member suffixes using hidden input, then
derives a deterministic seed as `(sum of suffixes) mod 11`. It does not store
or print the suffixes.  The seeder prints the synthetic User A, User B, and admin usernames, a shared demo
password, and the task IDs. Use those printed values in the demo steps below.

The demo database is stored at `instance/courseproject_demo.db`. Both launchers
use this same database. Do not use real accounts or real user data.

## Run the application

Open two PowerShell terminals in the project directory and activate the
virtual environment in each one. Start the hardened server in the first
terminal:

```powershell
python run_hardened.py
```

It listens at `http://127.0.0.1:5000`.

Start the intentionally vulnerable baseline in the second terminal:

```powershell
python run_baseline.py
```

It listens at `http://127.0.0.1:5001`. Both servers bind to loopback only; the
baseline also rejects requests whose source address is not loopback. Keep both
servers running while comparing behavior. Stop either server with `Ctrl+C`.

For regular use without the seeded comparison data, `python run.py` starts the
default hardened app with its regular local database configuration.

## Demo: baseline versus hardened RBAC

Use the account names, shared password, and task IDs printed by the seeder.
Do not use real accounts or data.

### 1. Show the failure in baseline mode

1. Open `http://127.0.0.1:5001` and sign in as **User A**.
2. In the address bar, open
   `http://127.0.0.1:5001/todo/update/<User-B-task-ID>`, replacing the
   placeholder with User B's task ID from the seeder.
3. The baseline displays User B's task even though User A does not own it.
4. Change the task title and submit. The baseline accepts the update.

This is an insecure direct object reference (IDOR): the client changes an
object ID, and the server fails to check whether the signed-in user may access
that object.

### 2. Replay the same request in hardened mode

1. Open `http://127.0.0.1:5000` and sign in as **User A**.
2. Open the same path using the same User B task ID:
   `http://127.0.0.1:5000/todo/update/<User-B-task-ID>`.
3. The server responds with **403 Forbidden**. User A cannot read, update, or
   delete User B's task.
4. Sign in as **User B** on the hardened server and open User B's own task.
   The title should be unchanged from its baseline edit, demonstrating that
   the denied hardened request did not alter it.

### 3. Show allowed owner and admin actions

- Sign in as User A in hardened mode and open User A's own task. It should be
  accessible and editable.
- Sign in as the admin and open
  `http://127.0.0.1:5000/todo/admin/tasks`. The admin can see tasks from both
  users and can manage either task.
- Sign in as a standard user and open that admin URL. The server should return
  **403 Forbidden**.

The key comparison is: **the baseline authenticates User A but allows access
to User B's task; hardened mode checks both the user's role permission and the
task's owner before granting access.**

## Run the tests

With the virtual environment activated, run:

```powershell
python -m unittest discover -s tests -v
```

The tests cover baseline cross-owner access, hardened cross-owner denial and
data preservation, owner and admin operations, anonymous access,
unknown-role denial, registration role assignment, the baseline loopback
restriction, seeding, and launcher configuration.

## Reset the demo database

Stop both servers first. To remove only the synthetic demo database and start
again, use PowerShell:

```powershell
if (Test-Path .\instance\courseproject_demo.db) {
    Remove-Item .\instance\courseproject_demo.db
}
python seed_demo.py
```

On macOS or Linux, the equivalent targeted commands are:

```sh
rm -f instance/courseproject_demo.db
python seed_demo.py
```

The seeder may refuse to reuse a database if the expected synthetic user or
task IDs are already occupied by different records. Reset the demo database
with the command above before reseeding.

## Code map

- `todor/authz_hardened.py` — hardened role permissions and task-owner checks
- `todor/authz_baseline.py` — intentionally omitted authorization checks
- `todor/authz.py` — selects and invokes the active policy
- `todor/todo.py` — task routes and server-side authorization call sites
- `todor/auth.py` — registration, login, and session loading
- `todor/models.py` — user roles and task ownership data
- `run_hardened.py` / `run_baseline.py` — local comparison launchers
- `seed_demo.py` — synthetic demo database seeder
- `tests/` — authorization, seeder, and launcher tests

## Limitations

This project focuses on role permissions and task ownership. It does not
implement CSRF protection, rate limiting, production secrets management, or
full deployment hardening. The `403` response for an existing but unauthorized
task is useful for this demonstration, but a production service might return
`404` to avoid revealing whether the task exists. The baseline exists only to
demonstrate the failure case and must not be deployed.
