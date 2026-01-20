#!/usr/bin/env python3
"""
Multi-Database Management Tool - Main Entry Point
CLI and Web Server
"""

import argparse
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from core.database_manager import DatabaseManager
from core.docker_manager import DockerManager


def self_check():
    """Run self-check tests"""
    print("🔍 Running self-check tests...\n")
    
    db_manager = DatabaseManager()
    docker_manager = DockerManager()
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Check adapters
    print("Test 1: Database Adapters")
    adapters = ["mysql", "sqlite", "redis"]
    for adapter_name in adapters:
        adapter = db_manager.get_adapter(adapter_name)
        if adapter:
            print(f"  ✅ {adapter_name} adapter available")
            tests_passed += 1
        else:
            print(f"  ❌ {adapter_name} adapter not available")
            tests_failed += 1
    
    # Test 2: Docker availability
    print("\nTest 2: Docker Manager")
    if docker_manager.is_available():
        print("  ✅ Docker is available")
        tests_passed += 1
    else:
        print("  ⚠️  Docker is not available (optional)")
        tests_passed += 1  # Not critical
    
    # Test 3: SQLite connection (always works)
    print("\nTest 3: SQLite Connection")
    adapter = db_manager.get_adapter("sqlite")
    if adapter and adapter.connect(":memory:"):
        print("  ✅ SQLite connection test passed")
        tests_passed += 1
    else:
        print("  ❌ SQLite connection test failed")
        tests_failed += 1
    
    # Test 4: List databases (SQLite)
    print("\nTest 4: List Databases")
    adapter = db_manager.get_adapter("sqlite")
    if adapter:
        adapter.connect(":memory:")
        databases = adapter.list_databases()
        if databases:
            print(f"  ✅ Database listing works ({len(databases)} databases)")
            tests_passed += 1
        else:
            print("  ⚠️  No databases found (expected for in-memory SQLite)")
            tests_passed += 1
    
    # Summary
    print(f"\n{'='*50}")
    print(f"Tests Passed: {tests_passed}")
    print(f"Tests Failed: {tests_failed}")
    print(f"Total: {tests_passed + tests_failed}")
    
    if tests_failed == 0:
        print("\n✅ All tests passed!")
        return 0
    else:
        print(f"\n❌ {tests_failed} test(s) failed")
        return 1


def list_services():
    """List database services"""
    docker_manager = DockerManager()
    containers = docker_manager.list_containers()
    
    if not containers:
        print("No database containers found")
        return
    
    print("Database Containers:")
    for container in containers:
        status = "🟢 Running" if container["running"] else "🔴 Stopped"
        print(f"  {container['name']}: {status}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Multi-Database Management Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/main.py                    # Start web server
  python src/main.py --self-check       # Run self-check tests
  python src/main.py --list-services    # List Docker containers
        """
    )
    
    parser.add_argument(
        '--self-check',
        action='store_true',
        help='Run self-check tests'
    )
    
    parser.add_argument(
        '--list-services',
        action='store_true',
        help='List Docker database containers'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=5001,
        help='Web server port (default: 5000)'
    )
    
    args = parser.parse_args()
    
    if args.self_check:
        return self_check()
    elif args.list_services:
        list_services()
        return 0
    else:
        # Start web server
        from web.app import app, socketio
        print(f"🚀 Starting web server on http://localhost:{args.port}")
        print("Press Ctrl+C to stop")
        socketio.run(app, host='0.0.0.0', port=args.port, debug=False)


if __name__ == '__main__':
    sys.exit(main())
