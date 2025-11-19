#!/usr/bin/env python3
"""
Deployment verification script for NewsDetector
Tests all critical components to ensure deployment is working correctly
"""

import asyncio
import aiohttp
import time
from typing import Dict, List


class DeploymentChecker:
    def __init__(self, base_url: str = "http://localhost"):
        self.base_url = base_url
        self.results: Dict[str, bool] = {}

    async def test_health_check(self) -> bool:
        """Test backend health check"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}:8000/health") as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("status") == "healthy"
                    return False
        except Exception as e:
            print(f"Health check failed: {e}")
            return False

    async def test_frontend(self) -> bool:
        """Test frontend accessibility"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}:3000") as response:
                    return response.status == 200
        except Exception as e:
            print(f"Frontend check failed: {e}")
            return False

    async def test_api_docs(self) -> bool:
        """Test API documentation"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}:8000/docs") as response:
                    return response.status == 200
        except Exception as e:
            print(f"API docs check failed: {e}")
            return False

    async def test_user_registration(self) -> bool:
        """Test user registration"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}:8000/api/v1/auth/register",
                    json={
                        "email": f"test{int(time.time())}@example.com",
                        "password": "testpassword123"
                    }
                ) as response:
                    return response.status == 200
        except Exception as e:
            print(f"User registration check failed: {e}")
            return False

    async def test_database_connection(self) -> bool:
        """Test database connection via API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}:8000/api/v1/auth/register",
                    json={
                        "email": f"dbtest{int(time.time())}@example.com",
                        "password": "testpassword123"
                    }
                ) as response:
                    if response.status == 200:
                        # Successfully created user, DB connection works
                        return True
                    return False
        except Exception as e:
            print(f"Database connection check failed: {e}")
            return False

    async def test_platform_creation(self) -> bool:
        """Test platform source creation"""
        try:
            # First create a user
            async with aiohttp.ClientSession() as session:
                register_response = await session.post(
                    f"{self.base_url}:8000/api/v1/auth/register",
                    json={
                        "email": f"platformtest{int(time.time())}@example.com",
                        "password": "testpassword123"
                    }
                )

                if register_response.status != 200:
                    return False

                # Login to get token
                login_response = await session.post(
                    f"{self.base_url}:8000/api/v1/auth/login",
                    data={
                        "username": f"platformtest{int(time.time())}@example.com",
                        "password": "testpassword123"
                    }
                )

                if login_response.status != 200:
                    return False

                token_data = await login_response.json()
                token = token_data.get("access_token")

                if not token:
                    return False

                # Test platform creation
                platform_response = await session.post(
                    f"{self.base_url}:8000/api/v1/platforms/",
                    json={
                        "platform": "youtube",
                        "keyword": "test deployment",
                        "enabled": True
                    },
                    headers={"Authorization": f"Bearer {token}"}
                )

                return platform_response.status == 200

        except Exception as e:
            print(f"Platform creation check failed: {e}")
            return False

    async def run_all_tests(self) -> Dict[str, bool]:
        """Run all deployment tests"""
        tests = [
            ("Backend Health Check", self.test_health_check),
            ("Frontend Accessibility", self.test_frontend),
            ("API Documentation", self.test_api_docs),
            ("User Registration", self.test_user_registration),
            ("Database Connection", self.test_database_connection),
            ("Platform Creation", self.test_platform_creation),
        ]

        print("Starting deployment verification...")
        print("=" * 50)

        for test_name, test_func in tests:
            print(f"Testing {test_name}...", end=" ")
            try:
                result = await test_func()
                self.results[test_name] = result
                if result:
                    print("✅ PASS")
                else:
                    print("❌ FAIL")
            except Exception as e:
                print(f"❌ ERROR: {e}")
                self.results[test_name] = False

        return self.results

    def print_summary(self):
        """Print test results summary"""
        print("\n" + "=" * 50)
        print("DEPLOYMENT VERIFICATION SUMMARY")
        print("=" * 50)

        total_tests = len(self.results)
        passed_tests = sum(1 for result in self.results.values() if result)

        for test_name, result in self.results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name:<30} {status}")

        print("\n" + "=" * 50)
        print(f"Tests Passed: {passed_tests}/{total_tests}")

        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Deployment is working correctly.")
            return True
        else:
            print("⚠️  Some tests failed. Please check the deployment.")
            return False


async def main():
    """Main deployment check function"""
    import sys

    # Allow custom base URL via command line
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost"

    checker = DeploymentChecker(base_url)
    await checker.run_all_tests()
    success = checker.print_summary()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())