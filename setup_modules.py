"""
Quick setup script to create real-time modules
"""

import os
import sys

# Get the current script directory
script_dir = os.path.dirname(os.path.abspath(__file__))
impl_dir = os.path.join(script_dir, 'implementaion')

print(f"📁 Script directory: {script_dir}")
print(f"📁 Implementation directory: {impl_dir}")

# Check if implementation directory exists
if not os.path.exists(impl_dir):
    print(f"❌ Error: {impl_dir} does not exist!")
    print("\nAvailable directories:")
    for item in os.listdir(script_dir):
        if os.path.isdir(os.path.join(script_dir, item)):
            print(f"  - {item}")
    sys.exit(1)

# Create __init__.py to make it a Python package
init_file = os.path.join(impl_dir, '__init__.py')

try:
    with open(init_file, 'w') as f:
        f.write('# Implementation module\n')
    print(f"✅ Created {init_file}")
except Exception as e:
    print(f"❌ Error creating __init__.py: {e}")
    sys.exit(1)

# Check if real-time modules exist
modules_to_check = [
    'real_time_predictor.py',
    'decision_framework.py', 
    'news_integrator.py'
]

print("\n🔍 Checking modules:")
all_exist = True
for module in modules_to_check:
    module_path = os.path.join(impl_dir, module)
    if os.path.exists(module_path):
        size = os.path.getsize(module_path)
        print(f"✅ {module} exists ({size} bytes)")
        
        # Check if file has content
        if size < 100:
            print(f"   ⚠️  Warning: File seems too small, might be empty")
            all_exist = False
    else:
        print(f"❌ {module} NOT FOUND")
        all_exist = False

if all_exist:
    print("\n✨ All modules exist! Now restart your dashboard.")
else:
    print("\n⚠️  Some modules are missing or too small.")
    print("Run create_realtime_modules.py to create them.")
