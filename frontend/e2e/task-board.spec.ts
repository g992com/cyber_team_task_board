import { test, expect } from '@playwright/test';

test.describe('Task Board E2E Tests', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the app
    await page.goto('/');
    await page.waitForLoadState('networkidle');
  });

  test('should display the board page', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('Task Board');
    await expect(page.locator('.board-columns')).toBeVisible();
  });

  test('should navigate to create task page', async ({ page }) => {
    await page.click('text=Create Task');
    await expect(page.locator('h1')).toContainText('Create New Task');
    await expect(page.locator('form')).toBeVisible();
  });

  test('should create a new task', async ({ page }) => {
    // Navigate to create page
    await page.click('text=Create Task');
    
    // Fill in the form
    const taskId = `e2e-task-${Date.now()}`;
    await page.fill('input[name="task_id"]', taskId);
    await page.fill('input[name="owner_role"]', 'full-stack-developer');
    await page.fill('input[name="title"]', 'E2E Test Task');
    await page.fill('textarea[name="description"]', 'This is an E2E test task');
    await page.fill('input[name="by"]', 'e2e-tester');
    
    // Submit the form
    await page.click('button[type="submit"]');
    
    // Wait for success message
    await expect(page.locator('.alert-success')).toContainText('created successfully');
  });

  test('should view task details', async ({ page }) => {
    // First create a task
    await page.click('text=Create Task');
    const taskId = `e2e-detail-${Date.now()}`;
    await page.fill('input[name="task_id"]', taskId);
    await page.fill('input[name="owner_role"]', 'developer');
    await page.fill('input[name="title"]', 'Detail View Test');
    await page.fill('input[name="by"]', 'tester');
    await page.click('button[type="submit"]');
    
    // Wait for redirect and go back to board
    await page.waitForTimeout(1000);
    await page.goto('/');
    
    // Click on the task card
    await page.click(`text=${taskId}`);
    
    // Verify task details page
    await expect(page.locator('h1')).toContainText('Detail View Test');
    await expect(page.locator('.task-info')).toBeVisible();
  });

  test('should claim a task', async ({ page }) => {
    // Create a task first
    await page.click('text=Create Task');
    const taskId = `e2e-claim-${Date.now()}`;
    await page.fill('input[name="task_id"]', taskId);
    await page.fill('input[name="owner_role"]', 'developer');
    await page.fill('input[name="title"]', 'Claim Test Task');
    await page.fill('input[name="by"]', 'tester');
    await page.click('button[type="submit"]');
    await page.waitForTimeout(1000);
    
    // Navigate to task detail
    await page.goto(`/`);
    await page.click(`text=${taskId}`);
    
    // Set actor and claim
    await page.fill('input[placeholder="Enter your role"]', 'developer');
    await page.click('button:has-text("Claim Task")');
    
    // Verify success
    await expect(page.locator('.alert-success')).toContainText('claimed successfully');
  });

  test('should filter tasks by role', async ({ page }) => {
    // Create tasks with different roles
    for (let i = 0; i < 2; i++) {
      await page.click('text=Create Task');
      await page.fill('input[name="task_id"]', `e2e-filter-${Date.now()}-${i}`);
      await page.fill('input[name="owner_role"]', i === 0 ? 'backend' : 'frontend');
      await page.fill('input[name="title"]', `Filter Test ${i}`);
      await page.fill('input[name="by"]', 'tester');
      await page.click('button[type="submit"]');
      await page.waitForTimeout(500);
      await page.goto('/');
    }
    
    // Apply filter
    await page.fill('input[placeholder="Filter by role"]', 'backend');
    
    // Verify filter is applied (check if only backend tasks are shown)
    await expect(page.locator('.task-card:has-text("backend")').first()).toBeVisible();
  });

  test('should view audit logs', async ({ page }) => {
    await page.click('text=Audit Logs');
    await expect(page.locator('h1')).toContainText('Audit Logs');
    await expect(page.locator('.audit-table')).toBeVisible();
  });

  test('should show supervision alerts', async ({ page }) => {
    // Create multiple tasks for full-stack-developer
    for (let i = 0; i < 3; i++) {
      await page.click('text=Create Task');
      await page.fill('input[name="task_id"]', `e2e-alert-${Date.now()}-${i}`);
      await page.fill('input[name="owner_role"]', 'full-stack-developer');
      await page.fill('input[name="title"]', `Alert Test ${i}`);
      await page.fill('input[name="by"]', 'tester');
      await page.click('button[type="submit"]');
      await page.waitForTimeout(500);
      await page.goto('/');
    }
    
    // Check if alerts section is visible
    await expect(page.locator('.alerts-section')).toBeVisible();
  });
});

test.describe('MCP Tools E2E', () => {
  test('MCP endpoints should be accessible', async ({ request }) => {
    // Test MCP create_task
    const createResponse = await request.post('/mcp/tools/create_task', {
      params: {
        task_id: 'mcp-e2e-001',
        owner: 'developer',
        by: 'e2e-test',
        payload: JSON.stringify({ title: 'MCP E2E Test' })
      }
    });
    expect(createResponse.ok()).toBeTruthy();
    const createData = await createResponse.json();
    expect(createData.success).toBe(true);

    // Test MCP list_tasks
    const listResponse = await request.post('/mcp/tools/list_tasks');
    expect(listResponse.ok()).toBeTruthy();
    const listData = await listResponse.json();
    expect(listData.success).toBe(true);
    expect(Array.isArray(listData.data)).toBe(true);

    // Test MCP get_task_detail
    const detailResponse = await request.post('/mcp/tools/get_task_detail', {
      params: { task_id: 'mcp-e2e-001' }
    });
    expect(detailResponse.ok()).toBeTruthy();
    const detailData = await detailResponse.json();
    expect(detailData.success).toBe(true);
    expect(detailData.data.task_id).toBe('mcp-e2e-001');

    // Test MCP get_policy
    const policyResponse = await request.post('/mcp/tools/get_policy');
    expect(policyResponse.ok()).toBeTruthy();
    const policyData = await policyResponse.json();
    expect(policyData.success).toBe(true);
    expect(policyData.data.version).toBeDefined();
  });
});
