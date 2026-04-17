import { test, expect } from '@playwright/test';

test.describe('Task Board E2E Tests', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should display kanban board', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('Task Board');
    await expect(page.locator('.kanban-column')).toHaveCount(5);
  });

  test('should create a new task', async ({ page }) => {
    await page.click('text=Create Task');
    
    await page.fill('input[placeholder="e.g., TASK-001"]', 'E2E-TASK-001');
    await page.fill('input[placeholder="e.g., full-stack-developer"]', 'developer');
    await page.fill('input[placeholder="Who is creating this task?"]', 'test-user');
    
    const payload = `{
  "title": "E2E Test Task",
  "description": "This is an E2E test task"
}`;
    await page.fill('textarea', payload);
    
    await page.click('button:has-text("Create Task")');
    
    await expect(page.locator('.alert-success')).toContainText('created successfully');
  });

  test('should filter tasks by status', async ({ page }) => {
    const statusFilter = page.locator('select').first();
    await statusFilter.selectOption('todo');
    
    await page.click('button:has-text("Refresh")');
    
    await expect(page.locator('.kanban-column').first()).toBeVisible();
  });

  test('should navigate to audit logs', async ({ page }) => {
    await page.click('text=Audit Logs');
    await expect(page.locator('h1')).toContainText('Audit Logs');
  });

  test('should navigate to policy page', async ({ page }) => {
    await page.click('text=Policy & Summary');
    await expect(page.locator('h1')).toContainText('Policy & Summary');
  });
});

test.describe('Task Operations', () => {
  test('should claim a task', async ({ page, request }) => {
    await request.post('http://localhost:8000/api/tasks', {
      data: {
        task_id: 'CLAIM-TEST-001',
        owner_role: 'developer',
        by: 'test-user',
        payload: { title: 'Claim Test', description: 'Test claiming' }
      }
    });
    
    await page.goto('/');
    await page.waitForTimeout(500);
    
    const taskCard = page.locator('.task-card:has-text("CLAIM-TEST-001")');
    await taskCard.click();
    
    await page.click('button:has-text("Claim")');
    await page.fill('input[placeholder="Enter your identity"]', 'developer');
    await page.click('button:has-text("Claim Task")');
    
    await expect(page.locator('.alert-error')).not.toBeVisible();
  });
});
