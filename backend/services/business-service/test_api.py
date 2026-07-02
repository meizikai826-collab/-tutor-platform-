"""
Business Service API 测试脚本
"""
import httpx
import asyncio

BASE_URL = "http://localhost:3002"
TEST_TOKEN = None

async def test_health():
    """测试健康检查端点"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        print(f"GET /health: {response.status_code}")
        print(response.json())
        assert response.status_code == 200, f"Health check failed: {response.text}"
        print("✅ Health check passed\n")

async def test_login():
    """从 auth-service 获取测试 token"""
    global TEST_TOKEN
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "http://localhost:3001/api/v1/auth/login",
                json={"username": "111", "password": "Qwert12345"},
                timeout=10.0
            )
            print(f"Login: {response.status_code}")
            data = response.json()
            if data.get("success"):
                TEST_TOKEN = data["data"]["accessToken"]
                print(f"✅ Login successful, token: {TEST_TOKEN[:30]}...\n")
            else:
                print(f"❌ Login failed: {data}")
                TEST_TOKEN = None
        except Exception as e:
            print(f"⚠️  Auth service not available: {e}")
            print("⚠️  Using mock token for testing\n")
            TEST_TOKEN = "mock_token"

async def test_teachers_list():
    """测试获取教师列表"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/teachers?page=1&page_size=10")
        print(f"GET /api/v1/teachers: {response.status_code}")
        data = response.json()
        print(f"Success: {data.get('success')}")
        if data.get("success"):
            teachers = data.get("data", {}).get("items", [])
            print(f"Found {len(teachers)} teachers")
        print()

async def test_teachers_search():
    """测试搜索教师"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/teachers/search?q=数学&page=1&page_size=5")
        print(f"GET /api/v1/teachers/search: {response.status_code}")
        data = response.json()
        print(f"Success: {data.get('success')}")
        print()

async def test_teacher_detail():
    """测试获取教师详情"""
    async with httpx.AsyncClient() as client:
        # 测试 ID=2 的教师（测试账号）
        response = await client.get(f"{BASE_URL}/api/v1/teachers/2")
        print(f"GET /api/v1/teachers/2: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            if data.get("success"):
                teacher = data.get("data", {})
                print(f"Teacher name: {teacher.get('name', 'N/A')}")
        else:
            print(f"Response: {response.text[:200]}")
        print()

async def test_teacher_profile_auth():
    """测试需要认证的教师资料接口"""
    if not TEST_TOKEN:
        print("⚠️  Skipping profile test - no token")
        return

    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/teacher/profile",
            headers=headers
        )
        print(f"GET /api/v1/teacher/profile: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
        else:
            print(f"Response: {response.text[:200]}")
        print()

async def test_upload_requires_auth():
    """测试上传接口需要认证"""
    async with httpx.AsyncClient() as client:
        # 不带 token 应该返回 401 或 403
        response = await client.post(f"{BASE_URL}/api/v1/upload/image")
        print(f"POST /api/v1/upload/image (no auth): {response.status_code}")
        if response.status_code in [401, 403]:
            print("✅ Correctly requires authentication")
        else:
            print(f"Response: {response.text[:200]}")
        print()

async def test_parent_routes():
    """测试家长相关路由"""
    if not TEST_TOKEN:
        print("⚠️  Skipping parent routes test - no token")
        return

    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    async with httpx.AsyncClient() as client:
        # 测试获取收藏列表（需要家长权限）
        response = await client.get(
            f"{BASE_URL}/api/v1/parent/favorites",
            headers=headers
        )
        print(f"GET /api/v1/parent/favorites: {response.status_code}")
        print()

async def test_resume_routes():
    """测试简历相关路由"""
    if not TEST_TOKEN:
        print("⚠️  Skipping resume routes test - no token")
        return

    headers = {"Authorization": f"Bearer {TEST_TOKEN}"}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/resumes",
            headers=headers
        )
        print(f"GET /api/v1/resumes: {response.status_code}")
        print()

async def main():
    print("=" * 60)
    print("Business Service API 测试")
    print("=" * 60 + "\n")

    await test_health()
    await test_login()
    await test_teachers_list()
    await test_teachers_search()
    await test_teacher_detail()
    await test_teacher_profile_auth()
    await test_upload_requires_auth()
    await test_parent_routes()
    await test_resume_routes()

    print("=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())