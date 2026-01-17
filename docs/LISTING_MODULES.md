# 📋 Listing Modules - Guide

## Overview

Phoenix Framework provides two ways to list modules:

1. **Installed modules** - Shows modules that are currently installed and can be run
2. **Available modules** - Shows all modules in the workspace, whether installed or not

---

## 🔍 Commands

### 1. List Installed Modules (Default)

```bash
job-server list-modules
```

**Shows:** Only modules that are installed via `pip install -e .`

**Output:**
```
📦 Installed Phoenix Modules:

  1. hello-world ✓
     Module: hello_world.jobs
     Status: Installed

  2. analytics ✓
     Module: analytics_module.jobs
     Status: Installed

Total: 2 installed module(s)

💡 Usage:
  Run all:          job-server worker
  Run specific:     job-server worker --modules hello-world
  Run multiple:     job-server worker --modules hello-world,analytics
```

---

### 2. List Available Modules (Installed + Not Installed)

```bash
job-server list-modules --available
# or
job-server list-modules -a
```

**Shows:** ALL modules in the workspace, with installation status

**Output:**
```
📦 Available Phoenix Modules:

📁 Project: my-project (src/my-project)

  1. hello-world
     Status: ✓ Installed
     Version: 0.1.0
     Components: Jobs, API, CLI
     Location: src/my-project/modules/hello-world

  2. analytics
     Status: ○ Not installed
     Version: 0.1.0
     Components: Jobs, API, Migrations
     Location: src/my-project/modules/analytics
     Install: cd src/my-project/modules/analytics && uv pip install -e .

  3. user-management
     Status: ○ Not installed
     Version: 0.1.0
     Components: Jobs, API, Migrations
     Location: src/my-project/modules/user-management
     Install: cd src/my-project/modules/user-management && uv pip install -e .


Total: 3 module(s) available

💡 To install all modules:
   cd src/my-project && make install
```

---

### 3. List Modules in Specific Project

```bash
job-server list-modules --available --project my-project
# or
job-server list-modules -a -p my-project
```

**Shows:** Only modules from the specified project

---

## 📊 Comparison

| Command | Shows | Requires Installation |
|---------|-------|----------------------|
| `job-server list-modules` | Installed only | ✅ Yes |
| `job-server list-modules --available` | All (installed + not installed) | ❌ No |
| `job-server list-modules -a -p my-project` | All in specific project | ❌ No |

---

## 🎯 Use Cases

### Use Case 1: Check What Can Be Run

```bash
# See what workers can actually run
job-server list-modules
```

### Use Case 2: See All Available Modules

```bash
# After creating modules but before installing
job-server new-module analytics
job-server new-module payments

# See them without installing
job-server list-modules --available
```

### Use Case 3: Check Installation Status

```bash
# See which modules need installation
job-server list-modules -a

# Output shows:
#   hello-world:     ✓ Installed
#   analytics:       ○ Not installed (with install command)
#   user-management: ○ Not installed (with install command)
```

### Use Case 4: Multiple Projects

```bash
# List modules from specific project
job-server list-modules -a -p user-service
job-server list-modules -a -p payment-service
job-server list-modules -a -p analytics-service
```

---

## 💡 Module Information Displayed

### Installed Modules

```
1. hello-world ✓
   Module: hello_world.jobs
   Status: Installed
```

### Available Modules (Not Installed)

```
2. analytics
   Status: ○ Not installed
   Version: 0.1.0
   Components: Jobs, API, Migrations
   Location: src/my-project/modules/analytics
   Install: cd src/my-project/modules/analytics && uv pip install -e .
```

**Components Detected:**
- **Jobs** - Always present (mandatory)
- **API** - If has API routes
- **CLI** - If has CLI commands  
- **Migrations** - If has migrations directory

---

## 🔧 Workflow Examples

### Workflow 1: After Creating Project

```bash
# 1. Create project
job-server new-project my-project

# 2. Check available modules (includes sample)
cd src/my-project
job-server list-modules --available

# Output shows:
#   hello-world: ○ Not installed

# 3. Install all
make install

# 4. Check installed
job-server list-modules

# Output shows:
#   hello-world: ✓ Installed
```

### Workflow 2: During Development

```bash
# 1. Create new module
job-server new-module analytics

# 2. See it's available but not installed
job-server list-modules -a
#   analytics: ○ Not installed

# 3. Install it
cd modules/analytics
uv pip install -e .
cd ../..

# 4. Confirm installation
job-server list-modules
#   analytics: ✓ Installed
```

### Workflow 3: Multi-Project Workspace

```bash
# Workspace with multiple projects
workspace/
  src/
    user-service/
    payment-service/
    analytics-service/

# List all available modules across all projects
job-server list-modules -a

# Output:
# 📁 Project: user-service (src/user-service)
#   1. authentication
#   2. profile
#
# 📁 Project: payment-service (src/payment-service)
#   1. billing
#   2. invoice
#
# 📁 Project: analytics-service (src/analytics-service)
#   1. tracking
#   2. reports
```

---

## 🚨 Common Scenarios

### Scenario: No Modules Installed

```bash
$ job-server list-modules

📦 Installed Phoenix Modules:

  ⚠️  No modules installed.
     Run 'job-server list-modules --available' to see available modules.
     Run 'job-server new-module my-module' to create one.
```

### Scenario: Modules Available But Not Installed

```bash
$ job-server list-modules -a

📦 Available Phoenix Modules:

📁 Project: my-project (src/my-project)

  1. analytics
     Status: ○ Not installed
     Install: cd src/my-project/modules/analytics && uv pip install -e .

  2. user-management
     Status: ○ Not installed
     Install: cd src/my-project/modules/user-management && uv pip install -e .

Total: 2 module(s) available

💡 To install all modules:
   cd src/my-project && make install
```

### Scenario: Mixed (Some Installed, Some Not)

```bash
$ job-server list-modules -a

📦 Available Phoenix Modules:

📁 Project: my-project (src/my-project)

  1. hello-world
     Status: ✓ Installed
     Version: 0.1.0
     Components: Jobs, API, CLI

  2. analytics
     Status: ○ Not installed
     Version: 0.1.0
     Components: Jobs, API, Migrations
     Install: cd src/my-project/modules/analytics && uv pip install -e .

Total: 2 module(s) available

💡 To install all modules:
   cd src/my-project && make install
```

---

## 🔍 Behind the Scenes

### How It Works

#### Installed Modules
1. Uses `importlib.metadata.entry_points()`
2. Looks for `job_server.jobs` group
3. Shows modules that are actually installed

#### Available Modules
1. Scans `src/*/modules/` directories
2. Reads `pyproject.toml` from each module
3. Checks installation status
4. Shows all modules regardless of installation

---

## 📝 Quick Reference

```bash
# Show installed modules only
job-server list-modules

# Show all modules (installed + not installed)
job-server list-modules --available
job-server list-modules -a

# Show modules in specific project
job-server list-modules -a -p my-project
job-server list-modules --available --project my-project

# Install all modules in a project
cd src/my-project
make install

# Install specific module
cd modules/analytics
uv pip install -e .
```

---

## ✅ Benefits

1. **See before installing** - View all available modules without installation
2. **Check status** - Know which modules are installed vs available
3. **Easy installation** - Get exact install commands for each module
4. **Multi-project support** - Works across multiple projects
5. **Component detection** - See what each module includes (API, CLI, etc.)

---

**Now you can see all modules without installing them first! 🎯**
