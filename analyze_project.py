import os
import sys


def get_full_project_details(start_path="."):
    """Get complete project structure for sharing"""

    print("\n" + "=" * 70)
    print("📁 PROJECT STRUCTURE REPORT")
    print("=" * 70)

    # Get absolute path
    abs_path = os.path.abspath(start_path)
    print(f"\n📍 Project Path: {abs_path}")
    print(f"📂 Project Name: {os.path.basename(abs_path)}")

    # Python version info
    print(f"\n🐍 Python Version: {sys.version}")

    # List all files and structure
    print("\n📂 DIRECTORY STRUCTURE:")
    print("-" * 70)

    def print_tree(path, indent="", last=True, max_depth=4, depth=0):
        if depth > max_depth:
            return

        try:
            items = [item for item in os.listdir(path)
                     if not item.startswith('.')
                     and item not in ['__pycache__', '.git', 'venv', 'env', '.idea', 'node_modules', 'dist', 'build']]

            # Sort directories first, then files
            dirs = sorted([item for item in items if os.path.isdir(os.path.join(path, item))])
            files = sorted([item for item in items if os.path.isfile(os.path.join(path, item))])
            items = dirs + files

        except PermissionError:
            return

        for i, item in enumerate(items):
            is_last = (i == len(items) - 1)
            current_prefix = "└── " if is_last else "├── "

            item_path = os.path.join(path, item)

            if os.path.isdir(item_path):
                print(f"{indent}{current_prefix}📁 {item}/")
                next_indent = indent + ("    " if is_last else "│   ")
                print_tree(item_path, next_indent, is_last, max_depth, depth + 1)
            else:
                # Get file size
                size = os.path.getsize(item_path)
                size_str = f"({size} bytes)" if size < 1024 else f"({size / 1024:.1f} KB)" if size < 1048576 else f"({size / 1048576:.1f} MB)"
                print(f"{indent}{current_prefix}📄 {item} {size_str}")

    print_tree(start_path, max_depth=3)

    # Find important files
    print("\n" + "=" * 70)
    print("🔍 IMPORTANT FILES CHECK:")
    print("-" * 70)

    important_files = {
        'requirements.txt': '📦 Dependencies',
        'setup.py': '⚙️ Setup script',
        'pyproject.toml': '📋 Project config',
        'Pipfile': '🎯 Pipenv config',
        'poetry.lock': '📚 Poetry lock',
        'main.py': '🚀 Main entry point',
        'app.py': '🌐 App entry point',
        'manage.py': '🔧 Django management',
        'wsgi.py': '🌍 WSGI config',
        'asgi.py': '⚡ ASGI config',
        'settings.py': '⚙️ Settings',
        'config.py': '🔐 Config file',
        '.env': '🔑 Environment variables',
        'docker-compose.yml': '🐳 Docker compose',
        'Dockerfile': '🐋 Docker config',
        'Makefile': '🔨 Make commands',
        'README.md': '📖 Documentation'
    }

    found_files = []
    for root, dirs, files in os.walk(start_path):
        for file in files:
            if file in important_files:
                rel_path = os.path.relpath(os.path.join(root, file), start_path)
                if rel_path != '.':
                    found_files.append((file, rel_path))

    if found_files:
        for file, path in found_files:
            icon = important_files.get(file, '📄')
            print(f"{icon} {file} → {path}")
    else:
        print("⚠️ No common project files found")

    # Python file analysis
    print("\n" + "=" * 70)
    print("🐍 PYTHON FILES SUMMARY:")
    print("-" * 70)

    py_files = []
    for root, dirs, files in os.walk(start_path):
        for file in files:
            if file.endswith('.py') and not file.startswith('__') and file != 'project_structure.py':
                py_files.append(file)

    if py_files:
        print(f"Found {len(py_files)} Python files:")
        for file in py_files[:20]:  # Show first 20
            print(f"  • {file}")
        if len(py_files) > 20:
            print(f"  ... and {len(py_files) - 20} more")
    else:
        print("⚠️ No Python files found!")

    # Check for virtual environment
    print("\n" + "=" * 70)
    print("🔧 ENVIRONMENT CHECK:")
    print("-" * 70)

    venv_dirs = ['venv', 'env', '.venv', 'virtualenv', 'venv_py']
    has_venv = any(os.path.exists(os.path.join(start_path, venv)) for venv in venv_dirs)

    if has_venv:
        print("✅ Virtual environment detected")
    else:
        print("⚠️ No virtual environment found")

    print("\n" + "=" * 70)
    print("📋 NEXT STEPS - WHAT I NEED TO KNOW:")
    print("-" * 70)
    print("1. What type of project is this? (Web app, API, Data science, etc.)")
    print("2. What errors/issues are you facing?")
    print("3. What do you want to fix/correct?")
    print("=" * 70 + "\n")


# Run the analysis
if __name__ == "__main__":
    # You can change this path to your project path
    project_path = input("Enter project path (or press Enter for current directory): ").strip()
    if not project_path:
        project_path = "."

    if os.path.exists(project_path):
        get_full_project_details(project_path)
    else:
        print(f"❌ Path not found: {project_path}")